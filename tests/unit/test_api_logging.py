import logging

import pytest
import requests

from api.api_client import ApiClient


def test_http_logging_does_not_expose_payload_or_exception_secrets(monkeypatch, caplog):
    client = ApiClient()
    secret = "PRIVATE-SENTINEL-do-not-log"
    error = requests.Timeout(secret)

    def fail_request(*args, **kwargs):
        raise error

    monkeypatch.setattr(client.session, "request", fail_request)
    with caplog.at_level(logging.INFO, logger="api.api_client"):
        try:
            with pytest.raises(requests.Timeout) as caught:
                client.post(f"/posts?token={secret}#private", {"title": secret, "body": secret, "userId": 1})
            assert caught.value is error
        finally:
            client.close()
    messages = [record.getMessage() for record in caplog.records if record.name == "api.api_client"]
    assert messages == ["HTTP POST /posts", "HTTP POST /posts failed (Timeout)", "HTTP session closed"]
    assert secret not in "\n".join(messages)
