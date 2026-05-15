import json
import logging
import re
from dataclasses import dataclass, field

from bs4 import BeautifulSoup

logger = logging.getLogger("affiliate")

_GENERIC_NAMES = [
    "shopee việt nam",
    "shopee viet nam",
    "shopee -",
    "shopee |",
    "hot deals",
    "mua sắm online",
]


@dataclass
class ParsedProduct:
    name: str = ""
    price: str = ""
    description: str = ""
    specs: dict = field(default_factory=dict)
    rating: str = ""
    images: list = field(default_factory=list)


def parse_product_html(html: str, page_url: str = "") -> ParsedProduct:
    soup = BeautifulSoup(html, "lxml")
    result = ParsedProduct()

    _extract_js_state(soup, result)
    _extract_jsonld(soup, result)
    _extract_meta(soup, result)
    _extract_html_fields(soup, result)

    if result.name:
        result.name = result.name.strip()
    if result.price:
        result.price = _clean_price(result.price)
    if result.description:
        result.description = result.description.strip()[:2000]

    if _is_generic_site(result):
        logger.info("Parsed generic site name, discarding: %s", result.name[:50])
        result.name = ""

    logger.info("Parsed: name=%s price=%s images=%d",
                result.name[:40] if result.name else "?",
                result.price or "?",
                len(result.images))
    return result


def _is_generic_site(result: ParsedProduct) -> bool:
    if not result.name:
        return False
    name_lower = result.name.lower()
    for pattern in _GENERIC_NAMES:
        if pattern in name_lower:
            return True
    return False


def _extract_js_state(soup, result: ParsedProduct):
    """Extract product data from embedded JavaScript state (Shopee pattern)."""
    for script in soup.find_all("script"):
        text = script.string
        if not text:
            continue

        for prefix in [
            "window.__INITIAL_STATE__",
            "window.__DATA__",
            "window.__NUXT__",
            "window.__PINIA_STATE__",
        ]:
            idx = text.find(prefix)
            if idx < 0:
                continue
            start = text.find("=", idx) + 1
            if start <= 0:
                continue
            segment = text[start:].strip().rstrip(";")
            try:
                data = json.loads(segment)
            except json.JSONDecodeError:
                # Truncated JSON, try to find a valid block
                brace_start = text.find("{", start)
                if brace_start < 0:
                    continue
                depth = 0
                end = brace_start
                for i, ch in enumerate(text[brace_start:], brace_start):
                    if ch == "{":
                        depth += 1
                    elif ch == "}":
                        depth -= 1
                        if depth == 0:
                            end = i + 1
                            break
                if depth != 0:
                    continue
                try:
                    data = json.loads(text[brace_start:end])
                except json.JSONDecodeError:
                    continue

            _search_product_fields(data, result)


def _search_product_fields(data, result: ParsedProduct, depth: int = 0):
    """Recursively search a JS state object for product-like fields."""
    if depth > 8 or not isinstance(data, dict):
        return

    for key, value in data.items():
        k = key.lower()

        if not result.name and k in ("productname", "product_name", "name"):
            if isinstance(value, str) and len(value) > 2:
                result.name = value

        if not result.price and k in ("price", "productprice", "product_price"):
            if isinstance(value, (int, float)):
                result.price = str(int(value))
            elif isinstance(value, str) and value:
                result.price = value

        if not result.rating and k in ("rating", "productrating", "rating_score", "item_rating"):
            if isinstance(value, (int, float)):
                result.rating = str(value)
            elif isinstance(value, dict):
                rv = value.get("rating") or value.get("score") or value.get("ratingValue")
                if rv:
                    result.rating = str(rv)
            elif isinstance(value, str) and value.replace(".", "").isdigit():
                result.rating = value

        if not result.description and k in ("description", "productdesc", "product_description"):
            if isinstance(value, str) and len(value) > 10:
                result.description = value

        if not result.images and k in ("images", "product_images", "image_list", "pictures"):
            if isinstance(value, list) and value:
                result.images = [
                    v if isinstance(v, str) else v.get("url", v.get("src", "")) if isinstance(v, dict) else str(v)
                    for v in value[:10]
                ]
                result.images = [u for u in result.images if u.startswith("http")]

        if isinstance(value, dict):
            _search_product_fields(value, result, depth + 1)
        elif isinstance(value, list) and len(value) < 50:
            for item in value:
                if isinstance(item, dict):
                    _search_product_fields(item, result, depth + 1)


