"""Only register private correspondents. Never send text, chat history or the bot token."""
import json
import sqlite3
import threading
from contextlib import closing
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).parent
URL = "https://fvwrrzhdzvxwgtsurssy.supabase.co/functions/v1/telegram-profile"
wake = threading.Event()


def database():
    db = sqlite3.connect(ROOT / "profiles.sqlite3", timeout=2, isolation_level=None)
    db.execute("create table if not exists queue (uid integer primary key, payload text)")
    return db


def remember(message):
    user = message.get("from", {})
    if message.get("chat", {}).get("type") != "private" or user.get("is_bot") or not user.get("id"):
        return
    row = {key: user.get(key) for key in ("id", "username", "first_name")}
    try:
        with closing(database()) as db:
            db.execute("insert or replace into queue values (?,?)", (row["id"], json.dumps(row)))
        wake.set()
    except sqlite3.Error:
        print("Не удалось поставить регистрацию в очередь.")


def deliver(payload):
    key = (ROOT / "diowed-registration.key").read_text(encoding="ascii").strip()
    request = Request(URL, data=payload.encode(), headers={
        "Content-Type": "application/json", "X-Diowed-Registration": key
    })
    with urlopen(request, timeout=8) as response:
        return json.load(response).get("ok") is True


def worker():
    while True:
        wake.clear()
        try:
            with closing(database()) as db:
                rows = db.execute("select uid,payload from queue limit 100").fetchall()
                for uid, payload in rows:
                    if deliver(payload):
                        db.execute("delete from queue where uid=? and payload=?", (uid, payload))
                if len(rows) == 100:
                    wake.set()
        except (OSError, sqlite3.Error, ValueError):
            print("Регистрация отложена до следующей попытки.")
        wake.wait(60)


def start():
    threading.Thread(target=worker, daemon=True, name="profile-registration").start()
