import pytest
import warnings
import requests

from api.auth_client import AuthClient
from api.booker_client import BookerClient
from api.products_client import ProductsClient
from config.config import (
    BOOKER_PASSWORD,
    BOOKER_USERNAME,
    TEST_PASSWORD,
    TEST_USERNAME,
)
from utils.data_factory import build_booking


@pytest.fixture
def auth_client():
    return AuthClient()


@pytest.fixture(scope="session")
def token():
    resp = AuthClient().login(TEST_USERNAME, TEST_PASSWORD)
    assert resp.status_code == 200, f"Không đăng nhập được: {resp.status_code}"
    return resp.json()["accessToken"]


@pytest.fixture
def products_client():
    return ProductsClient()

@pytest.fixture
def booker_client():
    return BookerClient()


@pytest.fixture(scope="session")
def booker_token():
    resp = BookerClient().create_token(BOOKER_USERNAME, BOOKER_PASSWORD)
    assert resp.status_code == 200, f"Không lấy được token: {resp.status_code}"
    return resp.json()["token"]


@pytest.fixture
def cleanup_ids(booker_client, booker_token):
    """Danh sách id cần dọn. Sau khi test xong, xóa hết, kể cả khi test fail."""
    ids = []
    yield ids
    for booking_id in ids:
        try:
            booker_client.delete_booking(booking_id, booker_token)
        except requests.exceptions.RequestException as exc:
            warnings.warn(f"Không dọn được booking {booking_id}: {exc!r}"[:200])


@pytest.fixture
def booking_factory(booker_client, cleanup_ids):
    """Trả về hàm tạo booking; mỗi booking tạo ra được đăng ký để tự xóa."""

    def create(**overrides):
        data = build_booking(**overrides)
        resp = booker_client.create_booking(data)
        assert resp.status_code == 200, f"Không tạo được booking: {resp.status_code}"
        booking_id = resp.json()["bookingid"]
        cleanup_ids.append(booking_id)
        return {"id": booking_id, "data": data}

    return create


@pytest.fixture
def booking(booking_factory):
    """Một booking có sẵn cho test: tạo trước, tự xóa sau."""
    return booking_factory()