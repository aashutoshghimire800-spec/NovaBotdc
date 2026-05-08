import asyncio
import os
import load_dotenv
from core.bot import NovaShield
from core.logger import logger
import webserver 

# Load environment variables from .env
load_dotenv()

async def main():
    """Entry point for the Nova Shield bot."""
    bot = NovaShield()
    
    try:
        async with bot:
            token = os.getenv("MTUwMjI5NzI4ODQ4NjI5MzY4NQ.G_T_d3.wkbkSaX-ldn43nLlrPYvRhzT9lqggdqhbAXeKQ")
            if not token:
                logger.critical("system.startup_failed", error="BOT_TOKEN not found in environment")
                return
                
            await bot.start(token)
    except KeyboardInterrupt:
        pass
    except Exception as e:
        logger.critical("system.runtime_error", error=str(e))

if __name__ == "__main__":
    asyncio.run(main())


webserver.keep_alive()
bot.run(MTUwMjI5NzI4ODQ4NjI5MzY4NQ.G_T_d3.wkbkSaX-ldn43nLlrPYvRhzT9lqggdqhbAXeKQ)