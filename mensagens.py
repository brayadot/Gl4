import discord
from discord.ext import commands, tasks
import random
from datetime import datetime
import config

class WelcomeMotivation(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.channel_id = 1482448946604277800  # ID do canal "geral"
        self.welcome_messages = [
            "Fala, {user}! Seja bem-vindo(a)! 🎉",
            "Eai, {user}, bem-vindo à Galactcos! 🚀"
        ]
        self.motivational_messages = [
            "Bom dia, pessoal! 🌞 Vamos animar o chat!",
            "Boa tarde! Não se esqueçam de interagir 😎",
            "Boa noite! Que todos tenham uma ótima conversa 🌙"
        ]
        self.send_motivation.start()  # inicia a task de mensagens automáticas

    # Mensagem de boas-vindas
    @commands.Cog.listener()
    async def on_member_join(self, member):
        canal = member.guild.get_channel(self.channel_id)
        if not canal:
            return
        msg = random.choice(self.welcome_messages).format(user=member.mention)
        await canal.send(msg)

    # Mensagens automáticas de motivação em horários específicos
    @tasks.loop(minutes=30)  # checa a cada 30 minutos
    async def send_motivation(self):
        now = datetime.now()
        hour = now.hour
        canal = self.bot.get_channel(self.channel_id)
        if not canal:
            return

        if 6 <= hour < 12:
            msg = "Bom dia, pessoal! 🌞 Vamos animar o chat!"
        elif 12 <= hour < 18:
            msg = "Boa tarde! Não se esqueçam de interagir 😎"
        elif 18 <= hour < 23:
            msg = "Boa noite! Que todos tenham uma ótima conversa 🌙"
        else:
            return  # evita enviar mensagens de madrugada

        await canal.send(msg)

    @send_motivation.before_loop
    async def before_send_motivation(self):
        await self.bot.wait_until_ready()  # espera o bot conectar

async def setup(bot):
    await bot.add_cog(WelcomeMotivation(bot))