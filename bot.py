import os
import logging
import requests
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

# Logging setup
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

# Fetch Environment Variables
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
NEWS_API_KEY = os.getenv("NEWS_API_KEY")  # Free key from Finnhub.io or newsapi.org

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_name = update.effective_user.first_name
    welcome_text = (
        f"👋 *Welcome to ForexNewsBot, {user_name}!*\n\n"
        "Your automated assistant for real-time market news and economic updates.\n\n"
        "📌 *Available Commands:*\n"
        "• /news - Get the latest Forex headlines\n"
        "• /vip - Join our Exclusive VIP Signals Channel\n"
        "• /brokers - Recommended Forex Brokers\n"
    )
    
    # Optional affiliate action buttons
    keyboard = [
        [InlineKeyboardButton("📈 Open Trading Account", url="https://your-broker-affiliate-link.com")],
        [InlineKeyboardButton("👑 Join VIP Channel", url="https://t.me/your_vip_channel")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_markdown(welcome_text, reply_markup=reply_markup)

async def get_news(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("🔎 Fetching the latest Forex news...")
    
    # Endpoint using Finnhub Forex News API
    url = f"https://finnhub.io/api/v1/news?category=forex&token={NEWS_API_KEY}"
    
    try:
        response = requests.get(url, timeout=10).json()
        
        if response and isinstance(response, list):
            articles = response[:5]  # Retrieve top 5 news items
            msg = "📰 *Latest Forex Market News*\n\n"
            
            for item in articles:
                headline = item.get('headline', 'No Headline')
                link = item.get('url', '#')
                msg += f"• [{headline}]({link})\n\n"
            
            # Channel CTA footer
            msg += "--- \n💡 *Join our [VIP Signals Channel](https://t.me/your_vip_channel) for instant entry alerts!*"
            
            await update.message.reply_markdown(msg, disable_web_page_preview=True)
        else:
            await update.message.reply_text("No fresh news available right now. Please check back shortly.")
            
    except Exception as e:
        logging.error(f"Error fetching news: {e}")
        await update.message.reply_text("⚠️ Failed to retrieve news. Please try again later.")

async def vip(update: Update, context: ContextTypes.DEFAULT_TYPE):
    vip_text = (
        "👑 *ForexNewsBot VIP Membership*\n\n"
        "Get instant high-impact news alerts, CPI/FOMC breakdowns, and precision entry signals.\n\n"
        "👉 Contact @YourAdminHandle to get instant access."
    )
    await update.message.reply_markdown(vip_text)

def main():
    if not TELEGRAM_TOKEN:
        raise ValueError("TELEGRAM_TOKEN variable is missing.")

    # Initialize Bot Application
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()

    # Handlers
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("news", get_news))
    app.add_handler(CommandHandler("vip", vip))

    print("ForexNewsBot is live and listening...")
    app.run_polling()

if __name__ == "__main__":
    main()
