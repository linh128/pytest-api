import uuid


def build_booking(**overrides):
    """Sinh dữ liệu booking có tên duy nhất. Muốn đổi trường nào thì truyền vào."""
    booking = {
        "firstname": f"QA-{uuid.uuid4().hex[:8]}",
        "lastname": "Autotest",
        "totalprice": 111,
        "depositpaid": True,
        "bookingdates": {"checkin": "2026-01-01", "checkout": "2026-01-05"},
        "additionalneeds": "Breakfast",
    }
    booking.update(overrides)
    return booking