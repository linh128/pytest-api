import requests

from config.config import API_BASE_URL, TEST_PASSWORD, TEST_USERNAME, TIMEOUT

CREDS = {"username": TEST_USERNAME, "password": TEST_PASSWORD}


def show(title, resp):
    print(f"=== {title} ===")
    print("STATUS:", resp.status_code)
    try:
        body = resp.json()
        print("KEYS:", list(body.keys()) if isinstance(body, dict) else type(body))
        if resp.status_code >= 400:
            print("BODY:", body)
    except ValueError:
        print("BODY (không phải JSON):", resp.text[:200])


r = requests.post(f"{API_BASE_URL}/auth/login", json=CREDS, timeout=TIMEOUT)
show("Login đúng", r)
token = r.json().get("accessToken", "")

show(
    "Login sai mật khẩu",
    requests.post(
        f"{API_BASE_URL}/auth/login",
        json={**CREDS, "password": "sai"},
        timeout=TIMEOUT,
    ),
)
show(
    "/auth/me có token",
    requests.get(
        f"{API_BASE_URL}/auth/me",
        headers={"Authorization": f"Bearer {token}"},
        timeout=TIMEOUT,
    ),
)
show("/auth/me không token", requests.get(f"{API_BASE_URL}/auth/me", timeout=TIMEOUT))
show(
    "/auth/me token rác",
    requests.get(
        f"{API_BASE_URL}/auth/me",
        headers={"Authorization": "Bearer abc.def.ghi"},
        timeout=TIMEOUT,
    ),
)
