import json
from datetime import datetime

from sqlalchemy import DateTime, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from src.models.base import Base


class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    shopee_url: Mapped[str] = mapped_column(String(2048), nullable=False)
    affiliate_url: Mapped[str] = mapped_column(String(2048), nullable=False)
    name: Mapped[str] = mapped_column(String(512), nullable=False)
    price: Mapped[str] = mapped_column(String(64), nullable=True)
    description: Mapped[str] = mapped_column(Text, nullable=True)
    _specs: Mapped[str] = mapped_column("specs", Text, nullable=True, default="{}")
    rating: Mapped[str] = mapped_column(String(16), nullable=True)
    _images: Mapped[str] = mapped_column("images", Text, nullable=True, default="[]")
    crawled_at: Mapped[datetime] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now()
    )

    @property
    def specs(self) -> dict:
        return json.loads(self._specs) if self._specs else {}

    @specs.setter
    def specs(self, value: dict):
        self._specs = json.dumps(value, ensure_ascii=False)

    @property
    def images(self) -> list:
        return json.loads(self._images) if self._images else []

    @images.setter
    def images(self, value: list):
        self._images = json.dumps(value, ensure_ascii=False)

    def __repr__(self):
        return f"<Product id={self.id} name={self.name[:30]}>"
