import discord
from discord.ext import commands
import re

LINK_REGEX = r"(discord\.gg|discord\.com/invite)"

class Moderacao(commands.Cog):

    def __init__(self, bot):
        self.bot = bot
        self.canais_bloqueados = [1482448946604277800]  # IDs de canais onde comandos são proibidos

    # impedir comandos em certos canais e bloquear convites
    @commands.Cog.listener()
    async def on_message(self, message):

        if message.author.bot:
            return

        # bloqueio de convites
        if re.search(LINK_REGEX, message.content.lower()):
            if not message.author.guild_permissions.manage_messages:
                await message.delete()
                await message.channel.send(
                    f"{message.author.mention} convites de outros servidores não são permitidos.",
                    delete_after=5
                )
                return

        # impedir comandos em canais bloqueados
        if message.channel.id in self.canais_bloqueados:
            if message.content.startswith("!"):
                if not message.author.guild_permissions.manage_messages:
                    await message.channel.send(
                        f"{message.author.mention} você não pode usar comandos aqui!",
                        delete_after=5
                    )
                    return

    # comando para definir canal sem comandos
    @commands.command()
    @commands.has_permissions(administrator=True)
    async def bloquearcomandos(self, ctx, canal: discord.TextChannel):

        self.canais_bloqueados.append(canal.id)

        await ctx.send(f"Comandos bloqueados em {canal.mention}")

    # mute
    @commands.command()
    @commands.has_permissions(manage_roles=True)
    async def mute(self, ctx, membro: discord.Member):

        role = discord.utils.get(ctx.guild.roles, name="Mutado")

        if not role:
            role = await ctx.guild.create_role(name="Mutado")

            for canal in ctx.guild.channels:
                await canal.set_permissions(role, send_messages=False)

        await membro.add_roles(role)

        await ctx.send(f"{membro.mention} foi silenciado.")

    # unmute
    @commands.command()
    @commands.has_permissions(manage_roles=True)
    async def unmute(self, ctx, membro: discord.Member):

        role = discord.utils.get(ctx.guild.roles, name="Mutado")

        if role in membro.roles:
            await membro.remove_roles(role)

        await ctx.send(f"{membro.mention} não está mais silenciado.")

    # kick
    @commands.command()
    @commands.has_permissions(kick_members=True)
    async def kick(self, ctx, membro: discord.Member, *, motivo="Não informado"):

        await membro.kick(reason=motivo)

        await ctx.send(f"{membro} foi expulso. Motivo: {motivo}")

    # ban
    @commands.command()
    @commands.has_permissions(ban_members=True)
    async def ban(self, ctx, membro: discord.Member, *, motivo="Não informado"):

        await membro.ban(reason=motivo)

        await ctx.send(f"{membro} foi banido. Motivo: {motivo}")

    # slowmode
    @commands.command()
    @commands.has_permissions(manage_channels=True)
    async def slowmode(self, ctx, segundos: int):

        await ctx.channel.edit(slowmode_delay=segundos)

        await ctx.send(f"Slowmode definido para {segundos} segundos.")

    # limpar mensagens
    @commands.command()
    @commands.has_permissions(manage_messages=True)
    async def limpar(self, ctx, quantidade: int = 5):
        if quantidade < 1:
            await ctx.send("❌ Você precisa informar pelo menos 1 mensagem para apagar!")
            return

        total = 0
        while quantidade > 0:
            apagar = min(quantidade, 100)
            deleted = await ctx.channel.purge(limit=apagar + 1)  # +1 apaga o comando
            total += len(deleted) - 1
            quantidade -= apagar

        embed = discord.Embed(
            title="🧹 Limpeza concluída",
            description=f"Foram apagadas {total} mensagens.",
            color=discord.Color.green()
        )
        await ctx.send(embed=embed, delete_after=5)


async def setup(bot):
    await bot.add_cog(Moderacao(bot))