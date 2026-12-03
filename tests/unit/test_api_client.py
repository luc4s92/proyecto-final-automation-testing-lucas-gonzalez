import pytest
import requests

from api.api_client import ApiClient
from utils.config import HTTP_TIMEOUT


@pytest.mark.parametrize("method", ["get", "post", "delete"])
def test_client_sends_url_timeout_and_returns_error_response(monkeypatch, method):
    client = ApiClient("https://api.example/")
    response = requests.Response()
    response.status_code = 404
    calls = []

    def fake_request(*args, **kwargs):
        calls.append((args, kwargs))
        return response

    monkeypatch.setattr(client.session, "request", fake_request)
    payload = {"title": "Local test"}
    try:
        result = client.post("/posts", payload) if method == "post" else getattr(client, method)("/posts")
        expected_kwargs = {"timeout": HTTP_TIMEOUT}
        if method == "post":
            expected_kwargs["json"] = payload
        assert calls == [((method.upper(), "https://api.example/posts"), expected_kwargs)]
        assert result is response
        assert result.status_code == 404
    finally:
        client.close()


@pytest.mark.parametrize("error_type", [requests.Timeout, requests.ConnectionError])
def test_client_does_not_hide_transport_errors_or_retry(monkeypatch, error_type):
    client = ApiClient()
    error = error_type("Controlled transport error")
    calls = []

    def failing_request(*args, **kwargs):
        calls.append((args, kwargs))
        raise error

    monkeypatch.setattr(client.session, "request", failing_request)
    try:
        with pytest.raises(error_type) as caught:
            client.get("/posts")
        assert caught.value is error
        assert len(calls) == 1
        assert calls[0][1]["timeout"] == HTTP_TIMEOUT
    finally:
        client.close()


def test_client_closes_its_session(monkeypatch):
    client = ApiClient()
    closed = []
    monkeypatch.setattr(client.session, "close", lambda: closed.append(True))
    client.close()
    assert closed == [True]
