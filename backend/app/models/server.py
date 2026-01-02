"""
Server model for target servers (SSH/RDP).
Stores connection information and credentials.
"""

from sqlalchemy import String, Boolean, Integer, Enum as SQLEnum, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import Optional
import enum
from app.db.base import Base, TimestampMixin


class ProtocolType(str, enum.Enum):
    """Supported protocols"""
    SSH = "SSH"
    RDP = "RDP"


class Server(Base, TimestampMixin):
    """Target server model"""

    __tablename__ = "servers"

    # Primary key
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    # Server information
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    hostname: Mapped[str] = mapped_column(String(255), nullable=False)
    ip_address: Mapped[Optional[str]] = mapped_column(String(45), nullable=True)  # IPv4 or IPv6
    port: Mapped[int] = mapped_column(Integer, nullable=False)
    protocol: Mapped[ProtocolType] = mapped_column(
        SQLEnum(ProtocolType, name="protocol_type"),
        nullable=False
    )

    # Metadata
    description: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # Creator tracking
    created_by: Mapped[Optional[int]] = mapped_column(
        Integer,
        ForeignKey("users.id"),
        nullable=True
    )

    # Relationships
    # credentials: Mapped[list["ServerCredential"]] = relationship(back_populates="server", cascade="all, delete-orphan")
    # sessions: Mapped[list["Session"]] = relationship(back_populates="server")

    def __repr__(self) -> str:
        return f"<Server(id={self.id}, name='{self.name}', protocol={self.protocol})>"


class CredentialType(str, enum.Enum):
    """Types of credentials"""
    PASSWORD = "password"
    KEY = "key"
    CERTIFICATE = "certificate"


class ServerCredential(Base, TimestampMixin):
    """Encrypted server credentials"""

    __tablename__ = "server_credentials"

    # Primary key
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    # Foreign key to server
    server_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("servers.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    # Credential information
    credential_type: Mapped[CredentialType] = mapped_column(
        SQLEnum(CredentialType, name="credential_type"),
        nullable=False
    )
    username: Mapped[str] = mapped_column(String(100), nullable=False)
    credential_data: Mapped[str] = mapped_column(String(2000), nullable=False)  # Encrypted

    # Relationships
    # server: Mapped["Server"] = relationship(back_populates="credentials")

    def __repr__(self) -> str:
        return f"<ServerCredential(id={self.id}, server_id={self.server_id}, type={self.credential_type})>"
