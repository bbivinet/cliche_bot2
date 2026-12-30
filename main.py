import os
import time
from threading import Thread
from flask import Flask
import discord
import bot

app = Flask(__name__)

@app.route("/")
def health_check():
    return "Bot is awake!", 200

def run_bot_with_backoff():
    # Start with a 15-minute wait on failure so we never spam Discord's login endpoint
    backoff = 900  

    while True:
        try:
            bot.run_discord_bot()
            # If client.run() exits cleanly without error, wait 60s before reconnecting
            time.sleep(60)
        except discord.errors.HTTPException as e:
            if e.status == 429:
                print(f"Rate limited (429). Sleeping {backoff // 60} minutes before retry...")
            else:
                print(f"Discord HTTP error {e.status}. Sleeping {backoff // 60} minutes before retry...")
            time.sleep(backoff)
            backoff = min(backoff * 2, 3600)  # Cap wait at 60 minutes
        except Exception as e:
            print(f"Connection or gateway error ({type(e).__name__}: {e}). Sleeping {backoff // 60} minutes...")
            time.sleep(backoff)
            backoff = min(backoff * 2, 3600)

if __name__ == "__main__":
    # Run the Discord bot in a background daemon thread
    Thread(target=run_bot_with_backoff, daemon=True).start()

    # Keep Flask on the main thread so Render always sees an open port and never kills the container
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)
