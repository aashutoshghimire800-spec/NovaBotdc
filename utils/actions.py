import discord
from datetime import datetime, timedelta
from typing import Optional
from sqlalchemy import select

from core.logger import logger
from engines.base import DetectionResult, ActionType
from database.base import async_session
from database.models import Incident, GuildConfig

class ActionHandler:
    @staticmethod
    async def get_mod_log_channel(guild: discord.Guild) -> Optional[discord.TextChannel]:
        async with async_session() as session:
            stmt = select(GuildConfig).where(GuildConfig.guild_id == guild.id)
            config = (await session.execute(stmt)).scalar_one_or_none()
            
            if config and config.mod_log_channel_id:
                return guild.get_channel(config.mod_log_channel_id)
        return None

    @classmethod
    async def execute_action(
        cls, 
        guild: discord.Guild, 
        user: discord.Member, 
        result: DetectionResult,
        moderator: Optional[discord.Member] = None
    ):
        """Executes a moderation action based on a detection result."""
        
        # 1. Validation: Don't moderate the bot or owners
        if user.bot or user.guild_permissions.administrator:
            logger.warning("security.bypass", user=str(user), reason="privileged_user")
            return

        action_map = {
            ActionType.BAN: cls.ban_user,
            ActionType.KICK: cls.kick_user,
            ActionType.TIMEOUT: cls.timeout_user,
            ActionType.WARN: cls.warn_user,
            ActionType.LOG: cls.log_incident
        }

        handler = action_map.get(result.action)
        if handler:
            await handler(guild, user, result, moderator)

    @classmethod
    async def log_incident(
        cls, 
        guild: discord.Guild, 
        user: discord.Member, 
        result: DetectionResult,
        moderator: Optional[discord.Member] = None
    ):
        mod_id = moderator.id if moderator else guild.me.id
        
        # Save to DB
        async with async_session() as session:
            incident = Incident(
                guild_id=guild.id,
                user_id=user.id,
                moderator_id=mod_id,
                action=result.action.value.upper(),
                reason=result.reason,
                evidence=result.evidence
            )
            session.add(incident)
            await session.commit()

        # Post to mod-log channel
        log_channel = await cls.get_mod_log_channel(guild)
        if log_channel:
            embed = discord.Embed(
                title=f"Security Incident: {result.action.value.upper()}",
                color=discord.Color.red() if result.confidence > 0.8 else discord.Color.orange(),
                timestamp=datetime.utcnow()
            )
            embed.add_field(name="User", value=f"{user.mention} ({user.id})", inline=False)
            embed.add_field(name="Engine", value=result.engine_name, inline=True)
            embed.add_field(name="Confidence", value=f"{result.confidence*100:.1f}%", inline=True)
            embed.add_field(name="Reason", value=result.reason, inline=False)
            if result.evidence:
                embed.add_field(name="Evidence", value=f"```\n{result.evidence[:500]}\n```", inline=False)
            
            await log_channel.send(embed=embed)

    @classmethod
    async def ban_user(cls, guild: discord.Guild, user: discord.Member, result: DetectionResult, moderator: discord.Member = None):
        try:
            await user.ban(reason=f"[NovaShield: {result.engine_name}] {result.reason}")
            await cls.log_incident(guild, user, result, moderator)
            logger.info("action.ban", user_id=user.id, guild_id=guild.id, reason=result.reason)
        except discord.Forbidden:
            logger.error("action.failed", error="missing_permissions", action="ban", user_id=user.id)

    @classmethod
    async def kick_user(cls, guild: discord.Guild, user: discord.Member, result: DetectionResult, moderator: discord.Member = None):
        try:
            await user.kick(reason=f"[NovaShield: {result.engine_name}] {result.reason}")
            await cls.log_incident(guild, user, result, moderator)
            logger.info("action.kick", user_id=user.id, guild_id=guild.id, reason=result.reason)
        except discord.Forbidden:
            logger.error("action.failed", error="missing_permissions", action="kick", user_id=user.id)

    @classmethod
    async def timeout_user(cls, guild: discord.Guild, user: discord.Member, result: DetectionResult, moderator: discord.Member = None):
        try:
            duration = timedelta(hours=1)
            await user.timeout(duration, reason=f"[NovaShield: {result.engine_name}] {result.reason}")
            await cls.log_incident(guild, user, result, moderator)
            logger.info("action.timeout", user_id=user.id, guild_id=guild.id, reason=result.reason)
        except discord.Forbidden:
            logger.error("action.failed", error="missing_permissions", action="timeout", user_id=user.id)

    @classmethod
    async def warn_user(cls, guild: discord.Guild, user: discord.Member, result: DetectionResult, moderator: discord.Member = None):
        # Implementation depends on where warnings are stored. 
        # For now, we just log it as an incident.
        await cls.log_incident(guild, user, result, moderator)
        try:
            await user.send(f"⚠️ **Warning from {guild.name} Security:** {result.reason}")
        except discord.Forbidden:
            pass
