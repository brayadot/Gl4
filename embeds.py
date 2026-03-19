import discord
from discord.ext import commands

class Embeds(commands.Cog):

    def __init__(self, bot):
        self.bot = bot

    @commands.command()
    @commands.has_permissions(manage_messages=True)
    async def embed(self, ctx, canal: discord.TextChannel, titulo, *, descricao):

        embed = discord.Embed(
            title=titulo,
            description=descricao,
            color=discord.Color.blue()
        )

        embed.set_footer(text=f"Enviado por {ctx.author}", icon_url=ctx.author.display_avatar.url)

        await canal.send(embed=embed)

        await ctx.send("Embed enviada com sucesso.")

async def setup(bot):
    await bot.add_cog(Embeds(bot))