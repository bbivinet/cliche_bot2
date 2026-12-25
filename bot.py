import asyncio
import os
import random
import discord
from responses import handle_response, get_all_script_lines

async def send_message(message, user_message):
    try:
        response = handle_response(user_message)
        if response:
            await message.channel.send(response)
    except Exception as e:
        print(f"Error sending message: {e}")

def run_discord_bot():
    TOKEN = os.getenv("DISCORD_TOKEN")

    intents = discord.Intents.default()
    intents.message_content = True
    client = discord.Client(intents=intents)

    @client.event
    async def on_ready():
        print(f"{client.user} is now running!")

    @client.event
    async def on_message(message):
        # Ignore messages sent by the bot itself
        if message.author == client.user:
            return

        user_message = message.content.strip()
        if not user_message:
            return

        # --- UNLIMITED HEAT COMMAND ---
        if user_message.lower() == "unlimited heat":
            line_pool = get_all_script_lines()

            if len(line_pool) < 2:
                await message.channel.send("Not enough lines found to start Unlimited Heat.")
                return

            line1, line2 = random.sample(line_pool, 2)
            seen_lines = {line1, line2}
            current_champ = None

            def check(m):
                return (
                    m.author == message.author
                    and m.channel == message.channel
                    and m.content.lower().strip() in ["1", "2", "heat champion"]
                )

            while True:
                prompt = (
                    f"**1.** {line1}\n"
                    f"**VS**\n"
                    f"**2.** {line2}"
                )
                await message.channel.send(prompt)

                try:
                    reply = await client.wait_for("message", check=check, timeout=60.0)
                    choice = reply.content.lower().strip()

                    if choice == "heat champion":
                        winner = current_champ if current_champ else line1
                        await message.channel.send(f"👑 **HEAT CHAMPION:**\n{winner}")
                        break

                    available = [l for l in line_pool if l not in seen_lines]
                    if not available:
                        winner = line1 if choice == "1" else line2
                        await message.channel.send(f"👑 **HEAT CHAMPION (No lines left):**\n{winner}")
                        break

                    new_line = random.choice(available)
                    seen_lines.add(new_line)

                    if choice == "1":
                        current_champ = line1
                        line2 = new_line
                    elif choice == "2":
                        current_champ = line2
                        line1 = new_line

                except asyncio.TimeoutError:
                    await message.channel.send("Unlimited Heat timed out.")
                    break

            return  # Stops here so it doesn't also trigger send_message()

        # --- REGULAR COMMANDS (plot, cliche, mentality) ---
        await send_message(message, user_message)

    client.run(TOKEN)

if __name__ == "__main__":
    run_discord_bot()
