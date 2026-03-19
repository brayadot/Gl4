import discord
from discord.ext import commands

class ConfirmarEnvio(discord.ui.View):

    def __init__(self, embed, canal):
        super().__init__(timeout=60)
        self.embed = embed
        self.canal = canal

    @discord.ui.button(label="Enviar Embed", style=discord.ButtonStyle.green, emoji="✅")
    async def enviar(self, interaction: discord.Interaction, button: discord.ui.Button):

        await self.canal.send(embed=self.embed)

        await interaction.response.edit_message(
            content="Embed enviada com sucesso.",
            embed=None,
            view=None
        )

    @discord.ui.button(label="Cancelar", style=discord.ButtonStyle.red, emoji="❌")
    async def cancelar(self, interaction: discord.Interaction, button: discord.ui.Button):

        await interaction.response.edit_message(
            content="Envio cancelado.",
            embed=None,
            view=None
        )


class EmbedModal(discord.ui.Modal, title="Criar Embed"):

    titulo = discord.ui.TextInput(
        label="Título",
        max_length=256
    )

    descricao = discord.ui.TextInput(
        label="Descrição",
        style=discord.TextStyle.paragraph
    )

    autor = discord.ui.TextInput(
        label="Autor da embed (opcional)",
        required=False
    )

    imagem = discord.ui.TextInput(
        label="URL da imagem (opcional)",
        required=False
    )

    canal_id = discord.ui.TextInput(
        label="ID do canal para envio"
    )

    async def on_submit(self, interaction: discord.Interaction):

        try:
            canal = interaction.guild.get_channel(int(self.canal_id.value))
        except:
            await interaction.response.send_message(
                "Canal inválido.",
                ephemeral=True
            )
            return

        embed = discord.Embed(
            title=self.titulo.value,
            description=self.descricao.value,
            color=discord.Color.blurple()
        )

        if self.autor.value:
            embed.set_author(name=self.autor.value)

        if self.imagem.value:
            embed.set_image(url=self.imagem.value)

        embed.set_thumbnail(url=interaction.user.display_avatar.url)

        view = ConfirmarEnvio(embed, canal)

        await interaction.response.send_message(
            "Preview da embed:",
            embed=embed,
            view=view,
            ephemeral=True
        )


class EmbedPanel(discord.ui.View):

    @discord.ui.button(label="Criar Embed", style=discord.ButtonStyle.blurple, emoji="📝")
    async def criar(self, interaction: discord.Interaction, button: discord.ui.Button):

        await interaction.response.send_modal(EmbedModal())


class EmbedSystem(commands.Cog):

    def __init__(self, bot):
        self.bot = bot

    @commands.command()
    @commands.has_permissions(manage_messages=True)
    async def embedpainel(self, ctx):

        embed = discord.Embed(
            title="Painel de Embeds",
            description="Clique no botão para criar uma embed.",
            color=discord.Color.blue()
        )

        await ctx.send(embed=embed, view=EmbedPanel())


async def setup(bot):
    await bot.add_cog(EmbedSystem(bot))