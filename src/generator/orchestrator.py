import logging

from src.generator.content import generate_review
from src.generator.image import generate_images
from src.models.base import get_session
from src.models.post import Post
from src.models.product import Product

logger = logging.getLogger("affiliate")


def generate_post(product: Product) -> Post | None:
    """Generate content + images for a product, persist as a Post.

    Returns Post with status='pending_review' on success, None on failure.
    """
    session = get_session()
    try:
        post = Post(product_id=product.id, status="draft")
        session.add(post)
        session.flush()
        logger.info("Created draft post id=%s for product %s", post.id, product.id)

        try:
            content = generate_review(product)
            post.content = content
            logger.info("Post %s: content generated (%s chars)", post.id, len(content))
        except Exception as e:
            logger.error("Content generation failed for post %s: %s", post.id, e)
            post.review_notes = f"Content gen failed: {e}"

        try:
            image_paths = generate_images(product)
            post.images = image_paths
            logger.info("Post %s: %s images generated", post.id, len(image_paths))
        except Exception as e:
            logger.error("Image generation failed for post %s: %s", post.id, e)
            if post.review_notes:
                post.review_notes += f"; Image gen failed: {e}"
            else:
                post.review_notes = f"Image gen failed: {e}"

        if post.content:
            post.status = "pending_review"
        else:
            post.status = "draft"
            post.review_notes = (post.review_notes or "") + " [Content generation failed]"

        session.commit()
        logger.info("Post %s saved, status=%s", post.id, post.status)
        return post

    except Exception:
        session.rollback()
        logger.exception("Post orchestrator failed")
        return None
    finally:
        session.close()
