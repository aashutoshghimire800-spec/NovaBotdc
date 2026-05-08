import discord
from discord.ext import commands
import aiohttp
from typing import List, Optional

from core.config import settings
from core.logger import logger, setup_logging
from database.base import init_db

class NovaShield(commands.Bot):
    def __init__(self) -> None:
        setup_logging(debug=settings.DEBUG)
        
        intents = discord.Intents.default()
        intents.message_content = True
        intents.members = True
        intents.presences = False  # Privacy first
        
        super().__init__(
            command_prefix=commands.when_mentioned_or(settings.PREFIX),
            intents=intents,
            help_command=None,
            owner_ids=set(settings.OWNER_IDS)
        )
        
        self.session: Optional[aiohttp.ClientSession] = None
        self.initial_extensions: List[str] = [
            "cogs.security",
            "cogs.mod",
            "cogs.config",
            "cogs.meta"
        ]

    async def setup_hook(self) -> None:
        """Called when the bot is starting up."""
        logger.info("system.startup", status="initializing_db")
        await init_db()
        
        self.session = aiohttp.ClientSession()
        
        for ext in self.initial_extensions:
            try:
                # We will create these cogs later, so we'll wrap in try-except
                # to allow the bot to start even if some cogs are missing during development.
                await self.load_extension(ext)
                logger.info("system.extension_loaded", extension=ext)
            except Exception as e:
                logger.error("system.extension_failed", extension=ext, error=str(e))

    async def on_ready(self) -> None:
        logger.info(
            "system.ready",
            user=str(self.user),
            user_id=self.user.id,
            guilds=len(self.guilds)
        )

    async def close(self) -> None:
        """Cleanly close sessions and connections."""
        logger.info("system.shutdown", status="closing_connections")
        if self.session:
            await self.session.close()
        await super().close()
