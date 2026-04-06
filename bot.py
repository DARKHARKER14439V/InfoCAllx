#!/usr/bin/env python3
# 🔢 NUMBER INFO BOT - Enhanced Version

import requests
import os
import requests
import json
from datetime import datetime
from dotenv import load_dotenv
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, ContextTypes, filters, CallbackQueryHandler
from telegram.constants import ParseMode

# 🔐 Load environment variables
load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
API_KEY = os.getenv("API_KEY")
API_BASE = os.getenv("API_BASE")

# ❗ Safety check
if not BOT_TOKEN:
    raise ValueError("❌ BOT_TOKEN missing in .env")

if not API_KEY:
    raise ValueError("❌ API_KEY missing in .env")

if not API_BASE:
    raise ValueError("❌ API_BASE missing in .env")

# ----------------------------
# 🌟 Custom Styling Functions
# ----------------------------
def create_header(text):
    """Create beautiful header"""
    return f"✨ {'='*35}\n🔍 {text}\n✨ {'='*35}\n"

def format_info_card(data):
    """Format information in a beautiful card-like style"""
    card = "╔══════════════════════════════════╗\n"
    card += "║        📱 NUMBER PASSPORT        ║\n"
    card += "╠══════════════════════════════════╣\n"
    
    info_lines = [
        f"║ 👤 • Name: {data.get('name', 'N/A'):<20} ║",
        f"║ 👨‍👦 • Father: {data.get('father_name', 'N/A'):<18} ║",
        f"║ 🏠 • Address: {data.get('address', 'N/A'):<17} ║",
        f"║ 🌍 • Circle: {data.get('circle', 'N/A'):<18} ║",
        f"║ 🆔 • ID: {data.get('id_number', 'N/A'):<21} ║",
    ]
    
    for line in info_lines:
        card += line + "\n"
    
    card += "╚══════════════════════════════════╝"
    return card

def generate_progress_bar(percentage=100):
    """Generate ASCII progress bar"""
    bars = "█" * int(percentage/10)
    spaces = "░" * (10 - len(bars))
    return f"[{bars}{spaces}] {percentage}%"

# ----------------------------
# 📱 Emoji Dictionary for States
# ----------------------------
STATE_EMOJIS = {
    "delhi": "🏛️",
    "mumbai": "🌉",
    "kolkata": "🎭",
    "chennai": "🏖️",
    "banglore": "💻",
    "hyderabad": "💎",
    "punjab": "🌾",
    "rajasthan": "🏜️",
    "gujarat": "🪔",
    "default": "📍"
}

def get_state_emoji(circle):
    """Get appropriate emoji for circle/state"""
    circle_lower = str(circle).lower()
    for state, emoji in STATE_EMOJIS.items():
        if state in circle_lower:
            return emoji
    return STATE_EMOJIS["default"]

