from math import floor

MAX_FIELDS = 25	

def createPage(pg_num, items, embed):
    # Filter the voices with selected category if given, else return all
    len_items = len(items.index)
    max_pg_num = floor(len_items / MAX_FIELDS)

    embed.set_footer(text=f"Page • {pg_num}/{max_pg_num} - Use the number beside the name to select the voice")
    embed.clear_fields()

    embed.add_field(
        name="Categories",
        value='\n'.join([
            f"**{(pg_num * MAX_FIELDS) + i}** {items.values[(pg_num * MAX_FIELDS) + i][1]}"
            for i in range(MAX_FIELDS) if (pg_num * MAX_FIELDS) + i < len_items
        ]))

    return embed
