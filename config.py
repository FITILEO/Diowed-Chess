from pathlib import Path


def load_token() -> str:
    path = Path(__file__).with_name("token.txt")
    if not path.is_file():
        raise SystemExit("Создайте token.txt рядом с main.py и вставьте токен от @BotFather.")
    token = path.read_text(encoding="utf-8-sig").strip()
    if not token:
        raise SystemExit("Вставьте токен от @BotFather в token.txt и запустите main.py снова.")
    return token
