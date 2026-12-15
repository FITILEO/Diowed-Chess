import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class TelegramAPI:
    def __init__(self, token: str):
        self._url = f"https://api.telegram.org/bot{token}/"

    def call(self, method: str, **params):
        request = Request(
            self._url + method,
            data=json.dumps(params).encode(),
            headers={"Content-Type": "application/json"},
        )
        try:
            with urlopen(request, timeout=45) as response:
                return json.load(response)["result"]
        except HTTPError as error:
            if error.code in (401, 404):
                raise SystemExit("Telegram отклонил токен. Проверьте token.txt.") from None
            if error.code == 409:
                raise SystemExit("Проверьте, нет ли второго запущенного бота или активного webhook.") from None
            raise ConnectionError(f"Ошибка Telegram HTTP {error.code}") from None
        except (URLError, TimeoutError, ValueError, KeyError):
            raise ConnectionError("Не удалось получить ответ Telegram.") from None
