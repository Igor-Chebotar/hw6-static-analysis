# Белый список для vulture.
# Здесь только публичный API, который не вызывается внутри src,
# но используется снаружи (в тестах или пользователями библиотеки).
# Файл не выполняется, vulture учитывает упомянутые в нем имена.
from ru.hse.Account import Account
from ru.hse.client.AccountManager import AccountManager
from ru.hse.client.ApiClient import ApiClient
from ru.hse.client.Client import Client
from ru.hse.IAuthorizationSource import IAuthorizationSource
from ru.hse.OperationResponse import OperationResponse

# Класс Client является точкой входа библиотеки, его создают тесты
Client
Client.get_account_manager

# Используется в тестах для вычисления закодированного пароля
AccountManager.get_encoded_password

# Метод интерфейса авторизации и его реализация
IAuthorizationSource.ping
ApiClient.ping

# Ключевые данные аккаунта (состояние модели, а не исполняемый код)
Account._private_key

# Стандартные экземпляры ответов, часть публичного API OperationResponse
OperationResponse.ACCOUNT_MANAGER_RESPONSE
OperationResponse.NO_USER_INCORRECT_PASSWORD_RESPONSE
OperationResponse.UNDEFINED_ERROR_RESPONSE
OperationResponse.SUCCEED_RESPONSE
OperationResponse.NO_MONEY_RESPONSE
OperationResponse.ENCODING_ERROR_RESPONSE
OperationResponse.ALREADY_INITIATED_RESPONSE
OperationResponse.NULL_ARGUMENT_EXCEPTION
