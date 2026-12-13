import pytest

from config.config import TEST_PASSWORD, TEST_USERNAME


# Login với tài khoản demo đúng: phải trả 200, đúng username và có đủ accessToken, refreshToken
def test_login_success(auth_client):
    resp = auth_client.login(TEST_USERNAME, TEST_PASSWORD)
    body = resp.json()

    assert resp.status_code == 200
    assert body["username"] == TEST_USERNAME
    assert body["accessToken"]
    assert body["refreshToken"]


# Login sai mật khẩu: phải bị từ chối với 400 và message "Invalid credentials"
def test_login_wrong_password(auth_client):
    resp = auth_client.login(TEST_USERNAME, "sai_mat_khau")

    assert resp.status_code == 400
    assert resp.json()["message"] == "Invalid credentials"


# Gọi /auth/me với token hợp lệ (lấy từ fixture token): phải trả 200 và đúng user đã đăng nhập
def test_get_me_with_token(auth_client, token):
    resp = auth_client.get_me(token)

    assert resp.status_code == 200
    assert resp.json()["username"] == TEST_USERNAME


# Gọi /auth/me không gửi token: phải trả 401 và báo thiếu access token
def test_get_me_without_token(auth_client):
    resp = auth_client.get_me()

    assert resp.status_code == 401
    assert resp.json()["message"] == "Access Token is required"


# Gọi /auth/me với token rác: đúng chuẩn phải là 401, nhưng server đang trả 500 (bug đã biết).
# xfail(strict=True): test được phép fail; nếu server sửa bug và test pass thì pytest báo lỗi
# để nhắc gỡ đánh dấu xfail
@pytest.mark.xfail(
    reason="Server trả 500 cho token sai, chuẩn HTTP phải là 401",
    strict=True,
)
def test_get_me_invalid_token(auth_client):
    resp = auth_client.get_me("abc.def.ghi")

    assert resp.status_code == 401
