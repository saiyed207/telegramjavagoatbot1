import os
import threading
import telebot
from flask import Flask
from openai import OpenAI

# ==========================================
# 1. LOAD ENVIRONMENT VARIABLES
# ==========================================
BOT_TOKEN = os.environ.get("BOT_TOKEN")
HF_TOKEN = os.environ.get("HF_TOKEN")

if not BOT_TOKEN or not HF_TOKEN:
    raise ValueError("Missing environment variables! Please set BOT_TOKEN and HF_TOKEN in Render.")

# ==========================================
# 2. INITIALIZE SERVICES
# ==========================================
# Initialize Telegram Bot
bot = telebot.TeleBot(BOT_TOKEN)

# Initialize Flask App (Required for Render Health Checks)
app = Flask(__name__)

# Initialize OpenAI Client (Pointed to Hugging Face)
client = OpenAI(
    base_url="https://router.huggingface.co/v1",
    api_key=HF_TOKEN,
)

# ==========================================
# 3. TELEGRAM BOT LOGIC
# ==========================================
@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    bot.reply_to(message, "Hello! I am a DeepSeek AI bot. Send me a message and I'll reply!")

@bot.message_handler(func=lambda message: True)
def handle_chat(message):
    try:
        # Show 'typing...' status in Telegram
        bot.send_chat_action(message.chat.id, 'typing')

        # Call Hugging Face via OpenAI library
        chat_completion = client.chat.completions.create(
            model="deepseek-ai/DeepSeek-R1:novita",
            messages=[
                {
                    "role": "user",
                    "content": message.text,
                },
            ],
        )
        
        # Extract response text and send it back to the user
        bot_reply = chat_completion.choices[0].message.content
        bot.reply_to(message, bot_reply)

    except Exception as e:
        print(f"API Error: {e}")
        bot.reply_to(message, "Sorry, I encountered an error while thinking. Please try again later.")

# ==========================================
# 4. FLASK SERVER & THREADING SETUP
# ==========================================
@app.route('/')
def home():
    return "Bot is running perfectly!"

def run_bot():
    """Runs the Telegram bot polling in a continuous loop"""
    print("Starting Telegram bot...")
    bot.infinity_polling()

if __name__ == '__main__':
    # Start the Telegram bot in a background thread so it doesn't block Flask
    bot_thread = threading.Thread(target=run_bot)
    bot_thread.start()

    # Start the Flask web server (Render requires an app to bind to a port)
    # Render assigns a port via the PORT environment variable
    port = int(os.environ.get("PORT", 10000))
    print(f"Starting Flask server on port {port}...")
    app.run(host='0.0.0.0', port=port)
