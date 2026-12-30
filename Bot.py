import imaplib
import email
import time
import os
import threading
import ccxt
import requests
from flask import Flask

# --- ඔබේ විස්තර මෙතනට දමන්න ---
GMAIL_USER = "chathuranuwan123@gmail.com"
GMAIL_PASS = "fdayquqwyeistlto"
BINANCE_KEY = "T542yJ0YgZNkrRvRXMOWRk5KXpeC8aaKJRZOqSCPcCkR953vCUKhK3yPq9fncvxi"
BINANCE_SECRET = "6GXLm0J16RPTCg479wecJr9zjsR4iDUqOVtY0i0wGxGspmvUwbwaeElnDPM4R6ZB"
TG_TOKEN = "9128896911:AAEdpsb4EzPqMyFnk0AxnxW85o_y4LvTW-A"
TG_CHAT_ID = "5519749203"

SYMBOL = "BTC/USDT"      # Trade කරන Coin එක
AMOUNT = 0.001           # මිලදී ගන්නා ප්‍රමාණය
MARKET_TYPE = "future"   # Futures නම් "future", Spot නම් "spot"
# ---------------------------------

app = Flask(__name__)

@app.route('/')
def home():
    return "Bot is Running!"

exchange = ccxt.binance({
    'apiKey': BINANCE_KEY,
    'secret': BINANCE_SECRET,
    'options': {'defaultType': MARKET_TYPE}
})

def send_tg(msg):
    api_host = "api.telegram" + ".org"
    url = f"https://{api_host}/bot{TG_TOKEN}/sendMessage"
    requests.post(url, data={"chat_id": TG_CHAT_ID, "text": msg})

def run_bot():
    send_tg("🤖 Cloud Auto-Bot සාර්ථකව ආරම්භ විය!")
    while True:
        try:
            mail_host = "imap.gmail" + ".com"
            mail = imaplib.IMAP4_SSL(mail_host)
            mail.login(GMAIL_USER, GMAIL_PASS)
            mail.select("inbox")
            _, msgs = mail.search(None, '(UNSEEN FROM "noreply@tradingview.com")')
            for num in msgs[0].split():
                _, data = mail.fetch(num, "(RFC822)")
                msg = email.message_from_bytes(data[0][1])
                subject = msg["subject"] or ""
                body = ""
                if msg.is_multipart():
                    for part in msg.walk():
                        if part.get_content_type() == "text/plain":
                            body = part.get_payload(decode=True).decode()
                else:
                    body = msg.get_payload(decode=True).decode()

                full_text = subject + " " + body

                if "BUY_SIGNAL" in full_text:
                    exchange.create_market_order(SYMBOL, "buy", AMOUNT)
                    send_tg(f"🟢 BUY Order වැටුණා: {SYMBOL} ({AMOUNT})")
                elif "SELL_SIGNAL" in full_text:
                    exchange.create_market_order(SYMBOL, "sell", AMOUNT)
                    send_tg(f"🔴 SELL Order වැටුණා: {SYMBOL} ({AMOUNT})")
            mail.logout()
        except Exception as e:
            print("Error:", e)
        time.sleep(5)

threading.Thread(target=run_bot, daemon=True).start()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
