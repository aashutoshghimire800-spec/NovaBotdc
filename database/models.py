from datetime import datetime
from typing import Optional, Dict, Any
from sqlalchemy import BigInteger, String, JSON, DateTime, Float, ForeignKey, Integer
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

class Base(DeclarativeBase):
    pass

class GuildConfig(Base):
    __tablename__ = "guild_configs"
    
    guild_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    mod_log_channel_id: Mapped[Optional[int]] = mapped_column(BigInteger)
    admin_role_id: Mapped[Optional[int]] = mapped_column(BigInteger)
    
    # Toggle settings
    spam_protection: Mapped[bool] = mapped_column(default=True)
    raid_protection: Mapped[bool] = mapped_column(default=True)
    scam_protection: Mapped[bool] = mapped_column(default=True)
    impersonation_protection: Mapped[bool] = mapped_column(default=True)
    
    # Threshold overrides (optional JSON)
    thresholds: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON)
    
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Incident(Base):
    __tablename__ = "incidents"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    guild_id: Mapped[int] = mapped_column(BigInteger, index=True)
    user_id: Mapped[int] = mapped_column(BigInteger, index=True)
    moderator_id: Mapped[int] = mapped_column(BigInteger)
    
    action: Mapped[str] = mapped_column(String(50))  # BAN, KICK, TIMEOUT, WARN
    reason: Mapped[str] = mapped_column(String(500))
    evidence: Mapped[Optional[str]] = mapped_column(String(1000))
    
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

class UserRisk(Base):
    __tablename__ = "user_risks"
    
    user_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    guild_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    
    risk_score: Mapped[float] = mapped_column(Float, default=0.0)
    flags: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON)
    
    last_seen: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    first_seen: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
