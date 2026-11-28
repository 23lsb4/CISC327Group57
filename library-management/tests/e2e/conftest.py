import os
import socket
from urllib.parse import urlparse

import pytest

BASE_URL = os.environ.get("E2E_BASE_URL", "http://127.0.0.1:5000")

@pytest.fixture(scope="session")
def base_url():
    return BASE_URL

def server_is_up():
    parsed = urlparse(BASE_URL)
    try:
        socket.create_connection((parsed.hostname, parsed.port or 80), timeout=1).close()
        return True
    except OSError:
        return False

def pytest_collection_modifyitems(config, items):
    if server_is_up():
        return
    skip_e2e = pytest.mark.skip(reason=f"No server running at {BASE_URL}")
    for item in items:
        if "e2e" in item.path.parts:
            item.add_marker(skip_e2e)
