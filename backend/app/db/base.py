"""
SQLAlchemy database base configuration.
Defines declarative base and common model mixins.
"""

from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import DateTime, func
from datetime import datetime
from typing import Any


class Base(DeclarativeBase):
    """Base class for all database models"""

    # This will be overridden by tables that define __tablename__
    __abstract__ = True


class TimestampMixin:
    """Mixin to add created_at and updated_at timestamps to models"""

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )


# Import all models here for Alembic to discover them
# This must be done after Base is defined
def import_models():
    """
    Import all models so Alembic can discover them.
    This function should be called before running migrations.
    """
    from app.models.user import User  # noqa
    from app.models.mfa_device import MFADevice  # noqa
    # Import other models as they are created
    # from app.models.server import Server  # noqa
    # from app.models.session import Session  # noqa
    # from app.models.audit_log import AuditLog  # noqa
