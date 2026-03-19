import discord
from discord.ext import commands
import json
import config


# IDs dos cargos por nível
LEVEL_ROLES = {
    5: 1482442324746305656,
    10: 1482442361916362792,
    15: 1482442394287870033
}

class Niveis(commands.Cog):

    def __init__(self, bot):
        self.bot = bot

    # Carrega o banco de dados
    def load_data(self):
        try:
            with open("database/levels.json", "r") as f:
                return json.load(f)
        except FileNotFoundError:
            return {}

    # Salva o banco de dados
    def save_data(self, data):
        with open("database/levels.json", "w") as f:
            json.dump(data, f, indent=4)

    # XP automático por mensagem com bônus de cargo
    @commands.Cog.listener()
    async def on_message(self, message):
        if message.author.bot:
            return

        data = self.load_data()
        user = str(message.author.id)

        if user not in data:
            data[user] = {"xp": 0, "level": 1}

        # XP base
        xp_to_add = 30

        # Checa multiplicador por cargo
        multiplicador = 1
        for lvl, role_id in LEVEL_ROLES.items():
            role = message.guild.get_role(role_id)
            if role and role in message.author.roles:
                multiplicador = max(multiplicador, lvl // 5)  # 5=1x, 10=2x, 15=3x

        xp_to_add *= multiplicador
        data[user]["xp"] += xp_to_add

        # Reset automático se XP < 0
        if data[user]["xp"] < 0:
            data[user]["xp"] = 0
            data[user]["level"] = 1

        await self.check_level(message.author, message.channel, data)
        self.save_data(data)

    # Checa subida de nível e adiciona cargo
    async def check_level(self, member, channel, data):
        user = str(member.id)

        while True:
            level = data[user]["level"]
            xp_needed = level * 100

            if data[user]["xp"] >= xp_needed:
                data[user]["xp"] -= xp_needed
                data[user]["level"] += 1
                new_level = data[user]["level"]

                if new_level in LEVEL_ROLES:
                    role = member.guild.get_role(LEVEL_ROLES[new_level])
                    if role:
                        try:
                            await member.add_roles(role)
                        except discord.Forbidden:
                            print(f"Não foi possível atribuir o cargo {role.name} a {member}")

                        # Envia embed somente se recebeu cargo
                        embed = discord.Embed(
                            title="🚀 Novo nível alcançado!",
                            description=f"""
Usuário: {member.mention}

Nível adquirido: **{new_level}**

Cargo adquirido: **{role.name}**
""",
                            color=discord.Color.gold()
                        )
                        embed.set_thumbnail(url=member.display_avatar.url)
                        await channel.send(embed=embed)
            else:
                break

    # Comando para ver rank
    @commands.command()
    async def rank(self, ctx, membro: discord.Member = None):
        if membro is None:
            membro = ctx.author

        data = self.load_data()
        user = str(membro.id)

        if user not in data:
            await ctx.send("Este usuário ainda não possui nível.")
            return

        level = data[user]["level"]
        xp = data[user]["xp"]

        embed = discord.Embed(
            title="Perfil de Nível",
            color=discord.Color.blue()
        )
        embed.set_thumbnail(url=membro.display_avatar.url)
        embed.add_field(name="Usuário", value=membro.mention, inline=False)
        embed.add_field(name="Nível", value=level)
        embed.add_field(name="XP", value=xp)

        await ctx.send(embed=embed)

    # Comando para ver top 10
    @commands.command()
    async def top(self, ctx):
        data = self.load_data()
        ranking = sorted(
            data.items(),
            key=lambda x: (x[1]["level"], x[1]["xp"]),
            reverse=True
        )

        embed = discord.Embed(
            title="🏆 Ranking do Servidor",
            color=discord.Color.gold()
        )

        texto = ""
        pos = 1
        for user_id, info in ranking[:10]:
            membro = ctx.guild.get_member(int(user_id))
            if membro:
                texto += f"{pos}. {membro.mention} | Nível {info['level']}\n"
                pos += 1

        embed.description = texto
        await ctx.send(embed=embed)

    # Comando para adicionar XP manual
    @commands.command()
    @commands.has_permissions(administrator=True)
    async def addxp(self, ctx, membro: discord.Member, quantidade: int):
        data = self.load_data()
        user = str(membro.id)

        if user not in data:
            data[user] = {"xp": 0, "level": 1}

        # Aplica bônus de cargo também
        multiplicador = 1
        for lvl, role_id in LEVEL_ROLES.items():
            role = ctx.guild.get_role(role_id)
            if role and role in membro.roles:
                multiplicador = max(multiplicador, lvl // 5)
        quantidade *= multiplicador

        data[user]["xp"] += quantidade
        await self.check_level(membro, ctx.channel, data)
        self.save_data(data)
        await ctx.send(f"✅ {quantidade} XP adicionados a {membro.mention}.")

    # Comando para remover XP manual
    @commands.command()
    @commands.has_permissions(administrator=True)
    async def removexp(self, ctx, membro: discord.Member, quantidade: int):
        data = self.load_data()
        user = str(membro.id)

        if user not in data:
            data[user] = {"xp": 0, "level": 1}

        data[user]["xp"] -= quantidade
        if data[user]["xp"] < 0:
            data[user]["xp"] = 0
            data[user]["level"] = 1

        self.save_data(data)
        await ctx.send(f"✅ {quantidade} XP removidos de {membro.mention}.")

    # Comando para resetar XP e nível
    @commands.command()
    @commands.has_permissions(administrator=True)
    async def resetlevel(self, ctx, membro: discord.Member):
        data = self.load_data()
        user = str(membro.id)

        if user not in data:
            await ctx.send(f"{membro.mention} ainda não possui nível.")
            return

        data[user]["xp"] = 0
        data[user]["level"] = 1
        self.save_data(data)
        await ctx.send(f"✅ {membro.mention} teve o XP e nível resetados para 0 e 1.")


async def setup(bot):
    await bot.add_cog(Niveis(bot))