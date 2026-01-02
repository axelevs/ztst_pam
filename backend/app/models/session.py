"""
Session model for tracking privileged sessions.
Records SSH/RDP sessions with full audit trail.
"""

from sqlalchemy import String, Boolean, Integer, BigInteger, DateTime, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID, INET
from datetime import datetime
from typing import Optional
import enum
import uuid
from app.db.base import Base, TimestampMixin


class SessionStatus(str, enum.Enum):
    """Session status values"""
    CONNECTING = "connecting"
    ACTIVE = "active"
    DISCONNECTED = "disconnected"
    TERMINATED = "terminated"
    FAILED = "failed"


class Session(Base):
    """Privileged session model"""

    __tablename__ = "sessions"

    # Primary key - UUID for better security
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        index=True
    )

    # Foreign keys
    user_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id"),
        nullable=False,
        index=True
    )
    server_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("servers.id"),
        nullable=False,
        index=True
    )

    # Session information
    protocol: Mapped[str] = mapped_column(String(10), nullable=False)
    status: Mapped[SessionStatus] = mapped_column(
        SQLEnum(SessionStatus, name="session_status"),
        nullable=False,
        default=SessionStatus.CONNECTING,
        index=True
    )

    # Connection details
    source_ip: Mapped[str] = mapped_column(String(45), nullable=False)  # Client IP
    proxy_port: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)  # Dynamic port assigned

    # Timing
    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=datetime.utcnow,
        index=True
    )
    ended_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )
    duration_seconds: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    # Traffic statistics
    bytes_sent: Mapped[int] = mapped_column(BigInteger, default=0, nullable=False)
    bytes_received: Mapped[int] = mapped_column(BigInteger, default=0, nullable=False)

    # Security
    mfa_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    # Recording
    recording_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)

    # Termination
    termination_reason: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)

    # Relationships
    # user: Mapped["User"] = relationship(back_populates="sessions")
    # server: Mapped["Server"] = relationship(back_populates="sessions")
    # commands: Mapped[list["SessionCommand"]] = relationship(back_populates="session", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<Session(id={self.id}, user_id={self.user_id}, protocol={self.protocol}, status={self.status})>"


class SessionCommand(Base):
    """Commands executed during SSH sessions"""

    __tablename__ = "session_commands"

    # Primary key
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    # Foreign key to session
    session_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("sessions.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    # Command details
    command: Mapped[str] = mapped_column(String(5000), nullable=False)
    executed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=datetime.utcnow
    )
    exit_code: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    duration_ms: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    # Relationships
    # session: Mapped["Session"] = relationship(back_populates="commands")

    def __repr__(self) -> str:
        return f"<SessionCommand(id={self.id}, session_id={self.session_id}, command='{self.command[:50]}...')>"
