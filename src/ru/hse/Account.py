import secrets
from typing import List, Optional, Tuple

from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.OperationResponse import OperationResponse

# Ответы сервера, которые заменяются стандартными экземплярами
STANDARD_RESPONSES = {
    OperationResponse.CONNECTION_ERROR: OperationResponse.CONNECTION_ERROR_RESPONSE,
    OperationResponse.NOT_LOGGED: OperationResponse.NOT_LOGGED_RESPONSE,
    OperationResponse.INCORRECT_SESSION: OperationResponse.INCORRECT_SESSION_RESPONSE,
}

WITHDRAW_STANDARD = (
    OperationResponse.CONNECTION_ERROR,
    OperationResponse.INCORRECT_SESSION,
    OperationResponse.NOT_LOGGED,
)
DEPOSIT_STANDARD = (
    OperationResponse.CONNECTION_ERROR,
    OperationResponse.NOT_LOGGED,
)
BALANCE_STANDARD = (
    OperationResponse.CONNECTION_ERROR,
    OperationResponse.NOT_LOGGED,
    OperationResponse.INCORRECT_SESSION,
)


def convert_response(
    response: OperationResponse,
    standard_codes: Tuple[int, ...],
    float_body_codes: Tuple[int, ...],
) -> OperationResponse:
    code = response.code
    if code in standard_codes:
        return STANDARD_RESPONSES[code]
    if code == OperationResponse.UNDEFINED_ERROR:
        return response
    if code in float_body_codes and isinstance(response.body, float):
        return OperationResponse(code, response.body)
    return OperationResponse(OperationResponse.INCORRECT_RESPONSE, response)


class Account:
    def __init__(self, login: str):
        self.storage: Optional[IAccountDataSource] = None
        self.login = login
        self.active_session: Optional[int] = None

        rng = secrets.SystemRandom()
        self._private_key: List[str] = [
            f"{secrets.randbits(64)} {rng.random()}" for _ in range(256)
        ]

    def get_login(self) -> str:
        return self.login

    def get_active_session(self) -> Optional[int]:
        return self.active_session

    def withdraw(self, amount: float) -> OperationResponse:
        if self.storage is None:
            return OperationResponse.CONNECTION_ERROR_RESPONSE
        if self.active_session is None:
            return OperationResponse.NOT_LOGGED_RESPONSE
        response = self.storage.withdraw(self.login, self.active_session, amount)
        return convert_response(
            response,
            WITHDRAW_STANDARD,
            (OperationResponse.NO_MONEY, OperationResponse.SUCCEED),
        )

    def deposit(self, amount: float) -> OperationResponse:
        if self.storage is None:
            return OperationResponse.CONNECTION_ERROR_RESPONSE
        if self.active_session is None:
            return OperationResponse.NOT_LOGGED_RESPONSE
        response = self.storage.deposit(self.login, self.active_session, amount)
        return convert_response(
            response, DEPOSIT_STANDARD, (OperationResponse.SUCCEED,)
        )

    def get_balance(self) -> OperationResponse:
        if self.storage is None:
            return OperationResponse.CONNECTION_ERROR_RESPONSE
        if self.active_session is None:
            return OperationResponse.NOT_LOGGED_RESPONSE
        response = self.storage.get_balance(self.login, self.active_session)
        return convert_response(
            response, BALANCE_STANDARD, (OperationResponse.SUCCEED,)
        )

    def init_data_storage(self, accounts_data: Optional[IAccountDataSource]):
        self.storage = accounts_data
