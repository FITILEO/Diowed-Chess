import time
import bot_profiles
from http.client import HTTPException

from public_app import APP_URL, menu_button
from config import load_token
from handlers import get_reply, HELP
from telegram_api import TelegramAPI


def respond(api, message, reply):
    chat = message["chat"]
    options = {"link_preview_options": {"is_disabled": True}}
    if chat["type"] == "private":
        if reply == HELP:
            button = {"text": "Написать разработчику", "url": "https://t.me/LADNO5163"}
        else:
            button = {"text": "Открыть Diowed Chess", "web_app": {"url": APP_URL}}
        options["reply_markup"] = {"inline_keyboard": [[button]]}
    api.call("sendMessage", chat_id=chat["id"], text=reply, **options)
    if chat["type"] == "private" and reply != HELP:
        try:
            api.call("setChatMenuButton", chat_id=chat["id"], menu_button=menu_button())
        except (OSError, HTTPException):
            print("Не удалось обновить меню чата. Приветствие отправлено.")


def main():
    api = TelegramAPI(load_token())
    bot_profiles.start()
    username = None
    offset = 0
    # Coalesce duplicate commands only from a backlog older than five minutes.
    cutoff = time.time() - 300
    old_replies = set()
    while True:
        try:
            if username is None:
                username = api.call("getMe")["username"]
                print(f"Бот @{username} запущен.")
            updates = api.call("getUpdates", offset=offset, timeout=30, allowed_updates=["message"])
            for update in updates:
                message = update.get("message", {})
                bot_profiles.remember(message)
                reply = get_reply(message.get("text", ""), username)
                if reply:
                    old = message.get("date", cutoff) < cutoff
                    key = (message["chat"]["id"], reply)
                    if not old or key not in old_replies:
                        try:
                            respond(api, message, reply)
                            print("Отправлен ответ на", "/help" if reply == HELP else "/start")
                            if old:
                                old_replies.add(key)
                        except ConnectionError as error:
                            if str(error) not in ("Ошибка Telegram HTTP 400", "Ошибка Telegram HTTP 403"):
                                raise
                            print("Telegram отклонил отправку сообщения.", error)
                offset = update["update_id"] + 1
        except (OSError, HTTPException) as error:
            print(f"Ошибка связи ({type(error).__name__}). Повтор через 5 секунд.")
            time.sleep(5)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("Бот остановлен.")
