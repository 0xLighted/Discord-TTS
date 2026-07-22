from discord import SlashCommandGroup, Option, Embed, Color

from math import floor
from re import compile
from prettytable import PrettyTable
from replit import db

from dependencies.functions.buttons import PageButtons
from dependencies.functions.fake_you import _filter, VOICES, VOICES_CATE
from dependencies.functions.pages import createPage

list = SlashCommandGroup('list', description='Displays a list')
MAX_FIELDS = 25

@list.command(name='voices', description='Displays a list of all available voices')
async def voices(ctx,
				 category: Option(int, name='category', description="Filters voices with selected category, -1 for all", min_value=0, max_value=len(VOICES_CATE.index)-1, default=-1),
				 page: Option(int, name='page', description="Skips to the page page number", min_value=0, max_value=floor(len(VOICES.index)/MAX_FIELDS), default=0)):
	cate = VOICES_CATE.iloc[category].values if category >= 0 else ['', 'All Voices']
	voices = _filter(VOICES,
					'category',
					cate[0]
				   ) if category >= 0 else VOICES

	embed = Embed(
		title = cate[1],
		description = "Voices are all possible thanks to [FakeYou.com](https://fakeyou.com/)!",
		color = Color.random()
	)
	
	pageEmbed = createPage(page, voices, embed)
	view = PageButtons(createPage, voices, page)
	
	await ctx.send_response(embed=pageEmbed, view=view)


@list.command(name='categories', description='Displays a list of all available categories')
async def categories(ctx,
					 page: Option(int, name='page', description="Skips to the page page number", min_value=0, max_value=floor(len(VOICES_CATE.index)/25), default=0)):
	embed = Embed(
		title = "Categories",
		description = "Voices are all possible thanks to [FakeYou.com](https://fakeyou.com/)!",
		color = Color.random()
	)
	
	pageEmbed = createPage(page, VOICES_CATE, embed)
	view = PageButtons(createPage, VOICES_CATE, page)
	
	await ctx.send_response(embed=pageEmbed, view=view)


@list.command(name='search', description='Seaches for a voice containing the specified keyword')
async def search(ctx, 
				keyword: Option(str, name='keyword', description='The word to search for', required=True)):
	r = compile(f".*{keyword.lower()}")
	t = VOICES['title'].apply(lambda x: r.match(x.lower())).dropna()

	voice_arr = VOICES.iloc[t.index]

	embed = Embed(
		title = 'Seach results for "%s"' % keyword,
		description = "Voices are all possible thanks to [FakeYou.com](https://fakeyou.com/)!",
		color = Color.random()
	)
					
	pageEmbed = createPage(0, voice_arr, embed)
	view = PageButtons(createPage, voice_arr, 0)
	
	await ctx.send_response(embed=pageEmbed, view=view)