def _extract_jsonld(soup, result: ParsedProduct):
    for script in soup.find_all("script", type="application/ld+json"):
        try:
            data = json.loads(script.string)
        except (json.JSONDecodeError, TypeError):
            continue

        if isinstance(data, dict):
            data = [data]

        for item in data:
            if item.get("@type") == "Product":
                if not result.name and "name" in item:
                    result.name = item["name"]
                if not result.description and "description" in item:
                    result.description = item["description"]

                offers = item.get("offers", {})
                if isinstance(offers, list):
                    offers = offers[0] if offers else {}
                if not result.price and "price" in offers:
                    result.price = str(offers["price"])

                if "aggregateRating" in item:
                    agg = item["aggregateRating"]
                    if "ratingValue" in agg:
                        result.rating = str(agg["ratingValue"])

                if not result.images and "image" in item:
                    imgs = item["image"]
                    if isinstance(imgs, str):
                        result.images = [imgs]
                    elif isinstance(imgs, list):
                        result.images = imgs


def _extract_meta(soup, result: ParsedProduct):
    meta_tags = {
        "og:title": "name",
        "og:description": "description",
        "product:price:amount": "price",
    }
    for prop, field in meta_tags.items():
        tag = soup.find("meta", attrs={"property": prop})
        if tag and tag.get("content") and not getattr(result, field):
            val = tag["content"].strip()
            if field == "name" and not _looks_like_product_name(val):
                continue
            setattr(result, field, val)

    if not result.images:
        og_image = soup.find("meta", attrs={"property": "og:image"})
        if og_image and og_image.get("content"):
            url = og_image["content"]
            if "logo" not in url.lower() and "icon" not in url.lower():
                result.images = [url]


def _looks_like_product_name(name: str) -> bool:
    """Heuristic: real product names have certain characteristics."""
    name_lower = name.lower()
    for pattern in _GENERIC_NAMES:
        if pattern in name_lower:
            return False
    # Product names usually have descriptive words, not just brand
    if len(name) < 3:
        return False
    return True


def _extract_html_fields(soup, result: ParsedProduct):
    selectors = {
        "name": [
            "div.attMfo",
            "div[data-testid='product-name']",
            "div.product-name",
            "span.product-title",
            "div._44qnta span",
            "div.product-detail span",
        ],
        "price": [
            "div.pmmxKx",
            "div[data-testid='product-price']",
            "div.product-price",
            "span.price",
            "div._1mJltm",
        ],
        "description": [
            "div[data-testid='product-description']",
            "div.product-description",
            "div._2d9s-",
            "div.description",
            "div.pdp-product-desc",
        ],
        "rating": [
            "div[data-testid='rating']",
            "span.rating",
            "div.product-rating",
            "div._1k47dG",
        ],
    }

    for field, sel_list in selectors.items():
        if getattr(result, field):
            continue
        for sel in sel_list:
            el = soup.select_one(sel)
            if el and _is_meaningful(el.get_text(strip=True), field):
                val = el.get_text(strip=True)
                if field == "name" and not _looks_like_product_name(val):
                    continue
                setattr(result, field, val)
                break

    if not result.images:
        img_selectors = [
            "div._3tuc3c img",
            "div.product-images img",
            "img[data-testid='product-image']",
            "div.image-gallery img",
        ]
        for sel in img_selectors:
            imgs = soup.select(sel)
            if imgs:
                result.images = [
                    img.get("src") or img.get("data-src") or ""
                    for img in imgs
                    if img.get("src") or img.get("data-src")
                ]
                if result.images:
                    break

    spec_rows = soup.select("div._3hZyzR, div.spec-item, div.product-specs tr, div._3gV2jC")
    for row in spec_rows:
        cols = row.find_all(["span", "td", "div"])
        if len(cols) >= 2:
            key = cols[0].get_text(strip=True).rstrip(":")
            val = cols[1].get_text(strip=True)
            if key and val and len(key) < 60:
                result.specs[key] = val


def _is_meaningful(text: str, field: str) -> bool:
    if not text:
        return False
    # Avoid generic site titles being treated as product names
    if field == "name":
        text_lower = text.lower()
        if any(p in text_lower for p in ["shopee", "hot deal", "best price"]):
            return False
    return True


def _clean_price(price_str: str) -> str:
    cleaned = re.sub(r"[^\d.]", "", price_str.replace(",", "."))
    # Vietnamese prices use . as thousands separator (e.g. 149.000 = 149000)
    # If the last dot group has exactly 3 digits, treat all dots as thousands seps
    parts = cleaned.rsplit(".", 1)
    if len(parts) == 2 and len(parts[1]) == 3 and len(parts[0]) >= 2:
        return cleaned.replace(".", "")
    return cleaned
