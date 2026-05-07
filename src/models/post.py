import json
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.models.base import Base


class Post(Base):
    __tablename__ = "posts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    product_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("products.id"), nullable=False
    )
    content: Mapped[str] = mapped_column(Text, nullable=True)
    _images: Mapped[str] = mapped_column("images", Text, nullable=True, default="[]")
    status: Mapped[str] = mapped_column(
        String(32), nullable=False, default="draft", index=True
    )
    # draft | pending_review | approved | rejected | scheduled | published
    scheduled_at: Mapped[datetime] = mapped_column(DateTime, nullable=True)
    fb_post_id: Mapped[str] = mapped_column(String(128), nullable=True)
    threads_post_id: Mapped[str] = mapped_column(String(128), nullable=True)
    published_at: Mapped[datetime] = mapped_column(DateTime, nullable=True)
    review_notes: Mapped[str] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now()
    )

    product: Mapped["Product"] = relationship("Product", lazy="joined")

    @property
    def images(self) -> list:
        return json.loads(self._images) if self._images else []

    @images.setter
    def images(self, value: list):
        self._images = json.dumps(value, ensure_ascii=False)

    def __repr__(self):
        return f"<Post id={self.id} status={self.status}>"
