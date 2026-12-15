from pathlib import Path
from urllib.request import urlopen
from config import load_token
from telegram_api import TelegramAPI

APP_URL = "https://diowed-chess.mobilearrow16.chatgpt.site/"


def menu_button():
    return {"type": "web_app", "text": "Шахматы", "web_app": {"url": APP_URL}}


def configure():
    # Hosting may append its own scripts immediately before the closing body tag.
    expected = Path(__file__).with_name("frontend").joinpath("index.html").read_bytes()
    with urlopen(APP_URL, timeout=20) as response:
        if response.geturl() != APP_URL or not response.read().startswith(expected.split(b"</body>")[0]):
            raise SystemExit("Проверьте опубликованную версию Diowed Chess")
    api = TelegramAPI(load_token())
    assert api.call("getMe")["username"].lower() == "diowedchessbot"
    button = menu_button()
    print("Menu accepted:", api.call("setChatMenuButton", menu_button=button))


if __name__ == "__main__":
    configure()


