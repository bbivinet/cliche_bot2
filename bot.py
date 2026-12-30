import asyncio
import os
import random
import discord
from responses import handle_response, get_all_script_lines, get_unique_script_line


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
            valid_inputs = {"1", "2", "heat champion 1", "heat champion 2"}

            def check(m):
                return (
                    m.author == message.author
                    and m.channel == message.channel
                    and m.content.lower().strip() in valid_inputs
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

                    if choice in ("heat champion 1", "heat champion 2"):
                        winner = line1 if choice.endswith("1") else line2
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
                        line2 = new_line
                    elif choice == "2":
                        line1 = new_line

                except asyncio.TimeoutError:
                    await message.channel.send("Unlimited Heat timed out.")
                    break

            return
                # --- GUESS THE SCRIPT COMMAND ---
        if user_message.lower() == "cliche guess":
            pick = get_unique_script_line()
            if not pick:
                await message.channel.send("No unique script lines found.")
                return

            target_line, answer_num = pick
            guesses_left = 3

            def guess_check(m):
                return (
                    m.author == message.author
                    and m.channel == message.channel
                    and m.content.strip().isdigit()
                )

            await message.channel.send(
                f"**Guess the Script (1–100)!** You have **3** guesses.\n\n> {target_line}"
            )

            while guesses_left > 0:
                try:
                    reply = await client.wait_for("message", check=guess_check, timeout=60.0)
                    guess = int(reply.content.strip())

                    if guess == answer_num:
                        await message.channel.send(f"**Correct!** You are truly the script writer of all time.")
                        break

                    guesses_left -= 1
                    if guesses_left > 0:
                        hint = "Higher" if guess < answer_num else "Lower"
                        await message.channel.send(
                            f"Nope! **{hint}** — **{guesses_left}** {'guess' if guesses_left == 1 else 'guesses'} left."
                        )
                    else:
                        await message.channel.send(
                            f"You lose. The answer was Script **{answer_num}**. You need to get back to script reading Sohail :("
                        )

                except asyncio.TimeoutError:
                    await message.channel.send(
                        f"Timed out."
                    )
                    break

            return

        # --- REGULAR COMMANDS (plot, cliche, mentality) ---
        await send_message(message, user_message)

    async def runner():
        async with client:
            await client.start(TOKEN)

    asyncio.run(runner())


if __name__ == "__main__":
    run_discord_bot()
