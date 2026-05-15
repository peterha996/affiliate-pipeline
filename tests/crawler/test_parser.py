import pytest
from src.crawler.parser import ParsedProduct, parse_product_html, _clean_price

SHOPEE_HTML = """
<html>
<head>
<title>Áo Thun Nam Shopee</title>
<script type="application/ld+json">
{
  "@type": "Product",
  "name": "Áo Thun Nam Form Rộng",
  "description": "Áo thun cotton 100%, form rộng trẻ trung",
  "offers": {"price": "149000"},
  "aggregateRating": {"ratingValue": "4.8"},
  "image": ["https://img.shopee.vn/img1.jpg", "https://img.shopee.vn/img2.jpg"]
}
</script>
<meta property="og:title" content="Áo Thun Nam - OG"/>
<meta property="product:price:amount" content="150000"/>
</head>
<body>
<div class="attMfo">Áo Thun Nam HTML</div>
<div class="pmmxKx">₫149.000</div>
<div class="_3hZyzR"><span>Chất liệu</span><span>Cotton</span></div>
<div class="_3hZyzR"><span>Size</span><span>M, L, XL</span></div>
<img src="https://img.shopee.vn/prod.jpg" />
</body>
</html>
"""

MINIMAL_HTML = """
<html><body>
<div class="attMfo">Sản phẩm tối thiểu</div>
<div class="pmmxKx">₫99.000</div>
</body></html>
"""

NO_NAME_HTML = "<html><body><p>Không có tên sản phẩm</p></body></html>"


class TestParsedProduct:
    def test_empty_defaults(self):
        p = ParsedProduct()
        assert p.name == ""
        assert p.price == ""
        assert p.specs == {}
        assert p.images == []


class TestParseProductHTML:
    def test_parses_jsonld_name(self):
        result = parse_product_html(SHOPEE_HTML)
        assert result.name == "Áo Thun Nam Form Rộng"

    def test_parses_jsonld_price(self):
        result = parse_product_html(SHOPEE_HTML)
        assert result.price == "149000"

    def test_parses_jsonld_description(self):
        result = parse_product_html(SHOPEE_HTML)
        assert "cotton" in result.description.lower()

    def test_parses_jsonld_rating(self):
        result = parse_product_html(SHOPEE_HTML)
        assert result.rating == "4.8"

    def test_parses_jsonld_images(self):
        result = parse_product_html(SHOPEE_HTML)
        assert len(result.images) == 2
        assert "img1.jpg" in result.images[0]

    def test_parses_specs(self):
        result = parse_product_html(SHOPEE_HTML)
        assert result.specs["Chất liệu"] == "Cotton"
        assert result.specs["Size"] == "M, L, XL"

    def test_parses_minimal_html(self):
        result = parse_product_html(MINIMAL_HTML)
        assert result.name == "Sản phẩm tối thiểu"
        assert "99000" in result.price

    def test_parses_html_fallback_name(self):
        result = parse_product_html(SHOPEE_HTML)
        assert result.name is not None

    def test_returns_empty_for_no_name(self):
        result = parse_product_html(NO_NAME_HTML)
        assert result.name == ""

    def test_description_truncated(self):
        long_desc = "<html><body><div class='attMfo'>Test</div><div class='_2d9s-'>" + "x" * 2500 + "</div></body></html>"
        result = parse_product_html(long_desc)
        assert len(result.description) <= 2000


class TestCleanPrice:
    def test_removes_currency_symbol(self):
        assert _clean_price("₫149.000") == "149000"

    def test_removes_thousands_separator(self):
        assert _clean_price("  1.499.000 đ  ") == "1499000"

    def test_preserves_decimal(self):
        assert _clean_price("149.99") == "149.99"
