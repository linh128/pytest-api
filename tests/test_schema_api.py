from config.config import TEST_PASSWORD, TEST_USERNAME
from utils.schema_validator import assert_schema


def test_login_response_schema(auth_client):
    resp = auth_client.login(TEST_USERNAME, TEST_PASSWORD)

    assert resp.status_code == 200
    assert_schema(resp.json(), "login_response.json")


def test_me_response_schema(auth_client, token):
    resp = auth_client.get_me(token)

    assert resp.status_code == 200
    assert_schema(resp.json(), "me_response.json")


def test_login_error_schema(auth_client):
    resp = auth_client.login(TEST_USERNAME, "sai_mat_khau")

    assert resp.status_code == 400
    assert_schema(resp.json(), "error_response.json")


def test_unauthorized_error_schema(auth_client):
    resp = auth_client.get_me()

    assert resp.status_code == 401
    assert_schema(resp.json(), "error_response.json")