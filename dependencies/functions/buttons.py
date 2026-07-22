from discord import ButtonStyle, Interaction
from discord.ui import View, Button, button

from math import ceil

class PageButtons(View):
	def __init__(self, pageFunc, items, page=0):
		super().__init__(timeout=60.0)
		self.func = pageFunc
		self.items = items

		self.page = page
		self.max_pg_num = ceil(len(self.items.index)/25) - 1
	

	async def on_timeout(self):
		print("Timed out")
		self.clear_items()

	# async def interaction_check(button: Button, interaction: Interaction):
	# 	print(interaction.message.author.name + " - " + interaction.user.name)
		# return interaction.message.author.id == interaction.user.id

	@button(style=ButtonStyle.primary, emoji="⏪")
	async def start_callback(self, button: Button, interaction: Interaction):
		if self.page <= 0: return
		self.page = 0
		
		embed = self.func(self.page,
						  self.items,
						  interaction.message.embeds[0],
						 )
		
		await interaction.message.edit(embed=embed)
	
	@button(style=ButtonStyle.primary, emoji="◀")
	async def prev_callback(self, button: Button, interaction: Interaction):
		if self.page <= 0: return
		self.page -= 1
		
		embed = self.func(self.page,
						  self.items,
						  interaction.message.embeds[0],
						 )
		
		await interaction.message.edit(embed=embed)
		
	@button(style=ButtonStyle.primary, emoji="▶")
	async def next_callback(self, button: Button, interaction: Interaction):
		if self.page >= self.max_pg_num: return
		self.page += 1
		
		embed = self.func(self.page,
						  self.items,
						  interaction.message.embeds[0],
						 )
		
		await interaction.message.edit(embed=embed)
		
	@button(style=ButtonStyle.primary, emoji="⏩")
	async def last_callback(self, button: Button, interaction: Interaction):
		if self.page >= self.max_pg_num: return
		self.page = self.max_pg_num
			
		embed = self.func(self.page,
						  self.items,
						  interaction.message.embeds[0],
						 )
		
		await interaction.message.edit(embed=embed)

	

# class 