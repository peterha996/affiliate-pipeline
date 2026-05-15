"""Print all Products and Posts from DB."""
import sys
sys.stdout.reconfigure(encoding="utf-8")

from src.models.base import get_session
from src.models.product import Product
from src.models.post import Post

s = get_session()

print("=== Products ===")
for p in s.query(Product).all():
    print(f"[{p.id}] {p.name[:60]}")
    print(f"     Price: {p.price} | Rating: {p.rating}")
    print(f"     Shopee: {p.shopee_url[:80]}")
    print(f"     Images: {len(p.images)}")
    print()

print("=== Posts ===")
for p in s.query(Post).all():
    print(f"[{p.id}] product_id={p.product_id} | status={p.status}")
    print(f"     Content ({len(p.content or '')} chars):")
    if p.content:
        print(p.content[:300])
    print(f"     Images: {len(p.images)} | Notes: {p.review_notes or '-'}")
    print()

s.close()
