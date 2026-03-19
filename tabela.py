import discord
from discord.ext import commands
import json
import os

ARQUIVO = "database/tabela.json"
CONFIG = "database/tabela_config.json"

def carregar():
    if not os.path.exists(ARQUIVO):
        return {}
    with open(ARQUIVO, "r") as f:
        return json.load(f)

def salvar(data):
    with open(ARQUIVO, "w") as f:
        json.dump(data, f, indent=4)

def carregar_config():
    if not os.path.exists(CONFIG):
        return {}
    with open(CONFIG, "r") as f:
        return json.load(f)

def salvar_config(data):
    with open(CONFIG, "w") as f:
        json.dump(data, f, indent=4)


class Tabela(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.tabela = carregar()
        self.config = carregar_config()

    def gerar_embed(self):
        ranking = sorted(
            self.tabela.items(),
            key=lambda x: x[1]["pontos"],
            reverse=True
        )

        descricao = ""
        pos = 1

        for cargo_id, dados in ranking:
            descricao += (
                f"{pos}° - <@&{cargo_id}> ({dados['pontos']} pontos)\n"
                f"- VIT: {dados['vitorias']} | DER: {dados['derrotas']} | J: {dados['jogos']}\n\n"
            )
            pos += 1

        embed = discord.Embed(
            title="🏆 Tabela de Eliminatórias",
            description=(
                "## Início de temporada\n\n"
                "__Classificação atual das equipes.__\n\n"
                "## Semana 1 ##\n\n"
                f"{descricao}"
            ),
            color=discord.Color.blue()
        )

        return embed

    async def atualizar_tabela(self):
        if "canal_id" not in self.config or "mensagem_id" not in self.config:
            return

        canal = self.bot.get_channel(self.config["canal_id"])
        if canal is None:
            return

        try:
            mensagem = await canal.fetch_message(self.config["mensagem_id"])
        except:
            return

        embed = self.gerar_embed()
        await mensagem.edit(embed=embed)

    @commands.command()
    @commands.has_permissions(administrator=True)
    async def setuptabela(self, ctx, canal: discord.TextChannel):
        embed = self.gerar_embed()
        msg = await canal.send(embed=embed)

        self.config["canal_id"] = canal.id
        self.config["mensagem_id"] = msg.id
        salvar_config(self.config)

        await ctx.send(f"✅ Tabela enviada em {canal.mention}!")

    @commands.command()
    @commands.has_permissions(administrator=True)
    async def addtime(self, ctx, cargo: discord.Role):
        cargo_id = str(cargo.id)

        if cargo_id in self.tabela:
            await ctx.send("❌ Esse time já existe!")
            return

        self.tabela[cargo_id] = {
            "pontos": 0,
            "vitorias": 0,
            "derrotas": 0,
            "jogos": 0
        }

        salvar(self.tabela)
        await self.atualizar_tabela()

        await ctx.send(f"✅ Time {cargo.name} adicionado!")

    @commands.command()
    @commands.has_permissions(administrator=True)
    async def vitoria(self, ctx, vencedor: discord.Role, perdedor: discord.Role):
        v_id = str(vencedor.id)
        p_id = str(perdedor.id)

        if v_id not in self.tabela or p_id not in self.tabela:
            await ctx.send("❌ Um dos times não está na tabela!")
            return

        self.tabela[v_id]["vitorias"] += 1
        self.tabela[v_id]["pontos"] += 3
        self.tabela[v_id]["jogos"] += 1

        self.tabela[p_id]["derrotas"] += 1
        self.tabela[p_id]["jogos"] += 1

        salvar(self.tabela)
        await self.atualizar_tabela()

        await ctx.send(f"🏆 {vencedor.mention} venceu {perdedor.mention}!")


async def setup(bot):
    await bot.add_cog(Tabela(bot))