#!/usr/bin/env python3

import requests
import time
import random

# ================= CONFIG =================
TELEGRAM_BOT_TOKEN = "7527768602:AAEcx-4NUnO5_K3UDQQNjSiyos8ss1VSgo4"
TELEGRAM_CHAT_ID = "-1002481129519"

API_URL = "https://draw.ar-lottery01.com/WinGo/WinGo_1M/GetHistoryIssuePage.json?ts={}"
POLL_INTERVAL = 6

# ================= STATE =================
history_data = []
last_period = None

level = 1
current_side = None
math_mode = False

# ================= HELPERS =================

def get_label(num):
    return "𝐁𝐈𝐆" if int(num) >= 5 else "SMAL"

def number_color(num):
    if num == 0:
        return "RED + VIOLET"
    if num == 5:
        return "GREEN + VIOLET"
    if num in [1,3,7,9]:
        return "GREEN"
    if num in [2,4,6,8]:
        return "RED"
    return "UNKNOWN"

def random_from_side(side):
    nums = [5,6,7,8,9] if side == "𝐁𝐈𝐆" else [0,1,2,3,4]
    return random.choice(nums)

def send_message(text):
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    params = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": text,
        "parse_mode": "HTML"
    }
    try:
        requests.get(url, params=params, timeout=10)
    except:
        pass

def send_sticker():
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendSticker"
    params = {
        "chat_id": TELEGRAM_CHAT_ID,
        "sticker": "CAACAgUAAxkBAAEBRstoJE-KPEBmXBMDlOHromM_Gh5mcQACKhIAAhAU2Vb9Zko7wAm7TzYE"
    }
    try:
        requests.get(url, params=params, timeout=10)
    except:
        pass

def math_formula():
    if len(history_data) < 10:
        return random.randint(0,9)

    current = history_data[-1]["actual"]
    second = history_data[-2]["actual"]
    tenth = history_data[-10]["actual"]

    diff = current - second
    if diff < 0:
        diff = int(str(diff)[1:])

    result = diff + tenth

    while result > 9:
        result = sum(int(d) for d in str(result))

    return result

def fetch():
    try:
        url = API_URL.format(int(time.time()*1000))
        r = requests.get(url, timeout=10)
        data = r.json()
        return data["data"]["list"]
    except:
        return []

# ================= MAIN LOOP =================

def main():
    global last_period, level, current_side, math_mode

    print("🔥 FINAL ENGINE BOT STARTED...")

    while True:
        issues = fetch()
        if not issues:
            time.sleep(POLL_INTERVAL)
            continue

        latest = issues[0]
        period = str(latest["issueNumber"])
        number = int(latest["number"])

        if period != last_period:

            actual_label = get_label(number)

            # -------- Resolve previous prediction --------
            if history_data:
                prev = history_data[-1]

                if prev["status"] == "Pending":
                    prev["actual"] = number   # ✅ FIXED (actual store)

                    if prev["prediction"] == actual_label:
                        prev["status"] = "WIN"
                        send_sticker()
                        level = 1
                        math_mode = False
                    else:
                        prev["status"] = "LOSS"
                        level += 1

            # -------- LEVEL SYSTEM --------
            if level == 1:
                current_side = actual_label

            elif level == 2:
                current_side = "SMAL" if current_side == "𝐁𝐈𝐆" else "𝐁𝐈𝐆"

            elif level == 3:
                pass

            elif level >= 4:
                math_mode = True

            # -------- Generate Prediction --------
            if math_mode:
                ai_number = math_formula()
                current_side = get_label(ai_number)
            else:
                ai_number = random_from_side(current_side)

            next_period = str(int(period) + 1)

            history_data.append({
                "period": next_period,
                "prediction": current_side,
                "status": "Pending",
                "actual": None
            })

            msg = (
                f"🎯 <b>Next Period:</b> {next_period}\n"
                f"📊 <b>Prediction:</b> {current_side}\n"
                f"🔢 <b>Number:</b> {ai_number}\n"
                f"🎨 <b>Color:</b> {number_color(ai_number)}\n"
                f"⚙ <b>Level:</b> {level}"
            )

            send_message(msg)
            last_period = period

        time.sleep(POLL_INTERVAL)

if __name__ == "__main__":
    main()
