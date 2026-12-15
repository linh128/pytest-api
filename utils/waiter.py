import time


def wait_until(
    condition,
    timeout=10,
    interval=0.5,
    message="Điều kiện chưa thỏa",
    ignore_exceptions=(),
):
    """Gọi condition() lặp lại cho tới khi trả về giá trị truthy.

    Trả về chính giá trị đó. Hết timeout thì ném TimeoutError.
    Chỉ các lỗi nằm trong ignore_exceptions mới được bỏ qua và thử lại.
    """
    deadline = time.monotonic() + timeout
    last_error = None
    while True:
        try:
            result = condition()
            if result:
                return result
            last_error = None
        except ignore_exceptions as exc:
            last_error = exc
        if time.monotonic() >= deadline:
            break
        time.sleep(interval)

    detail = f" (lỗi gần nhất: {last_error!r})" if last_error else ""
    raise TimeoutError(f"{message} sau {timeout}s{detail}")