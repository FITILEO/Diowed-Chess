DESCRIPTION = """♟ Diowed Chess — шахматы с тренером Ильёй.

🧩 Решай задачи и изучай дебюты.
📅 Выбирай удобное время для занятия.

Нажми «Старт», чтобы познакомиться с Ильёй!"""

WELCOME = """♟ Привет! Я Илья, шахматный тренер. В сети меня знают как Diowed.

Играю в шахматы больше 10 лет. Мой рейтинг FIDE в рапиде — около 1600.

🧩 В Diowed Chess можно решать шахматные задачи.

📅 Хочешь заниматься со мной? Нажми «Записаться» на главной и выбери удобное время.
60 минут · 500 ₽

📣 Мой канал — https://t.me/diowed_chess
♞ Chess.com — https://www.chess.com/member/diowed_d
🏆 FIDE — https://ratings.fide.com/profile/34244697

/start — показать приветствие ещё раз
/help — связаться с поддержкой"""

HELP = """🛠 Возникла проблема с ботом или приложением?

Напиши разработчику в Telegram — @LADNO5163.
Коротко опиши, что произошло, и по возможности приложи скриншот без личных данных.

♟ По вопросам занятий пиши Илье — @diowed.

/start — вернуться к приветствию"""

COMMANDS = [
    {"command": "start", "description": "Приветствие и вход в Diowed Chess"},
    {"command": "help", "description": "Связаться с поддержкой"},
]


def get_reply(text: str, username: str) -> str | None:
    parts = text.split()
    if not parts:
        return None
    command, _, target = parts[0].lower().partition("@")
    if target and target != username.lower():
        return None
    return {"/start": WELCOME, "/help": HELP}.get(command)
