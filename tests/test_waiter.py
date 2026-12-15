import threading
import time

import pytest

from utils.waiter import wait_until


def test_returns_when_condition_becomes_true():
    state = {"done": False}
    # giả lập sự kiện bất đồng bộ: sau 1 giây trạng thái mới đổi
    threading.Timer(1.0, lambda: state.update(done=True)).start()

    result = wait_until(lambda: state["done"], timeout=5, interval=0.2)

    assert result is True


def test_returns_immediately_if_already_true():
    start = time.monotonic()

    wait_until(lambda: True, timeout=5)

    assert time.monotonic() - start < 1


def test_raises_timeout_with_clear_message():
    with pytest.raises(TimeoutError, match="Đơn chưa hoàn tất"):
        wait_until(lambda: False, timeout=1, interval=0.2, message="Đơn chưa hoàn tất")


def test_retries_on_ignored_exception():
    calls = {"n": 0}

    def flaky():
        calls["n"] += 1
        if calls["n"] < 3:
            raise ConnectionError("lỗi tạm thời")
        return "ok"

    result = wait_until(
        flaky, timeout=5, interval=0.1, ignore_exceptions=(ConnectionError,)
    )

    assert result == "ok"
    assert calls["n"] == 3


def test_does_not_hide_unexpected_exceptions():
    def broken():
        raise ValueError("bug thật")

    with pytest.raises(ValueError):
        wait_until(broken, timeout=2, interval=0.1)