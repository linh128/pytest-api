from api.base_client import BaseClient


class AuthClient(BaseClient):
    def login(self, username, password):
        return self.post(
            "/auth/login", json={"username": username, "password": password}
        )

    def get_me(self, token=None):
        headers = {"Authorization": f"Bearer {token}"} if token else {}
        return self.get("/auth/me", headers=headers)