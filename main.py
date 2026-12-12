import discord
from discord.ext import commands
import logging
from dotenv import load_dotenv
import os

load_dotenv()

token = os.getenv("DISCORD_TOKEN")
if token is None:
    raise ValueError("DISCORD_TOKEN not found in .env file")


handler = logging.FileHandler(filename='discord.log', encoding='utf-8', mode='w')
intents = discord.Intents.default() #has variable "intents" that takes in the intents default funciton
intents.message_content = True #manually enable message content intent
intents.members = True #manually enable member intent

bot = commands.Bot(command_prefix='$', intents=intents) #references the bot using the $ symbol prefix that would then have access to all intents declared and enabled

@bot.event
async def on_ready():
    print(f"logged in as, {bot.user.name}")

bot.run(token, log_handler=handler, log_level=logging.DEBUG)