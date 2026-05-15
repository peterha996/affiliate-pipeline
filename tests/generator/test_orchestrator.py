import pytest
from unittest.mock import MagicMock, patch, ANY

from src.models.product import Product
from src.generator.orchestrator import generate_post


@pytest.fixture
def sample_product():
    p = Product(
        id=1,
        shopee_url="https://shopee.vn/product/123",
        affiliate_url="https://shope.ee/test123",
        name="Áo Thun Cotton",
        price="149000",
    )
    return p


@patch("src.generator.orchestrator.get_session")
@patch("src.generator.orchestrator.generate_images")
@patch("src.generator.orchestrator.generate_review")
def test_generate_post_success(
    mock_review, mock_images, mock_session, sample_product
):
    mock_review.return_value = "Bài review mẫu"
    mock_images.return_value = ["output/img1.png", "output/img2.png"]

    mock_sess = MagicMock()
    mock_session.return_value = mock_sess

    post = generate_post(sample_product)

    assert post is not None
    assert post.status == "pending_review"
    assert post.content == "Bài review mẫu"
    assert len(post.images) == 2
    mock_sess.add.assert_called_once()
    mock_sess.commit.assert_called_once()


@patch("src.generator.orchestrator.get_session")
@patch("src.generator.orchestrator.generate_images")
@patch("src.generator.orchestrator.generate_review")
def test_generate_post_content_fails(
    mock_review, mock_images, mock_session, sample_product
):
    mock_review.side_effect = Exception("LLM error")
    mock_images.return_value = []

    mock_sess = MagicMock()
    mock_session.return_value = mock_sess

    post = generate_post(sample_product)

    assert post is not None
    assert post.status == "draft"
    assert post.content is None
    assert "Content generation failed" in post.review_notes


@patch("src.generator.orchestrator.get_session")
@patch("src.generator.orchestrator.generate_images")
@patch("src.generator.orchestrator.generate_review")
def test_generate_post_image_fails_still_creates_post(
    mock_review, mock_images, mock_session, sample_product
):
    mock_review.return_value = "Bài review mẫu"
    mock_images.side_effect = Exception("Image API error")

    mock_sess = MagicMock()
    mock_session.return_value = mock_sess

    post = generate_post(sample_product)

    assert post is not None
    assert post.status == "pending_review"
    assert post.content == "Bài review mẫu"
    assert "Image gen failed" in post.review_notes
