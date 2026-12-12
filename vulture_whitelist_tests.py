# Белый список vulture для каталога tests (ложные срабатывания).
# Файл не выполняется, vulture учитывает упомянутые в нем имена.
from unittest.mock import Mock

from tests.ru.hse.client.TestServerClientSystem import TestServerClientSystem

# Атрибуты настройки моков: их читает библиотека mock, а не код тестов
Mock.return_value
Mock.side_effect

# Фикстура pytest с autouse=True, вызывается самим pytest
TestServerClientSystem.server_for_tests
