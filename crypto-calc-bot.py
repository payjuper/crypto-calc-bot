import logging
import os
from dotenv import load_dotenv
from telegram import (
    InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, Update
)
from telegram.ext import (
    ApplicationBuilder, CallbackQueryHandler, CommandHandler,
    MessageHandler, filters, ContextTypes
)

# Load environment variables
load_dotenv()
TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
USER_CHAT_ID = os.getenv("USER_CHAT_ID")

# Strategy TP/SL ratios (default values, can be overridden by user input)
STRATEGY_RISK = {
    "BTC/USDC Long": {"tp": 0.008, "sl": 0.003},
    "BTC/USDC Short": {"tp": 0.008, "sl": 0.003},
    "ETH/USDC Long": {"tp": 0.004, "sl": 0.002},
    "ETH/USDC Short": {"tp": 0.005, "sl": 0.002},
    "XRP/USDC Long": {"tp": 0.004, "sl": 0.0025},
    "XRP/USDC Short": {"tp": 0.004, "sl": 0.002},
    "BNB/USDC Long": {"tp": 0.004, "sl": 0.0035},
    "BNB/USDC Short": {"tp": 0.004, "sl": 0.0035}
}

# Example entry prices for each symbol
EXAMPLE_PRICE = {
    "BTC/USDC Long": 111932.43,
    "BTC/USDC Short": 111932.43,
    "ETH/USDC Long": 4100.39,
    "ETH/USDC Short": 4100.39,
    "XRP/USDC Long": 2.45,
    "XRP/USDC Short": 2.45,
    "BNB/USDC Long": 923.43,
    "BNB/USDC Short": 923.43
}

# Store user positions: {user_id: [ {symbol, entry, tp, sl, tp_percent, sl_percent}, ... ]}
user_positions = {}


# /start command: show inline strategy buttons + reply keyboard (shortcuts)
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    inline_keyboard = [
        [InlineKeyboardButton(symbol, callback_data=symbol)]
        for symbol in STRATEGY_RISK.keys()
    ]
    inline_markup = InlineKeyboardMarkup(inline_keyboard)

    reply_keyboard = [["Start", "Alert List", "Cancel All"]]
    reply_markup = ReplyKeyboardMarkup(reply_keyboard, resize_keyboard=True)

    await update.message.reply_text("Select a trading pair:", reply_markup=inline_markup)
    await update.message.reply_text("Shortcut menu:", reply_markup=reply_markup)


# Handle inline button click (select strategy)
async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    symbol = query.data
    context.user_data["selected_symbol"] = symbol
    context.user_data["step"] = "entry"

    example_price = EXAMPLE_PRICE.get(symbol, 1000)
    await query.edit_message_text(
        text=f"✅ [{symbol}] selected. Please enter the entry price (e.g., {example_price})"
    )


# Handle entry price and TP/SL input
async def handle_price(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id

    # Step 1: entry price
    if context.user_data.get("step") == "entry":
        try:
            entry = float(update.message.text)
            context.user_data["entry"] = entry
            context.user_data["step"] = "tp_sl"
            await update.message.reply_text(
                "Enter TP% and SL% (e.g., 10 -5 → TP +10%, SL -5%)"
            )
        except ValueError:
            await update.message.reply_text("❗ Invalid number format. Example: 2910.5")

    # Step 2: TP/SL percentages
    elif context.user_data.get("step") == "tp_sl":
        try:
            tp_percent, sl_percent = map(float, update.message.text.split())
            entry = context.user_data["entry"]
            symbol = context.user_data["selected_symbol"]

            tp_ratio = tp_percent / 100
            sl_ratio = abs(sl_percent) / 100

            if "Short" in symbol:
                tp_price = round(entry * (1 - tp_ratio), 4)
                sl_price = round(entry * (1 + sl_ratio), 4)
            else:
                tp_price = round(entry * (1 + tp_ratio), 4)
                sl_price = round(entry * (1 - sl_ratio), 4)

            if uid not in user_positions:
                user_positions[uid] = []
            position = {
                "symbol": symbol,
                "entry": entry,
                "tp": tp_price,
                "sl": sl_price,
                "tp_percent": tp_percent,
                "sl_percent": sl_percent
            }
            user_positions[uid].append(position)

            msg = (
                f"📈 {symbol}\n"
                f"Entry Price: {entry}\n"
                f"🎯 Take Profit: {tp_price} ({tp_percent}%)\n"
                f"❌ Stop Loss: {sl_price} ({sl_percent}%)"
            )
            await update.message.reply_text(msg)

            context.user_data["step"] = None

        except ValueError:
            await update.message.reply_text("❗ Format error. Example: 10 -5")


# Handle shortcuts: Alert List, Cancel All, Start
async def shortcut_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    uid = update.effective_user.id

    if text == "Alert List":
        if uid not in user_positions or not user_positions[uid]:
            await update.message.reply_text("No positions yet.")
            return

        for i, pos in enumerate(user_positions[uid]):
            msg = (
                f"📌 Position {i+1}\n"
                f"Symbol: {pos['symbol']}\n"
                f"Entry: {pos['entry']}\n"
                f"TP: {pos['tp']} ({pos['tp_percent']}%)\n"
                f"SL: {pos['sl']} ({pos['sl_percent']}%)"
            )
            keyboard = [[InlineKeyboardButton("❌ Cancel", callback_data=f"cancel_{i}")]]
            await update.message.reply_text(msg, reply_markup=InlineKeyboardMarkup(keyboard))

    elif text == "Cancel All":
        user_positions[uid] = []
        await update.message.reply_text("❌ All positions cleared.")

    elif text == "Start":
        await start(update, context)


# Handle cancel button for individual positions
async def cancel_position(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    uid = query.from_user.id
    pos_id = int(query.data.split("_")[1])

    if uid in user_positions and 0 <= pos_id < len(user_positions[uid]):
        removed = user_positions[uid].pop(pos_id)
        await query.edit_message_text(
            text=f"❌ Position removed: {removed['symbol']} (Entry {removed['entry']})"
        )
    else:
        await query.answer("Position not found.", show_alert=True)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button, pattern="^(?!cancel_)"))
    app.add_handler(CallbackQueryHandler(cancel_position, pattern="^cancel_"))

    app.add_handler(MessageHandler(filters.Regex("^(Start|Alert List|Cancel All)$"), shortcut_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_price))

    app.run_polling()
