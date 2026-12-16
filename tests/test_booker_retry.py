import pytest
import requests
pytestmark = pytest.mark.filterwarnings("ignore:Lỗi kết nối")

from api.base_client import BaseClient
from api.booker_client import MAX_RETRIES, BookerClient


def test_retries_connection_error_then_succeeds(monkeypatch):
    calls = {"n": 0}

    def fake_request(self, method, path, **kwargs):
        calls["n"] += 1
        if calls["n"] < 3:
            raise requests.exceptions.ConnectionError("reset")
        return "ok"

    monkeypatch.setattr(BaseClient, "request", fake_request)
    monkeypatch.setattr("time.sleep", lambda s: None)

    assert BookerClient().get("/ping") == "ok"
    assert calls["n"] == 3


def test_gives_up_after_max_retries(monkeypatch):
    calls = {"n": 0}

    def always_fail(self, method, path, **kwargs):
        calls["n"] += 1
        raise requests.exceptions.ConnectionError("reset")

    monkeypatch.setattr(BaseClient, "request", always_fail)
    monkeypatch.setattr("time.sleep", lambda s: None)

    with pytest.raises(requests.exceptions.ConnectionError):
        BookerClient().get("/ping")
    assert calls["n"] == MAX_RETRIES + 1


def test_does_not_retry_other_errors(monkeypatch):
    calls = {"n": 0}

    def broken(self, method, path, **kwargs):
        calls["n"] += 1
        raise ValueError("bug thật")

    monkeypatch.setattr(BaseClient, "request", broken) #giải lập lỗi kết nối

    with pytest.raises(ValueError):
        BookerClient().get("/ping")
    assert calls["n"] == 1

    