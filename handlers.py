WELCOME = """♟ Привет! Я Илья, в шахматах меня знают как Diowed.

Я играю в шахматы больше 10 лет и работаю тренером. Мой рейтинг FIDE в рапиде — около 1600.

Хочешь позаниматься со мной?
🕐 Одно занятие длится 60 минут и стоит 500 ₽.

📣 Мой Telegram-канал — https://t.me/diowed_chess
♞ Мой профиль на Chess.com — https://www.chess.com/member/diowed_d
🏆 Мой профиль FIDE — https://ratings.fide.com/profile/34244697

А пока попробуй поставить мат в один ход. Нажми «Открыть Diowed Chess» и перейди во вкладку «Задачи»."""

HELP = "/start — приветствие\n/help — список команд"


def get_reply(text: str, username: str) -> str | None:
    parts = text.split()
    if not parts:
        return None
    command, _, target = parts[0].lower().partition("@")
    if target and target != username.lower():
        return None
    if command == "/start":
        return WELCOME
    if command == "/help":
        return HELP
    return None

