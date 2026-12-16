import random
import threading
import time

from utils.waiter import wait_until


def start_async_job():
    state = {"done": False}
    delay = random.uniform(0.5, 2.5)
    threading.Timer(delay, lambda: state.update(done=True)).start()
    return state


def test_with_sleep_is_flaky():
    state = start_async_job()
    time.sleep(1.5)  # đoán một con số cố định
    assert state["done"]


def test_with_wait_until_is_stable():
    state = start_async_job()
    wait_until(lambda: state["done"], timeout=5, interval=0.1, message="Job chưa xong")
    assert state["done"]