import Levenshtein
from typing import Optional, List
import discord

from engines.base import BaseEngine, DetectionResult, ActionType

class ImpersonationEngine(BaseEngine):
    def __init__(self, bot):
        super().__init__(bot)
        
        # Target names for impersonation detection
        self.targets = [
            "elon musk", "vitalik buterin", "cz binance",
            "discord support", "moderator", "administrator"
        ]
        
        self.scam_keywords = ["giveaway", "airdrop", "investment", "profit", "trading"]

    async def check_message(self, message: discord.Message) -> Optional[DetectionResult]:
        # Semantic check (simplified for now without heavy LLM)
        content = message.content.lower()
        author_name = message.author.name.lower()
        display_name = message.author.display_name.lower()

        # 1. Profile Similarity Check
        for target in self.targets:
            sim_name = Levenshtein.ratio(author_name, target)
            sim_display = Levenshtein.ratio(display_name, target)
            
            if max(sim_name, sim_display) > 0.8:
                # If name is similar, check if they are talking about scams
                has_scam_kw = any(kw in content for kw in self.scam_keywords)
                
                if has_scam_kw:
                    return DetectionResult(
                        engine_name="ImpersonationEngine",
                        confidence=0.98,
                        action=ActionType.BAN,
                        reason=f"High-confidence impersonation scam ({target})",
                        evidence=f"Name: {message.author.display_name} | Content: {message.content[:100]}"
                    )
                else:
                    return DetectionResult(
                        engine_name="ImpersonationEngine",
                        confidence=0.6,
                        action=ActionType.LOG,
                        reason=f"Possible impersonation of {target}",
                        evidence=message.author.display_name
                    )

        return None
