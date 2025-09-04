from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, UniqueConstraint, func
from sqlalchemy.orm import relationship, Mapped, mapped_column
from app.core.database import Base

class URLMap(Base):
    __tablename__ = "url_maps"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    original_url: Mapped[str] = mapped_column(String(2048), nullable=False)
    shortcode: Mapped[str] = mapped_column(String(32), unique=True, nullable=False, index=True)
    created_at: Mapped["DateTime"] = mapped_column(DateTime(timezone=True), server_default=func.now())
    expiry: Mapped["DateTime"] = mapped_column(DateTime(timezone=True), nullable=False)

    clicks: Mapped[list["Click"]] = relationship("Click", back_populates="url", cascade="all, delete-orphan")

class Click(Base):
    __tablename__ = "clicks"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    url_id: Mapped[int] = mapped_column(ForeignKey("url_maps.id", ondelete="CASCADE"), nullable=False, index=True)
    timestamp: Mapped["DateTime"] = mapped_column(DateTime(timezone=True), server_default=func.now())
    referrer: Mapped[str | None] = mapped_column(String(512), nullable=True)
    geo: Mapped[str | None] = mapped_column(String(64), nullable=True)
    client_ip: Mapped[str | None] = mapped_column(String(64), nullable=True)
    user_agent: Mapped[str | None] = mapped_column(String(256), nullable=True)

    url = relationship("URLMap", back_populates="clicks")
