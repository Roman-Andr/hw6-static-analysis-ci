import os
import shutil
import socket

# The system test starts the local server JAR (see server_for_tests).
import subprocess  # nosec B404
import tempfile
import time
from pathlib import Path
from uuid import uuid4

import pytest

from ru.hse.OperationResponse import OperationResponse
from ru.hse.client.ApiClient import ApiClient
from ru.hse.client.Client import Client

SERVER_URL = "http://localhost:7000"
START_TIMEOUT_S = 30.0
STOP_TIMEOUT_S = 15.0


def _find_java() -> str:
    """Absolute path to java: JAVA_HOME/bin first, then PATH."""
    java_home = os.getenv("JAVA_HOME")
    java = (
        shutil.which("java", path=str(Path(java_home) / "bin")) if java_home else None
    )
    java = java or shutil.which("java")
    if java is None:
        pytest.fail("Java 17+ not found: add java to PATH or set JAVA_HOME")
    return java


def _port_busy() -> bool:
    with socket.socket() as probe:
        # Without a timeout connect may hang for minutes if the SYN to a closed
        # port is dropped instead of refused (seen on WSL).
        probe.settimeout(1.0)
        return probe.connect_ex(("127.0.0.1", 7000)) == 0


def _wait_ready(process: subprocess.Popen, log_path: Path) -> None:
    """Wait until the server answers API requests, not only opens the port.

    ApiServer calls Javalin.start() before it registers the routes, so an open
    port is not enough. /account/balance is registered last; for an unknown
    session a ready server answers NOT_LOGGED and changes nothing.
    """
    api = ApiClient(SERVER_URL)
    deadline = time.monotonic() + START_TIMEOUT_S
    while api.get_balance("user", -1).code != OperationResponse.NOT_LOGGED:
        if process.poll() is not None or time.monotonic() > deadline:
            log = log_path.read_text(encoding="utf-8", errors="replace")[-3000:]
            pytest.fail(f"Server did not start (exit code {process.poll()}):\n{log}")
        time.sleep(0.1)


def _unique_login(prefix: str) -> str:
    return f"{prefix}_{uuid4().hex[:12]}"


class TestServerClientSystem:
    @pytest.fixture(scope="module", autouse=True)
    def server_for_tests(self):
        if os.getenv("SERVER_URL"):
            yield "external-server"
            return

        if _port_busy():
            pytest.fail(
                "Port 7000 is already in use; stop that process or set SERVER_URL"
            )

        project_root = Path(__file__).resolve().parents[4]
        jar_path = project_root / "server" / "HomeTask04Java.jar"

        # The server keeps its HSQLDB files (accounts.*) in the working directory.
        # A fresh temporary directory gives every run a clean database and keeps
        # server/ unchanged.
        with tempfile.TemporaryDirectory(prefix="hw6_server_") as work_dir:
            log_path = Path(work_dir) / "server.log"
            with open(log_path, "wb") as log_file:
                # Fixed argv with an absolute java path, no shell and no user input.
                process = subprocess.Popen(  # nosec B603
                    [_find_java(), "-jar", str(jar_path)],
                    cwd=work_dir,
                    stdin=subprocess.PIPE,
                    stdout=log_file,
                    stderr=subprocess.STDOUT,
                )
                try:
                    _wait_ready(process, log_path)
                    yield "local-server"
                finally:
                    try:
                        # Regular shutdown: the server reads the "stop" command.
                        process.communicate(b"stop\n", timeout=STOP_TIMEOUT_S)
                    except subprocess.TimeoutExpired:
                        process.kill()
                        process.wait()

    def setup_method(self):
        self.client = Client(os.getenv("SERVER_URL", SERVER_URL), None)

    def test_client_register_success(self):
        # arrange
        login = _unique_login("loginRegisterCorrect")

        # act
        account = self.client.register(login, "somePassword")

        # assert
        assert account is not None
        # A fresh server numbers sessions from 0, so 0 is a valid session too.
        assert account.active_session is not None

        self.client.logout(account)

    def test_client_login_success(self):
        # arrange
        login = _unique_login("loginCorrectForRelogin")
        account = self.client.register(login, "somePassword")
        self.client.logout(account)

        # act
        account = self.client.login(login, "somePassword")

        # assert
        assert account is not None
        assert account.active_session is not None

        self.client.logout(account)