# ----------------------------
# 🎯 /start Command
# ----------------------------
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("🔍 Search Number", callback_data='search_help')],
        [InlineKeyboardButton("📱 Format Example", callback_data='example')],
        [InlineKeyboardButton("ℹ️ About", callback_data='about')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    welcome_message = """
🎉 *WELCOME TO NUMBER INFO BOT* 🎉

╭━━━━━━━━━━━━━━━━━━━━━━━━━━━╮
│       🔢 *BOT FEATURES*      │
├───────────────────────────┤
│ ✅ *Indian Number Lookup*   │
│ ✅ *Multi-Record Support*   │
│ ✅ *Fast & Accurate*        │
│ ✅ *Secure & Private*       │
╰━━━━━━━━━━━━━━━━━━━━━━━━━━━╯

📌 *How to use:*
Simply send me a 10-digit Indian mobile number!

*Example:* 9876543210
"""
    await update.message.reply_text(
        welcome_message,
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=reply_markup
    )

# ----------------------------
# ❓ Help Command
# ----------------------------
async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    help_text = """
📖 *HOW TO USE THIS BOT*

┌──────────────────────────┐
│    🔢 *NUMBER FORMAT*    │
├──────────────────────────┤
│   • Must be 10 digits    │
│   • Indian numbers only  │
│   • No +91 or 0 needed   │
└──────────────────────────┘

*Example Valid Numbers:*
• 9876543210
• 9998887776
• 8881234567

*Commands Available:*
/start - Start the bot
/help - Show this help
/about - About this bot
/stats - Bot statistics
"""
    await update.message.reply_text(help_text, parse_mode=ParseMode.MARKDOWN)

# ----------------------------
# ℹ️ About Command
# ----------------------------
async def about_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    about_text = """
🤖 *ABOUT NUMBER INFO BOT*
╔══════════════════════════╗
║      BOT INFORMATION     ║
╠══════════════════════════╣
║ • Version: 2.0 Premium   ║
║ • Developer: GOKU      ║
║ • API: Goku API         ║
║ • Status: Active ✅      ║
╚══════════════════════════╝

*Features:*
🔹 Fast number lookup
🔹 Multiple record support
🔹 Beautiful formatting
🔹 Secure and reliable

📡 *Powered by:* GOKU API
"""
    await update.message.reply_text(about_text, parse_mode=ParseMode.MARKDOWN)

# ----------------------------
# 📊 Stats Command
# ----------------------------
async def stats_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    stats_text = f"""
📈 *BOT STATISTICS*

┌─────────────────────────┐
│     📅 CURRENT STATUS   │
├─────────────────────────┤
│ • Server: Online ✅     │
│ • API: Working ✅       │
│ • Version: 2.0          │
│ • Uptime: 100%          │
└─────────────────────────┘

{generate_progress_bar(100)}

*Last Updated:* {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""
    await update.message.reply_text(stats_text, parse_mode=ParseMode.MARKDOWN)

# ----------------------------
# 🔢 Number Lookup Handler
# ----------------------------
async def number_lookup(update: Update, context: ContextTypes.DEFAULT_TYPE):
    mobile = update.message.text.strip()
    
    # Send typing action
    await context.bot.send_chat_action(
        chat_id=update.effective_chat.id, 
        action="typing"
    )
    
    # Validation
    if not mobile.isdigit():
        await update.message.reply_text("❌ *Invalid Format!*\nPlease send only numbers.", parse_mode=ParseMode.MARKDOWN)
        return
    
    if len(mobile) != 10:
        await update.message.reply_text(
            f"📏 *Length Error!*\nYou sent {len(mobile)} digits.\nNeed exactly 10 digits.",
            parse_mode=ParseMode.MARKDOWN
        )
        return
    
    # Show searching animation
    searching_msg = await update.message.reply_text(
        "🔍 *Searching Database...*\n" + generate_progress_bar(30),
        parse_mode=ParseMode.MARKDOWN
    )
    
    url = f"{API_BASE}?key={API_KEY}&mobile={mobile}"
    
    try:
        # Update progress
        await searching_msg.edit_text(
            "📡 *Connecting to API...*\n" + generate_progress_bar(60),
            parse_mode=ParseMode.MARKDOWN
        )
        
        response = requests.get(url, timeout=10)
        data = response.json()
        
        await searching_msg.edit_text(
            "📊 *Processing Data...*\n" + generate_progress_bar(90),
            parse_mode=ParseMode.MARKDOWN
        )
        
        if not data.get("success"):
            await searching_msg.edit_text(
                "❌ *No Data Found!*\nThis number is not in our database.",
                parse_mode=ParseMode.MARKDOWN
            )
            return
        
        data_list = data.get("data", [])
        
        if not data_list:
            await searching_msg.edit_text(
                "📭 *Empty Response!*\nNo information available for this number.",
                parse_mode=ParseMode.MARKDOWN
            )
            return
        
        # Delete searching message
        await searching_msg.delete()
        
        # Send found message
        found_msg = f"""
✅ *INFORMATION FOUND!*

*Number:* {mobile}
*Records Found:* {len(data_list)}
*Search Time:* {datetime.now().strftime('%H:%M:%S')}
"""
        await update.message.reply_text(found_msg, parse_mode=ParseMode.MARKDOWN)
        
        # Send each record
        for idx, item in enumerate(data_list, 1):
            state_emoji = get_state_emoji(item.get('circle', ''))
            
            info_message = f"""
📑 *RECORD #{idx}*

{format_info_card(item)}

{state_emoji} *Location:* {item.get('circle', 'N/A')}
📅 *Retrieved:* {datetime.now().strftime('%Y-%m-%d')}
━━━━━━━━━━━━━━━━━━━━━━━━━
"""
            await update.message.reply_text(info_message, parse_mode=ParseMode.MARKDOWN)
        
        # Send completion message
        completion_msg = f"""
🎯 *SEARCH COMPLETE!*
✅ Successfully retrieved {len(data_list)} record(s)
🔍 Number: {mobile}
⏰ Time: {datetime.now().strftime('%H:%M:%S')}

*Need another search?*
Just send another 10-digit number!
"""
        await update.message.reply_text(completion_msg, parse_mode=ParseMode.MARKDOWN)
        
    except requests.exceptions.Timeout:
        await update.message.reply_text(
            "⏰ *Request Timeout!*\nAPI server is taking too long to respond.",
            parse_mode=ParseMode.MARKDOWN
        )
    except requests.exceptions.ConnectionError:
        await update.message.reply_text(
            "🌐 *Connection Error!*\nCannot connect to the API server.",
            parse_mode=ParseMode.MARKDOWN
        )
    except Exception as e:
        error_msg = f"""
⚠️ *ERROR OCCURRED!*

*Details:* {str(e)}
*Time:* {datetime.now().strftime('%H:%M:%S')}

Please try again later or contact support.
"""
        await update.message.reply_text(error_msg, parse_mode=ParseMode.MARKDOWN)

# ----------------------------
# 🔘 Button Callback Handler
# ----------------------------
async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    if query.data == 'search_help':
        await query.edit_message_text(
            "🔍 *HOW TO SEARCH*\n\n"
            "Simply send a 10-digit Indian mobile number.\n\n"
            "*Format:* 9876543210\n"
            "*No need for:* +91 or 0 prefix\n\n"
            "Try it now! Send me a number. 👇",
            parse_mode=ParseMode.MARKDOWN
        )
    elif query.data == 'example':
        await query.edit_message_text(
            "📱 *EXAMPLE NUMBERS*\n\n"
            "9876543210\n"
            "9998887776\n"
            "8881234567\n"
            "7776665554\n"
            "Copy any of these and send to test the bot!",
            parse_mode=ParseMode.MARKDOWN
        )
    elif query.data == 'about':
        await about_command(update, context)

# ----------------------------
# 🚀 Main Function
# ---------------------------
def main():  
    
   # 🔐 BOT TOKEN (.env se aayega)
    app = Application.builder().token(BOT_TOKEN).build()
    
    # Add handlers
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("about", about_command))
    app.add_handler(CommandHandler("stats", stats_command))
    app.add_handler(CallbackQueryHandler(button_callback))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, number_lookup))
    
    # Bot startup message
    print("""
╔══════════════════════════════════════╗
║      NUMBER INFO BOT v2.0           ║
║      🚀 Starting...                 ║
║      📱 Ready for queries!          ║
╚══════════════════════════════════════╝
    """)
    
    # Start polling
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()