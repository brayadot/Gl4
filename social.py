import discord
from discord.ext import commands
import json
import os
import random
from datetime import datetime

# 🔗 integração com economia
from cogs.economia import saldo, remover, adicionar

ARQUIVO = "database/casamentos.json"

def carregar():
    if not os.path.exists(ARQUIVO):
        return {}
    with open(ARQUIVO, "r") as f:
        return json.load(f)

def salvar(data):
    with open(ARQUIVO, "w") as f:
        json.dump(data, f, indent=4)


class Social(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.casamentos = carregar()

    # 💍 CASAR
    @commands.command()
    async def casar(self, ctx, membro: discord.Member):
        user_id = str(ctx.author.id)
        alvo_id = str(membro.id)

        if membro.id == ctx.author.id:
            await ctx.send("🤨 Você não pode casar consigo mesmo.")
            return

        if user_id in self.casamentos:
            await ctx.send("❌ Você já está casado!")
            return

        if alvo_id in self.casamentos:
            await ctx.send("❌ Essa pessoa já está casada!")
            return

        money = saldo(ctx.author.id)

        if money < 10000:
            await ctx.send("💸 Você precisa de 10.000 créditos para casar!")
            return

        await ctx.send(f"💍 {membro.mention}, você aceita casar com {ctx.author.mention}? (sim/não)")

        def check(m):
            return m.author == membro and m.channel == ctx.channel

        try:
            msg = await self.bot.wait_for("message", timeout=30.0, check=check)
        except:
            await ctx.send("⏰ Pedido expirou!")
            return

        if msg.content.lower() != "sim":
            await ctx.send("💔 Pedido recusado!")
            return

        remover(ctx.author.id, 10000)

        data = datetime.now().strftime("%d/%m/%Y")

        self.casamentos[user_id] = {
            "parceiro": alvo_id,
            "data": data
        }
        self.casamentos[alvo_id] = {
            "parceiro": user_id,
            "data": data
        }

        salvar(self.casamentos)

        await ctx.send(f"💖 {ctx.author.mention} e {membro.mention} agora estão casados!")

    # 💔 DIVORCIAR
    @commands.command()
    async def divorciar(self, ctx):
        user_id = str(ctx.author.id)

        if user_id not in self.casamentos:
            await ctx.send("❌ Você não está casado!")
            return

        if saldo(ctx.author.id) < 2000:
            await ctx.send("💸 Você precisa de 2.000 créditos para se divorciar.")
            return

        parceiro_id = self.casamentos[user_id]["parceiro"]

        remover(ctx.author.id, 2000)

        del self.casamentos[user_id]
        if parceiro_id in self.casamentos:
            del self.casamentos[parceiro_id]

        salvar(self.casamentos)

        await ctx.send("💔 Vocês se divorciaram...")

    # 💑 VER CASAL
    @commands.command()
    async def casal(self, ctx, membro: discord.Member = None):
        membro = membro or ctx.author
        user_id = str(membro.id)

        if user_id not in self.casamentos:
            await ctx.send("❌ Essa pessoa não está casada!")
            return

        parceiro_id = self.casamentos[user_id]["parceiro"]
        data = self.casamentos[user_id]["data"]

        parceiro = self.bot.get_user(int(parceiro_id))

        await ctx.send(f"💑 {membro.mention} está casado com {parceiro.mention}\n📅 Desde: {data}")

    # 🎁 PRESENTEAR
    @commands.command()
    async def presentear(self, ctx, membro: discord.Member, valor: int):

        if membro.bot:
            await ctx.send("🤖 Você não pode presentear bots.")
            return

        if valor <= 0:
            await ctx.send("❌ Valor inválido.")
            return

        if saldo(ctx.author.id) < valor:
            await ctx.send("❌ Você não tem dinheiro suficiente.")
            return

        remover(ctx.author.id, valor)
        adicionar(membro.id, valor)

        await ctx.send(
            f"🎁 {ctx.author.mention} presenteou {membro.mention} com **{valor} créditos**!"
        )

    # 🤗 ABRAÇAR
    @commands.command()
    async def abracar(self, ctx, membro: discord.Member):
        await ctx.send(f"🤗 {ctx.author.mention} abraçou {membro.mention}!")

    # 💋 BEIJAR
    @commands.command()
    async def beijar(self, ctx, membro: discord.Member):
        user_id = str(ctx.author.id)

        if user_id in self.casamentos and self.casamentos[user_id]["parceiro"] == str(membro.id):
            await ctx.send(f"💖 {ctx.author.mention} deu um beijo apaixonado em {membro.mention}!")
        else:
            await ctx.send(f"😳 {ctx.author.mention} tentou beijar {membro.mention}... clima estranho...")

    # 👊 BATER
    @commands.command()
    async def bater(self, ctx, membro: discord.Member):
        await ctx.send(f"👊 {ctx.author.mention} deu um soco em {membro.mention}!")

    # 😂 ZOAR
    @commands.command()
    async def zoar(self, ctx, membro: discord.Member):
        frases = [
            "foi jantado ao vivo 🍽️",
            "sumiu do mapa 🗺️",
            "tomou 3x0 sem reação 💀",
            "foi humilhado em HD 📺",
            "quitou da partida 🏃"
        ]

        await ctx.send(f"😂 {membro.mention} {random.choice(frases)}")


async def setup(bot):
    await bot.add_cog(Social(bot))