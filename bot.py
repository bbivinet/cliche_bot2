import responses
import os
import discord

TOKEN = os.environ.get("DISCORD_TOKEN")

async def send_message(message, user_message):
    try:
        response = responses.handle_response(user_message)
        await message.channel.send(response)
    except Exception as e:
        print(e)

def run_discord_bot():
    #token not provided
    intent = discord.Intents.default()
    intent.message_content = True
    client = discord.Client(intents=intent)

    @client.event
    async def on_ready():
        print("cliche")

    @client.event
    async def on_message(message):
        if message.author == client.user:
            return
        user_message = str(message.content)
        args = user_message.split()
        if len(args) == 0:
            return

        first = args[0].lower()
        last = args[-1].lower()

        is_cliche_or_plot = first in ("cliche", "plot") and len(args) <= 2
        is_mentality = last == "mentality" and len(args) >= 2

        if not (is_cliche_or_plot or is_mentality):
            return

        await send_message(message, user_message)



    

    client.run(TOKEN)
