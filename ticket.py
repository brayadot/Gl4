import discord
from discord.ext import commands
from discord.ui import Button, View, Select
import config
import os
import asyncio

contador_file = "ticket_counter.txt"


def pegar_numero_ticket():
    if not os.path.exists(contador_file):
        with open(contador_file, "w") as f:
            f.write("0")

    with open(contador_file, "r") as f:
        numero = int(f.read())

    numero += 1

    with open(contador_file, "w") as f:
        f.write(str(numero))

    return f"{numero:03}"


def usuario_tem_ticket(guild, user):
    for canal in guild.text_channels:
        if canal.name.startswith("ticket-"):
            for overwrite in canal.overwrites:
                if overwrite.id == user.id:
                    return True
    return False


class TicketView(View):

    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(TicketMotivoSelect())


class TicketMotivoSelect(Select):

    def __init__(self):

        options = [
            discord.SelectOption(label="Dúvida", description="Tirar alguma dúvida"),
            discord.SelectOption(label="Denúncia", description="Reportar algo"),
            discord.SelectOption(label="Suporte", description="Problema no servidor"),
            discord.SelectOption(label="Eventos", description="Participação em eventos"),
            discord.SelectOption(label="Times", description="Criar ou editar time"),
            discord.SelectOption(label="Formulários", description="Formulário staff"),
            discord.SelectOption(label="Outro", description="Outro assunto")
        ]

        super().__init__(
            placeholder="Selecione o motivo do ticket",
            min_values=1,
            max_values=1,
            options=options
        )

    async def callback(self, interaction: discord.Interaction):

        guild = interaction.guild
        membro = interaction.user
        motivo = self.values[0]

        if usuario_tem_ticket(guild, membro):
            await interaction.response.send_message(
                "❌ Você já possui um ticket aberto.",
                ephemeral=True
            )
            return

        numero = pegar_numero_ticket()

        categoria = guild.get_channel(config.CATEGORIA_TICKETS)

        overwrites = {
            guild.default_role: discord.PermissionOverwrite(view_channel=False),
            membro: discord.PermissionOverwrite(view_channel=True, send_messages=True)
        }

        for role_id in config.STAFF_ROLES:
            role = guild.get_role(role_id)
            overwrites[role] = discord.PermissionOverwrite(view_channel=True, send_messages=True)

        canal = await guild.create_text_channel(
            name=f"ticket-{numero}",
            category=categoria,
            overwrites=overwrites
        )

        embed = discord.Embed(
            title="🎫 Ticket aberto",
            description=f"{membro.mention} abriu um ticket\n\n**Motivo:** {motivo}",
            color=discord.Color.green()
        )

        view = TicketAtendimentoView(membro)

        await canal.send(
            content=" ".join([f"<@&{r}>" for r in config.STAFF_ROLES]),
            embed=embed,
            view=view
        )

        await interaction.response.send_message(
            f"✅ Ticket criado: {canal.mention}",
            ephemeral=True
        )


class TicketAtendimentoView(View):

    def __init__(self, autor):
        super().__init__(timeout=None)
        self.autor = autor
        self.reivindicado_por = None

    @discord.ui.button(label="Reivindicar", style=discord.ButtonStyle.primary)
    async def reivindicar(self, interaction: discord.Interaction, button: Button):

        if self.reivindicado_por is not None:
            await interaction.response.send_message(
                "❌ Este ticket já foi reivindicado.",
                ephemeral=True
            )
            return

        self.reivindicado_por = interaction.user

        button.label = f"Reivindicado por {interaction.user.name}"
        button.disabled = True

        await interaction.message.edit(view=self)

        await interaction.response.send_message(
            f"👮 {interaction.user.mention} assumiu este ticket."
        )

    @discord.ui.button(label="Fechar Ticket", style=discord.ButtonStyle.danger)
    async def fechar(self, interaction: discord.Interaction, button: Button):

        await interaction.response.send_message("🔒 Fechando ticket em 5 segundos...")

        mensagens = []

        async for msg in interaction.channel.history(limit=None, oldest_first=True):
            mensagens.append(f"{msg.author}: {msg.content}")

        with open("ticket_log.txt", "a", encoding="utf-8") as f:
            f.write("\n".join(mensagens))
            f.write("\n\n====== NOVO TICKET ======\n\n")

        await asyncio.sleep(5)

        await interaction.channel.delete()


class Tickets(commands.Cog):

    def __init__(self, bot):
        self.bot = bot

    @commands.command()
    @commands.has_permissions(administrator=True)
    async def painelticket(self, ctx):

        embed = discord.Embed(
            title="Painel de suporte - GL4 ⭐️",
            description="""
> Olá, seja muito bem-vindo ao painel de suporte dos GAL4CTCOS. Aqui você pode abrir um ticket e chamar a equipe de staffs do servidor para realizar seu atendimento.

➔ **Denúncias:** Denuncie um membro que quebrou alguma regra.
➔ **Dúvidas:** Caso tenha uma dúvida, a nossa equipe de staff vai lhe responder.
➔ **Formulário:** Preencha um formulário onde todas perguntas são obrigatórias.
➔ **Eventos:** Abra um ticket caso deseja participar de um evento ou resolver outro assunto relacionado a ele.
➔ **Times:** Caso queira criar um time, apaga-lo ou realizar alguma mudança nele, crie um ticket.
➔ **Seja apoiador:** Abra um ticket caso queira se tornar um apoiador e receber vantagens exclusivas. Dê uma olhada em https://discord.com/channels/1424369684622475393/1455208087689367766 para saber como se tornar um.
➔ **Bugs/erros:** Se perceber bugs ou erros no servidor, abra um ticket e direcione a informação a um staff.
""",
            color=discord.Color.blue()
        )

        await ctx.send(embed=embed, view=TicketView())


async def setup(bot):
    await bot.add_cog(Tickets(bot))