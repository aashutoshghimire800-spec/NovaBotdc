from dataclasses import dataclass, field
from enum import Enum
from typing import Optional, Dict, Any, List
import discord

class ActionType(Enum):
    NONE = "none"
    LOG = "log"
    WARN = "warn"
    TIMEOUT = "timeout"
    KICK = "kick"
    BAN = "ban"

@dataclass
class DetectionResult:
    engine_name: str
    confidence: float  # 0.0 to 1.0
    action: ActionType
    reason: str
    evidence: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

class BaseEngine:
    def __init__(self, bot: discord.Client):
        self.bot = bot

    async def check_message(self, message: discord.Message) -> Optional[DetectionResult]:
        """Override to implement message-based detection."""
        return None

    async def check_member_join(self, member: discord.Member) -> Optional[DetectionResult]:
        """Override to implement join-based detection."""
        return None
