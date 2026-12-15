import time
from public_app import APP_URL, menu_button

from config import load_token
from handlers import get_reply
from telegram_api import TelegramAPI


def main():
    api = TelegramAPI(load_token())
    username = None
    offset = 0
    while True:
        try:
            if username is None:
                username = api.call("getMe")["username"]
                print(f"Бот @{username} запущен.")
            updates = api.call("getUpdates", offset=offset, timeout=30, allowed_updates=["message"])
            for update in updates:
                offset = update["update_id"] + 1
                message = update.get("message", {})
                reply = get_reply(message.get("text", ""), username)
                if reply:
                    options = {}
                    if message["chat"]["type"] == "private":
                        if message["text"].split()[0].split("@")[0].lower() == "/start":
                            try:
                                api.call("setChatMenuButton", chat_id=message["chat"]["id"], menu_button=menu_button())
                            except ConnectionError:
                                print("Не удалось обновить меню чата.")
                        button = {"text": "Открыть Diowed Chess", "web_app": {"url": APP_URL}}
                        options["reply_markup"] = {"inline_keyboard": [[button]]}
                    api.call("sendMessage", chat_id=message["chat"]["id"], text=reply, **options)
        except ConnectionError as error:
            print(f"{error} Продолжаю через 5 секунд.")
            time.sleep(5)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("Бот остановлен.")




