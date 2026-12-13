import pytest

from api.auth_client import AuthClient
from config.config import TEST_PASSWORD, TEST_USERNAME
from api.products_client import ProductsClient


@pytest.fixture
def auth_client():
    return AuthClient()


@pytest.fixture
def token(auth_client):
    resp = auth_client.login(TEST_USERNAME, TEST_PASSWORD)
    assert resp.status_code == 200, f"Không đăng nhập được: {resp.status_code}"
    return resp.json()["accessToken"]


@pytest.fixture
def products_client():
    return ProductsClient()