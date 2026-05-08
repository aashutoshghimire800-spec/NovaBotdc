import discord
from discord import app_commands
from discord.ext import commands
from sqlalchemy import select

from database.base import async_session
from database.models import GuildConfig

class ConfigCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="setup", description="Initializes the bot configuration for this server.")
    @app_commands.checks.has_permissions(administrator=True)
    async def setup_config(self, interaction: discord.Interaction, mod_log: discord.TextChannel):
        async with async_session() as session:
            stmt = select(GuildConfig).where(GuildConfig.guild_id == interaction.guild_id)
            config = (await session.execute(stmt)).scalar_one_or_none()
            
            if not config:
                config = GuildConfig(guild_id=interaction.guild_id)
                session.add(config)
            
            config.mod_log_channel_id = mod_log.id
            await session.commit()
            
        await interaction.response.send_message(f"✅ Mod-log channel set to {mod_log.mention}.", ephemeral=True)

async def setup(bot):
    await bot.add_cog(ConfigCog(bot))
