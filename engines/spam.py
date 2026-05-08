import time
import math
import Levenshtein
from collections import deque
from typing import Dict, List, Optional
import discord

from engines.base import BaseEngine, DetectionResult, ActionType
from core.config import settings

class SpamEngine(BaseEngine):
    def __init__(self, bot):
        super().__init__(bot)
        # user_id -> deque of timestamps
        self.message_history: Dict[int, deque] = {}
        # user_id -> list of (content, timestamp)
        self.content_history: Dict[int, List[tuple]] = {}
        
        self.velocity_window = 5.0  # seconds
        self.max_history = 10

    def calculate_entropy(self, text: str) -> float:
        """Calculates Shannon entropy to detect keyboard mashes."""
        if not text:
            return 0.0
        prob = [float(text.count(c)) / len(text) for c in dict.fromkeys(list(text))]
        entropy = - sum([p * math.log(p) / math.log(2.0) for p in prob])
        return entropy

    async def check_message(self, message: discord.Message) -> Optional[DetectionResult]:
        if message.author.bot:
            return None

        user_id = message.author.id
        now = time.time()
        content = message.content.strip()

        # 1. Velocity Check
        if user_id not in self.message_history:
            self.message_history[user_id] = deque(maxlen=self.max_history)
        
        history = self.message_history[user_id]
        history.append(now)

        # Filter timestamps within the window
        recent = [t for t in history if now - t < self.velocity_window]
        velocity = len(recent)

        if velocity >= settings.SPAM_VELOCITY_THRESHOLD + 2:
            return DetectionResult(
                engine_name="SpamEngine",
                confidence=0.9,
                action=ActionType.TIMEOUT,
                reason=f"Extreme message velocity: {velocity} msgs/5s",
                evidence=content[:100]
            )

        # 2. Duplicate Detection
        if user_id not in self.content_history:
            self.content_history[user_id] = []
        
        u_content_hist = self.content_history[user_id]
        
        for old_content, old_ts in u_content_hist:
            if now - old_ts > 60: # Only check last 60s
                continue
            
            similarity = Levenshtein.ratio(content.lower(), old_content.lower())
            if similarity > settings.DUPLICATE_THRESHOLD and len(content) > 10:
                return DetectionResult(
                    engine_name="SpamEngine",
                    confidence=0.85,
                    action=ActionType.WARN,
                    reason="Duplicate message detected",
                    evidence=content[:100]
                )

        u_content_hist.append((content, now))
        if len(u_content_hist) > 5:
            u_content_hist.pop(0)

        # 3. Entropy Check (Keyboard mash)
        if len(content) > 20:
            entropy = self.calculate_entropy(content)
            # Low entropy for long strings usually means repetition or mash
            if entropy < 2.5:
                return DetectionResult(
                    engine_name="SpamEngine",
                    confidence=0.7,
                    action=ActionType.LOG,
                    reason=f"Low entropy message (possible mash): {entropy:.2f}",
                    evidence=content[:100]
                )

        return None
