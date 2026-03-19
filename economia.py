import discord
from discord.ext import commands
from discord.ui import View, Button, Select
import json
import random
import time

DATABASE = "database/economia.json"

LOJA = {
    "vip": {
        "nome": "Laranja",
        "preco": 5000,
        "cargo_id": 1483157307020804166
    },
    "elite": {
        "nome": "Rosa",
        "preco": 8000,
        "cargo_id": 1483157251026980926
    },
    "campeao": {
        "nome": "Azul",
        "preco": 12000,
        "cargo_id": 1483157182458368264
    }
}


def carregar():
    with open(DATABASE, "r") as f:
        return json.load(f)


def salvar(data):
    with open(DATABASE, "w") as f:
        json.dump(data, f, indent=4)


def saldo(user_id):
    data = carregar()
    return data.get(str(user_id), 0)


def adicionar(user_id, valor):
    data = carregar()
    uid = str(user_id)

    if uid not in data:
        data[uid] = 0

    data[uid] += valor
    salvar(data)


def remover(user_id, valor):
    data = carregar()
    uid = str(user_id)

    if uid not in data:
        data[uid] = 0

    data[uid] -= valor
    salvar(data)


class LojaView(View):

    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Comprar", style=discord.ButtonStyle.green)
    async def comprar(self, interaction: discord.Interaction, button: Button):

        options = []

        for key, item in LOJA.items():
            options.append(
                discord.SelectOption(
                    label=item["nome"],
                    description=f"Preço: {item['preco']}"
                )
            )

        select = LojaSelect(options)

        view = View()
        view.add_item(select)

        await interaction.response.send_message(
            "Escolha o item:",
            view=view,
            ephemeral=True
        )


class LojaSelect(Select):

    def __init__(self, options):
        super().__init__(
            placeholder="Escolha o item",
            options=options
        )

    async def callback(self, interaction: discord.Interaction):

        nome_item = self.values[0]

        item = None

        for i in LOJA.values():
            if i["nome"] == nome_item:
                item = i

        if item is None:
            return

        user = interaction.user
        money = saldo(user.id)

        if money < item["preco"]:
            await interaction.response.send_message(
                "❌ Você não tem dinheiro suficiente.",
                ephemeral=True
            )
            return

        remover(user.id, item["preco"])

        cargo = interaction.guild.get_role(item["cargo_id"])

        if cargo:
            await user.add_roles(cargo)

        await interaction.response.send_message(
            f"✅ Você comprou **{item['nome']}**!",
            ephemeral=True
        )


class Economia(commands.Cog):

    def __init__(self, bot):
        self.bot = bot
        self.cooldown_msg = {}

    @commands.Cog.listener()
    async def on_message(self, message):

        if message.author.bot:
            return

        now = time.time()
        uid = message.author.id

        if uid not in self.cooldown_msg or now - self.cooldown_msg[uid] > 30:

            adicionar(uid, random.randint(1, 3))
            self.cooldown_msg[uid] = now

    @commands.command()
    async def saldo(self, ctx):

        money = saldo(ctx.author.id)

        embed = discord.Embed(
            title="💰 Saldo",
            description=f"Você possui **{money} créditos**",
            color=discord.Color.green()
        )

        await ctx.send(embed=embed)

    @commands.command()
    @commands.cooldown(1, 10800, commands.BucketType.user)
    async def trabalhar(self, ctx):

        ganho = random.randint(200, 500)

        adicionar(ctx.author.id, ganho)

        await ctx.send(
            f"💼 {ctx.author.mention} trabalhou e ganhou **{ganho} créditos**"
        )

    @commands.command()
    async def rankeco(self, ctx):

        data = carregar()

        ranking = sorted(data.items(), key=lambda x: x[1], reverse=True)[:10]

        desc = ""

        for i, (user_id, money) in enumerate(ranking, start=1):
            desc += f"{i}° <@{user_id}> — {money}\n"

        embed = discord.Embed(
            title="🏆 Ranking dos mais ricos",
            description=desc,
            color=discord.Color.gold()
        )

        await ctx.send(embed=embed)

    @commands.command()
    async def emprestar(self, ctx, membro: discord.Member, valor: int):

        if saldo(ctx.author.id) < valor:
            await ctx.send("❌ Você não tem dinheiro suficiente.")
            return

        remover(ctx.author.id, valor)
        adicionar(membro.id, valor)

        await ctx.send(
            f"💸 {ctx.author.mention} emprestou **{valor} créditos** para {membro.mention}"
        )

    @commands.command()
    async def apostar(self, ctx, escolha: str, valor: int):

        escolha = escolha.lower()

        if escolha not in ["cara", "coroa"]:
            await ctx.send("Escolha **cara** ou **coroa**.")
            return

        if saldo(ctx.author.id) < valor:
            await ctx.send("❌ Dinheiro insuficiente.")
            return

        resultado = random.choice(["cara", "coroa"])

        if escolha == resultado:

            ganho = valor * 2
            adicionar(ctx.author.id, ganho)

            await ctx.send(
                f"🪙 Resultado: **{resultado}**\nVocê ganhou **{ganho} créditos**!"
            )

        else:

            remover(ctx.author.id, valor)

            await ctx.send(
                f"🪙 Resultado: **{resultado}**\nVocê perdeu **{valor} créditos**."
            )

    @commands.command()
    async def loja(self, ctx):

        desc = ""

        for item in LOJA.values():
            desc += f"**{item['nome']}** — {item['preco']} créditos\n"

        embed = discord.Embed(
            title="🛒 Loja",
            description=desc,
            color=discord.Color.blue()
        )

        await ctx.send(embed=embed, view=LojaView())


async def setup(bot):
    await bot.add_cog(Economia(bot))