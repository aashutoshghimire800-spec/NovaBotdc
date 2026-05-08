import discord
from discord import app_commands
from discord.ext import commands
import time

class MetaCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.start_time = time.time()

    @app_commands.command(name="ping", description="Checks the bot's latency.")
    async def ping(self, interaction: discord.Interaction):
        latency = round(self.bot.latency * 1000)
        await interaction.response.send_message(f"🏓 Pong! Latency: {latency}ms")

    @app_commands.command(name="stats", description="Displays bot statistics.")
    async def stats(self, interaction: discord.Interaction):
        uptime = round(time.time() - self.start_time)
        hours, remainder = divmod(uptime, 3600)
        minutes, seconds = divmod(remainder, 60)
        
        embed = discord.Embed(title="Nova Shield Stats", color=discord.Color.blue())
        embed.add_field(name="Uptime", value=f"{hours}h {minutes}m {seconds}s")
        embed.add_field(name="Guilds", value=len(self.bot.guilds))
        embed.add_field(name="Latency", value=f"{round(self.bot.latency * 1000)}ms")
        
        await interaction.response.send_message(embed=embed)

async def setup(bot):
    await bot.add_cog(MetaCog(bot))
