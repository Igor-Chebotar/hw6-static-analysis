# белый список vulture для tests
from unittest.mock import Mock

from tests.ru.hse.client.TestServerClientSystem import TestServerClientSystem

# настройка моков
Mock.return_value
Mock.side_effect

# autouse фикстура
TestServerClientSystem.server_for_tests
