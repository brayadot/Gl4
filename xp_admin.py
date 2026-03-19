import discord
from discord.ext import commands
from discord.ui import View, Button, Modal, TextInput
import json

DATABASE = "database/levels.json"

def load_data():
    try:
        with open(DATABASE, "r") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}

def save_data(data):
    with open(DATABASE, "w") as f:
        json.dump(data, f, indent=4)

class XPAdmin(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="xppainel")
    @commands.has_permissions(administrator=True)
    async def xp_panel(self, ctx, membro: discord.Member):
        data = load_data()
        uid = str(membro.id)

        if uid not in data:
            data[uid] = {"xp":0,"level":1}
            save_data(data)

        view = View()

        btn_add = Button(label="Adicionar XP", style=discord.ButtonStyle.green)
        btn_remove = Button(label="Remover XP", style=discord.ButtonStyle.red)
        btn_reset = Button(label="Zerar XP/Nível", style=discord.ButtonStyle.blurple)

        async def add_callback(interaction):
            await self.open_xp_modal(membro, "add", interaction)

        async def remove_callback(interaction):
            await self.open_xp_modal(membro, "remove", interaction)

        async def reset_callback(interaction):
            data = load_data()
            data[uid]["xp"] = 0
            data[uid]["level"] = 1
            save_data(data)
            await interaction.response.send_message(f"✅ XP e nível de {membro.mention} zerados!", ephemeral=True)

        btn_add.callback = add_callback
        btn_remove.callback = remove_callback
        btn_reset.callback = reset_callback

        view.add_item(btn_add)
        view.add_item(btn_remove)
        view.add_item(btn_reset)

        embed = discord.Embed(
            title=f"Painel de XP - {membro.display_name}",
            description="Escolha uma ação!",
            color=discord.Color.blurple()
        )
        embed.add_field(name="XP atual", value=data[uid]["xp"])
        embed.add_field(name="Nível atual", value=data[uid]["level"])
        embed.set_thumbnail(url=membro.display_avatar.url)

        await ctx.send(embed=embed, view=view)

    async def open_xp_modal(self, membro, action, interaction):
        title = "Adicionar XP" if action=="add" else "Remover XP"
        modal = Modal(title=title)
        input_xp = TextInput(label="Quantidade de XP", placeholder="Digite um número...", required=True)
        modal.add_item(input_xp)

        async def on_submit(inter2):
            try:
                amount = int(input_xp.value)
            except:
                await inter2.response.send_message("Valor inválido!", ephemeral=True)
                return

            data = load_data()
            uid = str(membro.id)
            if uid not in data:
                data[uid] = {"xp":0,"level":1}

            if action=="add":
                data[uid]["xp"] += amount
                await inter2.response.send_message(f"✅ {amount} XP adicionados a {membro.mention}.", ephemeral=True)
            else:
                data[uid]["xp"] -= amount
                if data[uid]["xp"] < 0:
                    data[uid]["xp"] = 0
                    data[uid]["level"] = 1
                await inter2.response.send_message(f"✅ {amount} XP removidos de {membro.mention}.", ephemeral=True)

            save_data(data)

        modal.on_submit = on_submit
        await interaction.response.send_modal(modal)

async def setup(bot):
    await bot.add_cog(XPAdmin(bot))