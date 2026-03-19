import discord
from discord.ext import commands, tasks
import json
import asyncio
from datetime import datetime, timedelta
import config  # seu arquivo de configuração com IDs

ARQUIVO_NIVER = "database/niver.json"

class Aniversario(commands.Cog):

    def __init__(self, bot):
        self.bot = bot
        # Cria o arquivo se não existir
        if not discord.utils.os.path.exists(ARQUIVO_NIVER):
            with open(ARQUIVO_NIVER, "w") as f:
                json.dump({}, f)
        self.verificar_aniversariantes.start()

    # Comando para definir aniversário
    @commands.command()
    async def setniver(self, ctx, data: str):
        """Defina seu aniversário: !setniver DD/MM"""
        try:
            dia, mes = map(int, data.split("/"))
            if not (1 <= dia <= 31 and 1 <= mes <= 12):
                raise ValueError

            with open(ARQUIVO_NIVER, "r") as f:
                aniversarios = json.load(f)

            aniversarios[str(ctx.author.id)] = {"dia": dia, "mes": mes}

            with open(ARQUIVO_NIVER, "w") as f:
                json.dump(aniversarios, f)

            await ctx.reply(f"✅ Seu aniversário foi registrado como {dia}/{mes}", ephemeral=True)

        except ValueError:
            await ctx.reply("❌ Formato inválido! Use DD/MM", ephemeral=True)

    # Task que roda todo dia para checar aniversariantes
    @tasks.loop(hours=24)
    async def verificar_aniversariantes(self):
        await self.bot.wait_until_ready()
        now = datetime.utcnow()
        with open(ARQUIVO_NIVER, "r") as f:
            aniversarios = json.load(f)

        aniversariantes_hoje = []
        for user_id, data in aniversarios.items():
            if data["dia"] == now.day and data["mes"] == now.month:
                user = self.bot.get_user(int(user_id))
                if user:
                    aniversariantes_hoje.append(user)

                    # Adiciona cargo de aniversariante
                    guild = self.bot.get_guild(config.GUILD_ID)
                    membro = guild.get_member(int(user_id))
                    cargo = guild.get_role(config.CARGO_ANIVERSARIO)
                    if cargo not in membro.roles:
                        await membro.add_roles(cargo)

        if aniversariantes_hoje:
            nomes = ", ".join([user.mention for user in aniversariantes_hoje])
            canal = self.bot.get_channel(config.CANAL_ANIVERSARIO)
            await canal.send(f"🎉 Hoje é aniversário de {nomes}! Parabéns! 🎉")

    @verificar_aniversariantes.before_loop
    async def before_loop(self):
        await self.bot.wait_until_ready()
        # Espera até a próxima meia-noite
        amanha = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=1)
        espera = (amanha - datetime.utcnow()).total_seconds()
        await asyncio.sleep(espera)


async def setup(bot):
    await bot.add_cog(Aniversario(bot))