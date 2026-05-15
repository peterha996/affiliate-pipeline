import pytest
from unittest.mock import MagicMock, patch, ANY
from src.crawler.service import crawl_product


@patch("src.crawler.service.get_session")
@patch("src.crawler.service.fetch_page_selenium")
@patch("src.crawler.service.resolve_affiliate_url")
@patch("src.crawler.service.fetch_page")
def test_crawl_product_http_success(
    mock_fetch, mock_resolve, mock_selenium, mock_session
):
    mock_resolve.return_value = "https://shopee.vn/product/123"
    mock_fetch.return_value = """
    <html><body>
    <div class="attMfo">Áo Thun Test</div>
    <div class="pmmxKx">₫150.000</div>
    </body></html>
    """

    mock_sess = MagicMock()
    mock_sess.query().filter().first.return_value = None
    mock_session.return_value = mock_sess

    product = crawl_product("https://shope.ee/abc123")

    assert product is not None
    assert product.name == "Áo Thun Test"
    assert product.shopee_url == "https://shopee.vn/product/123"
    assert product.affiliate_url == "https://shope.ee/abc123"
    mock_sess.add.assert_called_once()
    mock_sess.commit.assert_called_once()
    mock_selenium.assert_not_called()


@patch("src.crawler.service.get_session")
@patch("src.crawler.service.fetch_page_selenium")
@patch("src.crawler.service.resolve_affiliate_url")
@patch("src.crawler.service.fetch_page")
def test_crawl_product_selenium_fallback(
    mock_fetch, mock_resolve, mock_selenium, mock_session
):
    mock_resolve.return_value = "https://shopee.vn/product/456"
    mock_fetch.side_effect = Exception("Blocked by anti-bot")
    mock_selenium.return_value = """
    <html><body>
    <div class="attMfo">Selenium Product</div>
    <div class="pmmxKx">₫200.000</div>
    </body></html>
    """

    mock_sess = MagicMock()
    mock_sess.query().filter().first.return_value = None
    mock_session.return_value = mock_sess

    product = crawl_product("https://shope.ee/def456")

    assert product is not None
    assert product.name == "Selenium Product"
    mock_selenium.assert_called_once()


@patch("src.crawler.service.resolve_affiliate_url")
def test_crawl_product_resolve_fails(mock_resolve):
    mock_resolve.side_effect = Exception("DNS error")
    product = crawl_product("https://bad.link/xyz")
    assert product is None
