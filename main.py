import discord
from discord.ext import commands
from discord import FFmpegPCMAudio, Option

from keep_alive import keep_alive
from dependencies.functions.fake_you import FakeYou, _filter, VOICES
from dependencies.commands.voice import voice, join
from dependencies.commands.list import list

from os import environ
from asyncio import sleep
from datetime import datetime
from replit import db

intents = discord.Intents.default()
intents.message_content = True
intents.guilds = True
bot = commands.Bot(command_prefix=commands.when_mentioned_or("!"),
                   intents=intents,
                   help_command=None)

bot.add_application_command(voice)
bot.add_application_command(list)


@bot.event
async def on_ready():
    print("Logged in as '{}'".format(bot.user.name))


@bot.slash_command(name="ping", description="Checks latency with pong")
async def ping(ctx):
    await ctx.send_response("Pong! %s" % str(round(bot.latency, 2)),
                            ephemeral=True)


# List of url's for .wav files
queue = []


# @bot.command()
def play(ctx):
    if len(queue) < 1: return

    vc = ctx.voice_client

    if vc.is_playing() or vc.is_paused(): return
    vc.play(FFmpegPCMAudio(queue[0]),
            after=lambda e: (queue.pop(0), play(ctx)))


@bot.slash_command(
    name='speak',
    description='Speaks the given text in the selected voice to a voice channel'
)
async def speak(ctx, voice_index: Option(
    int,
    description="Integer to represent a voice",
    min_value=0,
    max_value=len(VOICES.index),
    name='voice',
    required=True
), text: Option(
    str,
    description=
    "Text for the voice to speak. Note. Avoid using long texts and full caps",
    name='text',
    required=True)):
    # voice_index, text
    vc = ctx.voice_client
    if not vc and not await join(ctx): return
    # Check if the bot and the user are in the same vc

    token = VOICES.iloc[voice_index].values[0]
    request = FakeYou(token, text)
    request.generate()

    embed = discord.Embed(title=_filter(VOICES, 'token',
                                        token)['title'].values[0],
                          description=text,
                          color=discord.Color.orange())
    embed.set_footer(
        text=f"Requested by: {ctx.author} - Status: {request.status}")
    if ctx.response.is_done():
        msg = await ctx.send_followup(embed=embed)
        edit = msg.edit
    else:
        msg = await ctx.send_response(embed=embed)
        edit = msg.edit_original_message

    async def updateMsg():
        await sleep(2.5)
        await request.poll_job()
        embed.set_footer(
            text=f"Requested by: {ctx.author} - Status: {request.status}")
        if request.url:
            embed.url = request.url

        embed.color = discord.Color.green(
        ) if request.status == 'complete_success' else discord.Color.red()

        await edit(embed=embed)

        if request.status not in [
                'complete_success', 'complete_failure', 'dead'
        ]:
            await updateMsg()
    await updateMsg()

    if request.status != 'complete_success': return
    queue.append(request.url)

    play(ctx)


"""
@bot.slash_command(name='confess', description="sends the given msg anonymously. Please use this command to confess a secret or something")
async def confess(ctx, confession: Option(str, description='The confession to send, please only use to send confessions.', required=True)):
	await ctx.send_response('Sent confession anonymously', ephemeral=True)

	embed = discord.Embed(title='Confession', description=confession, color=discord.Color.random(), timestamp=datetime.utcnow())
	await ctx.send(embed=embed)
"""


@bot.slash_command(
    name='confess',
    description=
    "sends the given msg anonymously. Please use this command to confess a secret or something"
)
async def confess(ctx, confession: Option(
    str,
    description='The confession to send, please only use to send confessions.',
    required=True)):
    await ctx.send_response('Sent confession anonymously', ephemeral=True)

    embed = discord.Embed(title='Confession',
                          description=confession,
                          color=discord.Color.random(),
                          timestamp=datetime.utcnow())
    await ctx.send(embed=embed)

    t = str(int(datetime.utcnow().replace(microsecond=0).timestamp()))
    db['confession'].append((str(ctx.author.id), t, confession))


@bot.command()
async def find(ctx, id):
    print(id)
    user = await bot.fetch_users(id)
    await ctx.send(user.__dict__)


# db['confession'] = []
###################################

keep_alive()
bot.run(environ['TOKEN'])
