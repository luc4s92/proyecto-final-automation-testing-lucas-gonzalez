import pytest

from api.api_client import ApiClient


@pytest.fixture
def api_client():
    client = ApiClient()
    try:
        yield client
    finally:
        client.close()
