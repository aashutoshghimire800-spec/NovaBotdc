import re
from typing import Optional, List
import discord

from engines.base import BaseEngine, DetectionResult, ActionType

class ScamEngine(BaseEngine):
    def __init__(self, bot):
        super().__init__(bot)
        
        # Patterns for crypto wallets and suspicious phrases
        self.scam_patterns = [
            re.compile(r"(0x[a-fA-F0-0]{40})", re.I), # ETH
            re.compile(r"([13][a-km-zA-HJ-NP-Z1-9]{25,34})", re.I), # BTC
            re.compile(r"double your (crypto|btc|eth|money)", re.I),
            re.compile(r"giveaway (active|live|now)", re.I),
            re.compile(r"connect (your )?wallet", re.I),
            re.compile(r"official (binance|coinbase|trustwallet) support", re.I),
        ]
        
        self.suspicious_domains = [
            "gift-nitro", "discord-nltro", "dlscord", "free-nitro",
            "crypto-drop", "elon-musk", "teslagive"
        ]

    async def check_message(self, message: discord.Message) -> Optional[DetectionResult]:
        content = message.content.lower()

        # 1. Pattern Matching
        for pattern in self.scam_patterns:
            if pattern.search(content):
                return DetectionResult(
                    engine_name="ScamEngine",
                    confidence=0.9,
                    action=ActionType.BAN,
                    reason=f"Crypto scam pattern detected: {pattern.pattern}",
                    evidence=message.content[:200]
                )

        # 2. Domain/Link Analysis
        for domain in self.suspicious_domains:
            if domain in content:
                return DetectionResult(
                    engine_name="ScamEngine",
                    confidence=0.95,
                    action=ActionType.BAN,
                    reason=f"Phishing domain match: {domain}",
                    evidence=message.content[:200]
                )

        return None
