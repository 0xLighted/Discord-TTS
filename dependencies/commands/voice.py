from discord import SlashCommandGroup

voice = SlashCommandGroup('voice', description="Collection of commands for voice channels")

@voice.command(name='join', description='Joins a voice channel with the user')
async def join(ctx):
	bot_vc = ctx.voice_client
	author_vc = ctx.author.voice

	if bot_vc:
		await ctx.send_response("I am already connected to a voice channel.", ephemeral=True)
		return

	if author_vc:
		await author_vc.channel.connect()
		await ctx.send_response("`Connected to` **%s**" % author_vc.channel.name, ephemeral=True)
		return True

	if bot_vc.channel.id != author_vc.channel.id:
		await ctx.send_response("I can't speak on your behalf if you're not with me.", ephemeral=True)
		return
	
	await ctx.send_response("I can't join you if you are not in a voice channel.", ephemeral=True)


@voice.command(name='dc', description='Disconnects from the current voice channel')
async def leave(ctx):
	bot_vc = ctx.voice_client
	author_vc = ctx.author.voice

	if not bot_vc:
		await ctx.send_response("I am not in a voice channel bozo. :skull:")
		return
		
	if author_vc and author_vc.channel.id == bot_vc.channel.id:
		await bot_vc.disconnect()
		await ctx.message.add_reaction("👍")
		return True

	await ctx.send_response("Are you talking to me? Can't hear you, you're not in my voice channel.")
