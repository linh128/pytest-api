import time
import warnings
import requests

from api.base_client import BaseClient
from config.config import BOOKER_BASE_URL

MAX_RETRIES = 2
RETRY_DELAY = 1


class BookerClient(BaseClient):
    def __init__(self, base_url=BOOKER_BASE_URL):
        super().__init__(base_url)

    def request(self, method, path, **kwargs):
        # API này chỉ trả JSON khi có header Accept, nên gắn sẵn cho mọi request
        headers = {"Accept": "application/json", **kwargs.pop("headers", {})}
        for attempt in range(MAX_RETRIES + 1):
            try:
                return super().request(method, path, headers=headers, **kwargs)
            except requests.exceptions.ConnectionError as exc:
                if attempt == MAX_RETRIES:
                    raise
                warnings.warn(
                    f"Lỗi kết nối {method} {path}, thử lại lần {attempt + 1}: {exc!r}"[:200]
                )
                time.sleep(RETRY_DELAY * (attempt + 1))

    @staticmethod
    def _auth(token):
        return {"Cookie": f"token={token}"} if token else {}

    def create_token(self, username, password):
        return self.post("/auth", json={"username": username, "password": password})

    def create_booking(self, data):
        return self.post("/booking", json=data)

    def get_booking(self, booking_id):
        return self.get(f"/booking/{booking_id}")

    def update_booking(self, booking_id, data, token=None):
        return self.put(
            f"/booking/{booking_id}", json=data, headers=self._auth(token)
        )

    def delete_booking(self, booking_id, token=None):
        return self.delete(f"/booking/{booking_id}", headers=self._auth(token))