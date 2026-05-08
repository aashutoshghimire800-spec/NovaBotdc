import discord
from discord import app_commands
from discord.ext import commands
from typing import Optional

from utils.actions import ActionHandler
from engines.base import DetectionResult, ActionType

class ModCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="ban", description="Bans a member from the server.")
    @app_commands.checks.has_permissions(ban_members=True)
    async def ban(self, interaction: discord.Interaction, member: discord.Member, reason: str = "No reason provided."):
        result = DetectionResult(
            engine_name="Manual",
            confidence=1.0,
            action=ActionType.BAN,
            reason=reason
        )
        await ActionHandler.execute_action(interaction.guild, member, result, moderator=interaction.user)
        await interaction.response.send_message(f"✅ Banned {member.mention}.", ephemeral=True)

    @app_commands.command(name="kick", description="Kicks a member from the server.")
    @app_commands.checks.has_permissions(kick_members=True)
    async def kick(self, interaction: discord.Interaction, member: discord.Member, reason: str = "No reason provided."):
        result = DetectionResult(
            engine_name="Manual",
            confidence=1.0,
            action=ActionType.KICK,
            reason=reason
        )
        await ActionHandler.execute_action(interaction.guild, member, result, moderator=interaction.user)
        await interaction.response.send_message(f"✅ Kicked {member.mention}.", ephemeral=True)

    @app_commands.command(name="timeout", description="Mutes a member for a specified duration.")
    @app_commands.checks.has_permissions(moderate_members=True)
    async def timeout(self, interaction: discord.Interaction, member: discord.Member, reason: str = "No reason provided."):
        result = DetectionResult(
            engine_name="Manual",
            confidence=1.0,
            action=ActionType.TIMEOUT,
            reason=reason
        )
        await ActionHandler.execute_action(interaction.guild, member, result, moderator=interaction.user)
        await interaction.response.send_message(f"✅ Timed out {member.mention}.", ephemeral=True)

async def setup(bot):
    await bot.add_cog(ModCog(bot))
