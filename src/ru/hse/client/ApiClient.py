import socket
from typing import Any, Dict
from urllib.parse import urlparse

import requests

from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.IAuthorizationSource import IAuthorizationSource
from ru.hse.OperationResponse import OperationResponse

# Таймаут сетевых запросов в секундах
REQUEST_TIMEOUT = 10


class ApiClient(IAccountDataSource, IAuthorizationSource):
    def __init__(self, url: str):
        self.connection_uri = url

    def post(self, path: str, body: Dict[str, Any]) -> OperationResponse:
        headers = {"Content-Type": "application/json"}
        try:
            response = requests.post(
                f"{self.connection_uri}{path}",
                json=body,
                headers=headers,
                timeout=REQUEST_TIMEOUT,
            )
            response.raise_for_status()
            return OperationResponse.from_string(response.text)
        except requests.ConnectionError as ce:
            return OperationResponse(OperationResponse.CONNECTION_ERROR, str(ce))
        except Exception as e:
            return OperationResponse(OperationResponse.UNDEFINED_ERROR, str(e))

    def withdraw(self, login: str, session: int, amount: float) -> OperationResponse:
        body = {"login": login, "session": session, "amount": amount}
        return self.post("/account/withdraw", body)

    def deposit(self, login: str, session: int, amount: float) -> OperationResponse:
        body = {"login": login, "session": session, "amount": amount}
        return self.post("/account/deposit", body)

    def get_balance(self, login: str, session: int) -> OperationResponse:
        return self.post("/account/balance", {"login": login, "session": session})

    def register(self, login: str, password: str) -> OperationResponse:
        return self.post("/register", {"login": login, "password": password})

    def login(self, login: str, password: str) -> OperationResponse:
        return self.post("/login", {"login": login, "password": password})

    def logout(self, login: str, active_session: int) -> OperationResponse:
        body = {"login": login, "session": active_session}
        return self.post("/account/logout", body)

    def ping(self, host: str, retry_count: int) -> bool:
        # Проверка доступности через TCP-подключение к порту сервера.
        # Раньше вызывался системный ping через shell=True,
        # что позволяло выполнить произвольную команду через host.
        port = urlparse(self.connection_uri).port or 80
        for _ in range(max(1, retry_count)):
            try:
                with socket.create_connection((host, port), timeout=REQUEST_TIMEOUT):
                    return True
            except OSError:
                continue
        return False
