import uuid


def unique_name(prefix="QA-"):
    """Tên duy nhất dạng QA-xxxxxxxx, để nhận ra và dọn dữ liệu test."""
    return f"{prefix}{uuid.uuid4().hex[:8]}"


def build_booking(**overrides):
    """Sinh dữ liệu booking có tên duy nhất. Muốn đổi trường nào thì truyền vào."""
    booking = {
        "firstname": unique_name(),
        "lastname": "Autotest",
        "totalprice": 111,
        "depositpaid": True,
        "bookingdates": {"checkin": "2026-01-01", "checkout": "2026-01-05"},
        "additionalneeds": "Breakfast",
    }
    booking.update(overrides)
    return booking


def build_product(**overrides):
    """Sinh dữ liệu sản phẩm cho demo_app có tên duy nhất. Muốn đổi trường nào thì truyền vào."""
    product = {"name": unique_name(), "price": 19.99}
    product.update(overrides)
    return product
