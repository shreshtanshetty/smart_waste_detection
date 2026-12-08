import os
from datetime import datetime, timedelta, timezone

import requests
from flask import Flask, request

app = Flask(__name__)

# Set these in Render > Environment. Never type them in this file.
BOT_TOKEN = os.environ["BOT_TOKEN"]
CHAT_ID = os.environ["CHAT_ID"]
API_KEY = os.environ["API_KEY"]  # your own password for the server

IST = timezone(timedelta(hours=5, minutes=30))


@app.get("/")
def home():
    return "Server is running"


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/alert")
def alert():
    if request.headers.get("X-API-Key") != API_KEY:
        return {"error": "wrong key"}, 401

    photo = request.files.get("photo")
    if photo is None:
        return {"error": "no photo"}, 400

    time_now = datetime.now(IST).strftime("%d-%m-%Y %I:%M:%S %p")
    caption = f"Possible plastic throwing detected\nDate and time: {time_now}"

    try:
        reply = requests.post(
            f"https://api.telegram.org/bot{BOT_TOKEN}/sendPhoto",
            data={"chat_id": CHAT_ID, "caption": caption},
            files={"photo": (photo.filename or "alert.jpg", photo.stream)},
            timeout=30,
        )
    except requests.RequestException:
        return {"error": "could not reach Telegram"}, 502

    if not reply.ok:
        return {"error": reply.json().get("description", "Telegram error")}, 502

    return {"status": "sent"}
