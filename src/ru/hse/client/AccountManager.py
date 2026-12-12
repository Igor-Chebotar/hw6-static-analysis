from collections import deque
from threading import Lock
from typing import Deque, Dict, List, Optional, Tuple

from ru.hse.Account import Account
from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.IAuthorizationSource import IAuthorizationSource
from ru.hse.OperationException import OperationException
from ru.hse.OperationResponse import OperationResponse

# Коды ответа сервера, которые передаются пользователю без изменений.
# Остальные коды оборачиваются в INCORRECT_RESPONSE.
REGISTER_ERRORS = (
    OperationResponse.CONNECTION_ERROR,
    OperationResponse.UNDEFINED_ERROR,
    OperationResponse.INCORRECT_RESPONSE,
    OperationResponse.ALREADY_LOGGED,
)
LOGIN_ERRORS = (
    OperationResponse.CONNECTION_ERROR,
    OperationResponse.UNDEFINED_ERROR,
    OperationResponse.NO_USER_INCORRECT_PASSWORD,
    OperationResponse.INCORRECT_RESPONSE,
    OperationResponse.ALREADY_LOGGED,
)
LOGOUT_ERRORS = (
    OperationResponse.CONNECTION_ERROR,
    OperationResponse.UNDEFINED_ERROR,
    OperationResponse.NOT_LOGGED,
    OperationResponse.INCORRECT_SESSION,
    OperationResponse.INCORRECT_RESPONSE,
)
CALL_REGISTER_CODES = (
    OperationResponse.CONNECTION_ERROR,
    OperationResponse.UNDEFINED_ERROR,
    OperationResponse.ALREADY_INITIATED,
)
CALL_LOGIN_CODES = (
    OperationResponse.CONNECTION_ERROR,
    OperationResponse.UNDEFINED_ERROR,
    OperationResponse.NO_USER_INCORRECT_PASSWORD,
    OperationResponse.ALREADY_LOGGED,
)
CALL_LOGOUT_CODES = (
    OperationResponse.SUCCEED,
    OperationResponse.CONNECTION_ERROR,
    OperationResponse.UNDEFINED_ERROR,
    OperationResponse.NOT_LOGGED,
    OperationResponse.INCORRECT_SESSION,
)


def incorrect_response(response: OperationResponse) -> OperationResponse:
    return OperationResponse(OperationResponse.INCORRECT_RESPONSE, response)


def pass_or_wrap(
    response: OperationResponse, codes: Tuple[int, ...]
) -> OperationResponse:
    if response.code in codes:
        return response
    return incorrect_response(response)


class AccountManager:
    def __init__(
        self, serv: IAuthorizationSource, server_accounts_data: IAccountDataSource
    ):
        self.server_auth_data: Optional[IAuthorizationSource] = None
        self.server_accounts_data: Optional[IAccountDataSource] = None
        self.exceptions_list: Deque[OperationException] = deque()
        self.accounts_lock = Lock()
        self.exceptions_lock = Lock()
        self.active_accounts: Dict[str, Account] = {}
        self.init(serv, server_accounts_data)

    @staticmethod
    def encode_password(password: str) -> str:
        return f"encoded_{password}"

    @staticmethod
    def get_encoded_password(password: str) -> Optional[str]:
        return AccountManager.encode_password(password) if password else None

    def init(self, auth_source: IAuthorizationSource, data_source: IAccountDataSource):
        if self.server_auth_data or self.server_accounts_data:
            raise OperationException(
                OperationResponse(code=OperationResponse.ALREADY_INITIATED)
            )
        if not auth_source or not data_source:
            raise OperationException(
                OperationResponse(code=OperationResponse.NULL_ARGUMENT)
            )
        self.server_auth_data = auth_source
        self.server_accounts_data = data_source

    def auth_source(self) -> IAuthorizationSource:
        # после init() источник всегда задан, проверка нужна для типизации
        if self.server_auth_data is None:
            raise OperationException(
                OperationResponse(code=OperationResponse.NULL_ARGUMENT)
            )
        return self.server_auth_data

    def register_code(self, code: int, body: object = None):
        self.register_exception(OperationException(OperationResponse(code, body)))

    def accept_account(
        self, login: str, response: OperationResponse, errors: Tuple[int, ...]
    ) -> Optional[Account]:
        if response.code == OperationResponse.SUCCEED:
            account = response.body
            self.active_accounts[login] = account
            return account
        self.register_exception(OperationException(pass_or_wrap(response, errors)))
        return None

    def register(self, login: str, password: str) -> Optional[Account]:
        if not login or not password:
            self.register_code(OperationResponse.NULL_ARGUMENT)
            return None

        with self.accounts_lock:
            if self.active_accounts.get(login):
                self.register_code(OperationResponse.ALREADY_INITIATED)
                return None
            response = self.call_register(login, self.encode_password(password))
            return self.accept_account(login, response, REGISTER_ERRORS)

    def login(self, login: str, password: str) -> Optional[Account]:
        if not login or not password:
            self.register_code(OperationResponse.NULL_ARGUMENT)
            return None

        with self.accounts_lock:
            active_account = self.active_accounts.get(login)
            if active_account:
                self.register_code(
                    OperationResponse.ALREADY_LOGGED, active_account.active_session
                )
                return None
            response = self.call_login(login, self.encode_password(password))
            return self.accept_account(login, response, LOGIN_ERRORS)

    def make_account(
        self, login: str, response: OperationResponse
    ) -> OperationResponse:
        session = response.body
        # номер сессии 0 корректен: сервер выдает его первому пользователю
        if isinstance(session, int):
            account = Account(login)
            account.active_session = session
            account.init_data_storage(self.server_accounts_data)
            return OperationResponse(code=OperationResponse.SUCCEED, body=account)
        return incorrect_response(response)

    def call_register(self, login: str, password: str) -> OperationResponse:
        response = self.auth_source().register(login, password)
        if response.code == OperationResponse.SUCCEED:
            return self.make_account(login, response)
        return pass_or_wrap(response, CALL_REGISTER_CODES)

    def call_login(self, login: str, password: str) -> OperationResponse:
        response = self.auth_source().login(login, password)
        if response.code == OperationResponse.SUCCEED:
            return self.make_account(login, response)
        return pass_or_wrap(response, CALL_LOGIN_CODES)

    def call_logout(self, account: Account) -> OperationResponse:
        session = account.get_active_session()
        if session is None:
            return OperationResponse(code=OperationResponse.NOT_LOGGED)
        response = self.auth_source().logout(account.get_login(), session)
        return pass_or_wrap(response, CALL_LOGOUT_CODES)

    def logout(self, account: Optional[Account]) -> bool:
        if not account or not account.get_login():
            self.register_code(OperationResponse.NULL_ARGUMENT)
            return False
        active_account = self.active_accounts.get(account.get_login())
        if not active_account:
            self.register_code(OperationResponse.NOT_LOGGED)
            return False
        response = self.call_logout(active_account)
        if response.code == OperationResponse.SUCCEED:
            del self.active_accounts[account.get_login()]
            return True
        self.register_exception(
            OperationException(pass_or_wrap(response, LOGOUT_ERRORS))
        )
        return False

    def register_exception(self, exception: OperationException):
        with self.exceptions_lock:
            self.exceptions_list.append(exception)

    def get_exceptions(self) -> List[OperationException]:
        with self.exceptions_lock:
            # копия, чтобы список нельзя было изменить снаружи
            return list(self.exceptions_list)
