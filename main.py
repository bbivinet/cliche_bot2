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

def run_web():
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)

if __name__ == '__main__':
    Thread(target=run_web, daemon=True).start()
    
    while True:
        try:
            bot.run_discord_bot()
        except discord.errors.HTTPException as e:
            if e.status == 429:
                print("Rate limited by Discord. Sleeping 15 minutes before retry...")
                time.sleep(900)
            else:
                raise
