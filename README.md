# Crypto Calc Bot 📈🤖

A Telegram bot that helps traders quickly calculate **Take Profit (TP)** and **Stop Loss (SL)** levels based on entry price and user-defined percentage targets.  
Supports multiple positions, alert listing, and individual position cancellation.

---

## 🚀 Features
- Inline buttons for selecting trading pairs (BTC, ETH, XRP, BNB)
- Entry price input with realistic example values:
  - BTC → `111932.43`
  - ETH → `4100.39`
  - XRP → `2.45`
  - BNB → `923.43`
- TP/SL input in **percentages** (e.g., `10 -5` → TP **+10%**, SL **-5%**)
- Save multiple positions per user
- **Alert List** shows all active positions with **Cancel** buttons
- Cancel individual positions or all at once
- Secure configuration using `.env`

---

## 📸 Demo

Below are example screenshots of the bot in action:

![Bot Demo 1](botDemo1.jpg)  
![Bot Demo 2](botDemo2.jpg)

---

## 🛠️ Installation & Setup

Follow these steps to set up and run the bot locally.

### 1) Clone the repository
```bash
git clone https://github.com/your-username/crypto-calc-bot.git
cd crypto-calc-bot
```

### 2) Create a virtual environment (optional but recommended)
```bash
python -m venv venv
# Linux/Mac
source venv/bin/activate
# Windows
venv\Scripts\activate
```

### 3) Install dependencies
```bash
pip install -r requirements.txt
```

### 4) Create a `.env` file
> ⚠️ Do **NOT** commit this file to GitHub (already ignored via `.gitignore`).

Add the following to `.env`:
```env
TELEGRAM_BOT_TOKEN=your_real_token_here
USER_CHAT_ID=your_chat_id_here
```

---

## ▶️ Usage

Run the bot:
```bash
python crypto-calc-bot.py
```

On Telegram:
1. Start the bot with `/start`
2. Select a trading pair
3. Enter entry price (e.g., `111932.43` for BTC, `4100.39` for ETH, `2.45` for XRP, `923.43` for BNB)
4. Enter TP% and SL% (e.g., `10 -5` → TP **+10%**, SL **-5%**)
5. Use **Alert List** to view saved positions, or cancel them individually

---

## ⚠️ Security Notes
- **Never commit your real `.env` file.**
- If your token is exposed, revoke it immediately via [@BotFather](https://t.me/botfather).

---

## 📜 License
MIT License
