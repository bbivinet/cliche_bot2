import os
from threading import Thread
from flask import Flask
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
    bot.run_discord_bot()
