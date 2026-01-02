"""
MFA Device model for multi-factor authentication.
Stores TOTP secrets and device information.
"""

from sqlalchemy import String, Boolean, Integer, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime
from typing import Optional
from app.db.base import Base, TimestampMixin


class MFADevice(Base, TimestampMixin):
    """MFA device model for TOTP authentication"""

    __tablename__ = "mfa_devices"

    # Primary key
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    # Foreign key to user
    user_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    # Device information
    device_name: Mapped[str] = mapped_column(String(100), nullable=False)
    secret_key: Mapped[str] = mapped_column(String(255), nullable=False)  # TOTP secret

    # Status
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # Usage tracking
    last_used: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relationships
    # user: Mapped["User"] = relationship(back_populates="mfa_devices")

    def __repr__(self) -> str:
        return f"<MFADevice(id={self.id}, user_id={self.user_id}, device_name='{self.device_name}')>"
