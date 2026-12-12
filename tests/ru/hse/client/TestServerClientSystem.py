import os
import time
import socket
import pytest
import requests
from contextlib import suppress
from subprocess import PIPE, Popen, TimeoutExpired
from pathlib import Path
from random import randint

from ru.hse.client.Client import Client


def _wait_port(host: str, port: int, timeout_s: float = 10.0) -> None:
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        try:
            with socket.create_connection((host, port), timeout=0.3):
                return
        except OSError:
            time.sleep(0.1)
    raise RuntimeError(f"Server did not start on {host}:{port} within {timeout_s}s")


def _wait_routes(url: str, timeout_s: float = 10.0) -> None:
    # порт открывается раньше, чем сервер регистрирует маршруты,
    # поэтому ждем, пока /login перестанет отвечать 404
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        with suppress(requests.RequestException):
            response = requests.post(f"{url}/login", json={}, timeout=1)
            if response.status_code != 404:
                return
        time.sleep(0.1)
    raise RuntimeError(f"Server routes are not ready on {url} within {timeout_s}s")


def _stop_server(process: Popen) -> None:
    # сначала просим сервер завершиться командой stop, затем завершаем процесс
    with suppress(OSError, ValueError):
        if process.stdin:
            process.stdin.write("stop\n")
            process.stdin.flush()
    try:
        process.wait(timeout=5)
        return
    except TimeoutExpired:
        process.terminate()
    try:
        process.wait(timeout=3)
    except TimeoutExpired:
        process.kill()


class TestServerClientSystem:
    @pytest.fixture(scope="module", autouse=True)
    def server_for_tests(self):
        server_url = os.getenv("SERVER_URL")
        if server_url:
            yield "external-server"
            return

        project_root = Path(__file__).resolve().parents[4]
        server_dir = project_root / "server"
        jar_path = server_dir / "HomeTask04Java.jar"

        process = Popen(
            ["java", "-jar", jar_path.name],
            cwd=str(server_dir),
            stdin=PIPE,
            stdout=PIPE,
            stderr=PIPE,
            text=True,
        )

        _wait_port("127.0.0.1", 7000, timeout_s=12)
        _wait_routes("http://127.0.0.1:7000")

        yield "local-server"

        _stop_server(process)

    def setup_method(self):
        self.client = Client(os.getenv("SERVER_URL", "http://localhost:7000"), None)

    def test_client_register_success(self):
        # arrange
        rand_value = randint(0, 2000)
        login = f"loginRegisterCorrect_{rand_value}"

        # act
        account = self.client.register(login, "somePassword")

        # assert
        assert account is not None
        assert account.active_session is not None

        self.client.logout(account)

    def test_client_login_success(self):
        # arrange
        rand_value = randint(0, 2000)
        login = f"loginCorrectForRelogin_{rand_value}"
        account = self.client.register(login, "somePassword")
        self.client.logout(account)

        # act
        account = self.client.login(login, "somePassword")

        # assert
        assert account is not None
        assert account.active_session is not None

        self.client.logout(account)
