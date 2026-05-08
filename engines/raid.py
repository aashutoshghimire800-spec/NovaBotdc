import time
from datetime import datetime, timezone
from collections import deque
from typing import Dict, Optional
import discord

from engines.base import BaseEngine, DetectionResult, ActionType
from core.config import settings

class RaidEngine(BaseEngine):
    def __init__(self, bot):
        super().__init__(bot)
        # guild_id -> deque of join timestamps
        self.join_history: Dict[int, deque] = {}
        self.raid_threshold = 5  # joins
        self.raid_window = 10.0  # seconds

    async def check_member_join(self, member: discord.Member) -> Optional[DetectionResult]:
        guild_id = member.guild.id
        now = time.time()

        if guild_id not in self.join_history:
            self.join_history[guild_id] = deque(maxlen=20)
        
        history = self.join_history[guild_id]
        history.append(now)

        # 1. Join Burst Detection
        recent_joins = [t for t in history if now - t < self.raid_window]
        
        if len(recent_joins) >= self.raid_threshold:
            return DetectionResult(
                engine_name="RaidEngine",
                confidence=0.95,
                action=ActionType.KICK, # Kick recent joins during a burst
                reason=f"Raid detected: {len(recent_joins)} joins in {self.raid_window}s",
                metadata={"burst_count": len(recent_joins)}
            )

        # 2. Account Age Check
        if member.created_at:
            age = (datetime.now(timezone.utc) - member.created_at).days
            if age < settings.ACCOUNT_AGE_MIN_DAYS:
                return DetectionResult(
                    engine_name="RaidEngine",
                    confidence=0.7,
                    action=ActionType.LOG,
                    reason=f"New account joined: {age} days old",
                    metadata={"account_age": age}
                )

        return None
