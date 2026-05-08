import discord
from discord.ext import commands
from typing import List

from core.logger import logger
from engines.base import BaseEngine, DetectionResult, ActionType
from engines.spam import SpamEngine
from engines.raid import RaidEngine
from engines.scam import ScamEngine
from engines.impersonation import ImpersonationEngine
from utils.actions import ActionHandler

class SecurityCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.engines: List[BaseEngine] = [
            SpamEngine(bot),
            RaidEngine(bot),
            ScamEngine(bot),
            ImpersonationEngine(bot)
        ]

    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):
        if message.author.bot or not message.guild:
            return

        # Run all message engines
        for engine in self.engines:
            result = await engine.check_message(message)
            if result and result.action != ActionType.NONE:
                logger.info(
                    "security.detection",
                    engine=result.engine_name,
                    user_id=message.author.id,
                    action=result.action.value
                )
                await ActionHandler.execute_action(message.guild, message.author, result)
                # Stop processing if an action was taken (e.g. ban)
                if result.action in [ActionType.BAN, ActionType.KICK, ActionType.TIMEOUT]:
                    break

    @commands.Cog.listener()
    async def on_member_join(self, member: discord.Member):
        # Run all join engines
        for engine in self.engines:
            result = await engine.check_member_join(member)
            if result and result.action != ActionType.NONE:
                logger.info(
                    "security.detection",
                    engine=result.engine_name,
                    user_id=member.id,
                    action=result.action.value
                )
                await ActionHandler.execute_action(member.guild, member, result)
                if result.action in [ActionType.BAN, ActionType.KICK]:
                    break

async def setup(bot):
    await bot.add_cog(SecurityCog(bot))
