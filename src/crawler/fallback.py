import logging
import time

from src.utils.config import get_config

logger = logging.getLogger("affiliate")

_PRODUCT_INDICATORS = [
    "div.attMfo",
    "div.product-detail",
    "div.pdp-product-desc",
    "div[data-testid='product-name']",
    "div._44qnta",
    "div.pmmxKx",
    "span.product-title",
    "div.image-gallery",
]


def fetch_page_selenium(url: str) -> str:
    """Fetch a Shopee product page using Selenium WebDriver as fallback.

    Tries Edge (built-in on Windows) first, then Chrome.
    """
    cfg = get_config().crawler

    for driver_name, create_driver in [("Edge", _create_edge), ("Chrome", _create_chrome)]:
        try:
            driver = create_driver()
            logger.info("Selenium fallback: using %s", driver_name)

            # Anti-detection: hide automation traces
            driver.execute_script(
                "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"
            )

            driver.get(url)
            time.sleep(3)

            _wait_for_product_content(driver, cfg.request_timeout)

            # Scroll progressively to load lazy content
            for frac in [0.25, 0.5, 0.75, 1.0]:
                driver.execute_script(f"window.scrollTo(0, document.body.scrollHeight * {frac})")
                time.sleep(0.5)

            if _is_captcha_or_login(driver):
                logger.warning("Selenium hit CAPTCHA / login wall")
                driver.quit()
                continue

            html = driver.page_source
            driver.quit()
            logger.info("Selenium fetched: %d bytes", len(html))
            return html

        except Exception as e:
            logger.warning("Selenium %s failed: %s", driver_name, e)
            try:
                driver.quit()
            except Exception:
                pass

    raise RuntimeError("All Selenium drivers failed. Install Edge or Chrome + chromedriver.")


def _wait_for_product_content(driver, timeout: int):
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.webdriver.common.by import By

    # Try product-specific selectors first, fall back to any content
    for selector in _PRODUCT_INDICATORS[:5]:
        try:
            WebDriverWait(driver, max(timeout // 5, 5)).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, selector))
            )
            logger.debug("Product content found via: %s", selector)
            return
        except Exception:
            continue

    # Last resort: wait for body to have meaningful content
    try:
        WebDriverWait(driver, max(timeout // 5, 5)).until(
            lambda d: len(d.find_element(By.TAG_NAME, "body").text) > 100
        )
    except Exception:
        pass


def _is_captcha_or_login(driver) -> bool:
    from selenium.webdriver.common.by import By

    page_text = driver.find_element(By.TAG_NAME, "body").text.lower()
    captcha_keywords = ["captcha", "verify you are human", "please login", "please sign in"]
    for kw in captcha_keywords:
        if kw in page_text:
            return True

    current_url = driver.current_url.lower()
    if "login" in current_url or "signin" in current_url:
        return True

    return False


def _create_edge():
    from selenium import webdriver
    from selenium.webdriver.edge.options import Options

    opts = Options()
    opts.add_argument("--headless=new")
    opts.add_argument("--no-sandbox")
    opts.add_argument("--disable-dev-shm-usage")
    opts.add_argument("--disable-gpu")
    opts.add_argument("--disable-blink-features=AutomationControlled")
    opts.add_experimental_option("excludeSwitches", ["enable-automation"])
    opts.add_experimental_option("useAutomationExtension", False)
    opts.add_argument(f"--user-agent={get_config().crawler.user_agent}")

    return webdriver.Edge(options=opts)


def _create_chrome():
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options

    opts = Options()
    opts.add_argument("--headless=new")
    opts.add_argument("--no-sandbox")
    opts.add_argument("--disable-dev-shm-usage")
    opts.add_argument("--disable-gpu")
    opts.add_argument("--disable-blink-features=AutomationControlled")
    opts.add_experimental_option("excludeSwitches", ["enable-automation"])
    opts.add_experimental_option("useAutomationExtension", False)
    opts.add_argument(f"--user-agent={get_config().crawler.user_agent}")

    return webdriver.Chrome(options=opts)
