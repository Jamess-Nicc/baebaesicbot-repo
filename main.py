import discord
from discord.ext import commands
import logging
from dotenv import load_dotenv
import os
from aiohttp import web #lightweight http import for render free hosting

load_dotenv()

token = os.getenv("DISCORD_TOKEN")
if token is None:
    raise ValueError("DISCORD_TOKEN not found in .env file")


handler = logging.FileHandler(filename='discord.log', encoding='utf-8', mode='w')
intents = discord.Intents.default() #has variable "intents" that takes in the intents default funciton
intents.message_content = True #manually enable message content intent
intents.members = True #manually enable member intent

bot = commands.Bot(command_prefix='$', intents=intents) #references the bot using the $ symbol prefix that would then have access to all intents declared and enabled

#lightweight web server for Render hosting
async def health_check(request):
    return web.Response(text="Bot is running!")

async def setup_hook():
    app = web.Application()
    app.router.add_get('/', health_check)
    runner = web.AppRunner(app)
    await runner.setup()

    port = int(os.environ.get("PORT", 8080))
    site = web.TCPSite(runner, '0.0.0.0', port)
    await site.start()
    print(f"Web server listening on port {port}")

bot.setup_hook = setup_hook


server_role_one = "very smart and cool guy"

@bot.event
async def on_ready():
    print(f"logged in as, {bot.user.name}")

@bot.event
async def on_member_join(member):
    await member.send(f"Welcome to the server. {member.name}!")

@bot.event
async def on_message(message):
    if message.author == bot.user: #prevents the user from endlessly replying to their own bot prompt
        return

    if "shit" in message.content.lower():
        await message.delete()
        await message.channel.send(f"{message.author.mention} said {message.content}. This is not allowed.")

    await bot.process_commands(message) #allows the bot to process the other commands while overriding the others. make sure to have it after the on message event always.

#This is a bot command decorator. When we type "!Hello", this command will be triggered.
@bot.command()
async def hello(ctx):
    await ctx.send(f"Hello {ctx.author.mention}!") #ctx means context. basically what send does is send the command back to the channel where it was mentioned

@bot.command()
async def assign(ctx):
    role = discord.utils.get(ctx.guild.roles, name=server_role_one)
    if role: #checks if role does actually exist
        await ctx.author.add_roles(role)
        await ctx.send(f"{ctx.author.mention} is now assigned to {server_role_one}")
    else: #checks if role does not exist
        await ctx.send("This role does not exist")

@bot.command()
async def remove(ctx):
    role = discord.utils.get(ctx.guild.roles, name=server_role_one)
    if role:  # checks if role does actually exist
        await ctx.author.remove_roles(role)
        await ctx.send(f"{ctx.author.mention} has removed the role:  {server_role_one}")
    else:  # checks if role does not exist
        await ctx.send("This role does not exist")
@bot.command()
@commands.has_role(server_role_one) #another decorator in another decorator (sort of), to check if someone has a specific role to execute a specific command
async def secret(ctx):
    await ctx.send("You have met the minimum requirement to gain access to this command")

@secret.error #decorator for graceful error handling for the secret function
async def secret_error(ctx, error): #takes error and context parameters
    if isinstance(error, commands.MissingRole): #makes error handling more robust
        await ctx.send("You do not have permission to use this command") #prints out to reflect error on user's end

@bot.command()
async def dm(ctx, *, msg):
    await ctx.author.send(f"You said {msg}")

@bot.command()
async def reply(ctx):
    await ctx.reply("This is a reply to your message")

@bot.command()
async def poll(ctx, *, question):
    embed = discord.Embed(title="Poll", color=discord.Color.green(), description=question)
    poll_message = await ctx.send(embed=embed)
    await poll_message.add_reaction("👌")
    await poll_message.add_reaction("👎")


bot.run(token, log_handler=handler, log_level=logging.DEBUG)