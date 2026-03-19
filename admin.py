import discord
from discord.ext import commands

class Admin(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command()
    @commands.has_permissions(administrator=True)
    async def reload(self, ctx, cog: str):
        try:
            await self.bot.reload_extension(f"cogs.{cog}")
            await ctx.send(f"♻️ Cog **{cog}** recarregada com sucesso.")
        except Exception as e:
            await ctx.send(f"❌ Erro ao recarregar: {e}")

async def setup(bot):
    await bot.add_cog(Admin(bot))
    
    @commands.command()
    @commands.has_permissions(administrator=True)
    async def reloadall(self, ctx):
        sucesso = []
        erros = []

        for extension in list(self.bot.extensions):
            try:
                await self.bot.reload_extension(extension)
                sucesso.append(extension)
            except Exception as e:
                erros.append(f"{extension} → {e}")

        msg = "♻️ Cogs recarregadas:\n" + "\n".join(sucesso)
        if erros:
            msg += "\n\n❌ Erros:\n" + "\n".join(erros)

        await ctx.send(msg)