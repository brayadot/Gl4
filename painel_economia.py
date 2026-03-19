import discord
from discord.ext import commands
from discord.ui import View, Button
import json

DATABASE = "database/economia.json"


def carregar():
    with open(DATABASE, "r") as f:
        return json.load(f)


def salvar(data):
    with open(DATABASE, "w") as f:
        json.dump(data, f, indent=4)


class PainelEconomiaView(View):

    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Adicionar dinheiro", style=discord.ButtonStyle.green)
    async def add(self, interaction: discord.Interaction, button: Button):

        await interaction.response.send_message(
            "Use:\n`!addmoney @usuario valor`",
            ephemeral=True
        )

    @discord.ui.button(label="Remover dinheiro", style=discord.ButtonStyle.red)
    async def remove(self, interaction: discord.Interaction, button: Button):

        await interaction.response.send_message(
            "Use:\n`!removemoney @usuario valor`",
            ephemeral=True
        )

    @discord.ui.button(label="Definir saldo", style=discord.ButtonStyle.blurple)
    async def set(self, interaction: discord.Interaction, button: Button):

        await interaction.response.send_message(
            "Use:\n`!setmoney @usuario valor`",
            ephemeral=True
        )

    @discord.ui.button(label="Ver saldo", style=discord.ButtonStyle.gray)
    async def ver(self, interaction: discord.Interaction, button: Button):

        await interaction.response.send_message(
            "Use:\n`!saldo @usuario`",
            ephemeral=True
        )


class PainelEconomia(commands.Cog):

    def __init__(self, bot):
        self.bot = bot


    @commands.command()
    @commands.has_permissions(administrator=True)
    async def paineladmeco(self, ctx):

        embed = discord.Embed(
            title="⚙️ Painel Administrativo da Economia",
            description="Use os botões abaixo para gerenciar a economia.",
            color=discord.Color.red()
        )

        embed.add_field(
            name="Funções",
            value="💰 adicionar dinheiro\n"
                  "💸 remover dinheiro\n"
                  "⚙️ definir saldo\n"
                  "👁 ver saldo",
            inline=False
        )

        await ctx.send(embed=embed, view=PainelEconomiaView())


    @commands.command()
    @commands.has_permissions(administrator=True)
    async def addmoney(self, ctx, membro: discord.Member, valor: int):

        data = carregar()
        uid = str(membro.id)

        if uid not in data:
            data[uid] = 0

        data[uid] += valor
        salvar(data)

        await ctx.send(f"💰 {valor} créditos adicionados para {membro.mention}")


    @commands.command()
    @commands.has_permissions(administrator=True)
    async def removemoney(self, ctx, membro: discord.Member, valor: int):

        data = carregar()
        uid = str(membro.id)

        if uid not in data:
            data[uid] = 0

        data[uid] -= valor
        salvar(data)

        await ctx.send(f"💸 {valor} créditos removidos de {membro.mention}")


    @commands.command()
    @commands.has_permissions(administrator=True)
    async def setmoney(self, ctx, membro: discord.Member, valor: int):

        data = carregar()

        data[str(membro.id)] = valor

        salvar(data)

        await ctx.send(
            f"⚙️ O saldo de {membro.mention} agora é **{valor} créditos**"
        )


async def setup(bot):
    await bot.add_cog(PainelEconomia(bot))