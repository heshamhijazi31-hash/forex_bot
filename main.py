import requests
import numpy as np
import time
import os

# =========================
# 🔐 Telegram
# =========================

BOT_TOKEN = os.getenv("BOT_TOKEN")
CHAT_ID = os.getenv("CHAT_ID")

def send(msg):
    try:
        url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
        requests.post(url, data={"chat_id": CHAT_ID, "text": msg})
    except:
        print("Telegram error")

# =========================
# 📊 أسعار
# =========================
def get_price(symbol):
    try:
        base, quote = symbol.split("/")

        url = f"https://api.exchangerate.host/latest?base={base}&symbols={quote}"
        data = requests.get(url, timeout=10).json()

        if "rates" not in data:
            return None

        return data["rates"].get(quote)

    except:
        return None

# =========================
# 📈 RSI
# =========================
def rsi(prices, period=14):
    if len(prices) < period + 1:
        return 50

    delta = np.diff(prices)
    gain = np.where(delta > 0, delta, 0)
    loss = np.where(delta < 0, -delta, 0)

    avg_gain = np.mean(gain[-period:])
    avg_loss = np.mean(loss[-period:])

    if avg_loss == 0:
        return 100

    rs = avg_gain / avg_loss
    return 100 - (100 / (1 + rs))

# =========================
# 🧠 تحليل
# =========================
def analyze(prices):
    price = prices[-1]
    r = rsi(prices)

    score = 0
    action = "NO TRADE"

    if r < 30:
        score += 2
    elif r > 70:
        score -= 2

    if prices[-1] > np.mean(prices):
        score += 1
    else:
        score -= 1

    if score >= 3:
        action = "BUY"
    elif score <= -3:
        action = "SELL"

    sl = price * (0.998 if action == "BUY" else 1.002)
    tp = price * (1.004 if action == "BUY" else 0.996)

    confidence = min(abs(score) * 25, 100)

    return action, price, sl, tp, r, confidence

# =========================
# 📊 الأزواج
# =========================
pairs = [
    "EUR/USD",
    "GBP/USD",
    "USD/JPY",
    "USD/CHF",
    "AUD/USD"
]

history = {p: [] for p in pairs}

# =========================
# 🔁 التشغيل
# =========================
while True:
    try:
        best_msg = ""
        best_score = 0

        for p in pairs:
            price = get_price(p)

            if price is None:
                continue

            history[p].append(price)

            if len(history[p]) > 30:
                history[p].pop(0)

            if len(history[p]) > 15:
                action, price, sl, tp, r, conf = analyze(history[p])

                if action != "NO TRADE" and conf > best_score:
                    best_score = conf

                    best_msg = f"""
📊 {p}

Signal: {action}
Price: {price:.5f}
RSI: {r:.2f}
Confidence: {conf:.0f}%

🎯 Entry: {price:.5f}
🛑 SL: {sl:.5f}
💰 TP: {tp:.5f}
"""

        if best_msg:
            print(best_msg)
            send(best_msg)

        time.sleep(300)

    except Exception as e:
        print("Error:", e)
        time.sleep(60)
