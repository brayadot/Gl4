import discord
from discord.ext import commands
import config


class AvaliacaoModal(discord.ui.Modal):

    def __init__(self):
        super().__init__(title="Avaliação de Staff")

        self.staff = discord.ui.TextInput(
            label="Qual staff você quer avaliar?",
            placeholder="Digite o nome ou marque o staff",
            required=True
        )

        self.nota = discord.ui.TextInput(
            label="Nota (0 a 5)",
            placeholder="Ex: 3",
            required=True
        )

        self.comentario = discord.ui.TextInput(
            label="Comentário",
            style=discord.TextStyle.paragraph,
            placeholder="Conte como foi o atendimento",
            required=True,
            max_length=300
        )

        self.add_item(self.staff)
        self.add_item(self.nota)
        self.add_item(self.comentario)

    async def on_submit(self, interaction: discord.Interaction):

        canal = interaction.client.get_channel(config.CANAL_AVALIACAO)

        if canal is None:
            await interaction.response.send_message(
                "❌ Canal de avaliações não encontrado.",
                ephemeral=True
            )
            return

        # validação da nota
        try:
            nota = int(self.nota.value)
            if nota < 0 or nota > 5:
                raise ValueError
        except:
            await interaction.response.send_message(
                "❌ A nota deve ser um número de 0 a 5.",
                ephemeral=True
            )
            return

        embed = discord.Embed(
            title="📋 Nova Avaliação de Staff",
            color=discord.Color.blue()
        )

        embed.add_field(name="Usuário", value=interaction.user.mention, inline=False)
        embed.add_field(name="Staff Avaliado", value=self.staff.value, inline=False)
        embed.add_field(name="Nota", value=str(nota), inline=False)
        embed.add_field(name="Comentário", value=self.comentario.value, inline=False)

        embed.set_thumbnail(url=interaction.user.display_avatar.url)

        await canal.send(embed=embed)

        await interaction.response.send_message(
            "✅ Sua avaliação foi enviada com sucesso!",
            ephemeral=True
        )


class AvaliacaoView(discord.ui.View):

    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Avaliar Staff", style=discord.ButtonStyle.green, emoji="⭐")
    async def avaliar(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(AvaliacaoModal())


class Avaliacao(commands.Cog):

    def __init__(self, bot):
        self.bot = bot

    @commands.command()
    @commands.has_permissions(administrator=True)
    async def painelavaliacao(self, ctx):

        embed = discord.Embed(
            title="⭐ Avaliação da Staff",
            description="""Este espaço foi criado para que todos os membros possam avaliar o atendimento da nossa staff. A sua opinião é extremamente importante para que possamos melhorar cada vez mais o servidor e garantir que todos recebam um suporte justo, rápido e de qualidade.

Se algum membro da staff te ajudou em alguma situação, seja resolvendo um problema, respondendo uma dúvida ou auxiliando em alguma questão dentro do servidor, você pode registrar sua avaliação clicando no botão abaixo.

Ao abrir o formulário, você poderá informar qual membro da staff prestou o atendimento, dar uma nota de 0 a 5 e também escrever um comentário explicando como foi sua experiência. Seja sincero e respeitoso em sua avaliação, pois isso ajuda nossa equipe a reconhecer bons atendimentos e também a melhorar em pontos que ainda precisam de atenção.""",
            color=discord.Color.gold()
        )

        await ctx.send(embed=embed, view=AvaliacaoView())


async def setup(bot):
    await bot.add_cog(Avaliacao(bot))