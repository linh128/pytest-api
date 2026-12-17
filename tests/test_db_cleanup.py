"""Test data qua DB: setup bằng INSERT trực tiếp, kiểm tra qua API, cleanup bằng DELETE trực tiếp."""

from utils import db
from utils.data_factory import build_product


def test_db_seeded_product_is_readable_via_api(demo_client, db_product_factory):
    product = db_product_factory()

    resp = demo_client.get_product(product["id"])

    assert resp.status_code == 200, f"GET trả {resp.status_code}: {resp.text[:200]}"
    body = resp.json()
    assert body["name"] == product["data"]["name"]
    assert body["price"] == product["data"]["price"]


def test_api_created_product_is_persisted_in_db(demo_client, db_conn, track_product_id):
    data = build_product()

    resp = demo_client.create_product(data)

    assert resp.status_code == 201, f"POST trả {resp.status_code}: {resp.text[:200]}"
    product_id = track_product_id(resp.json()["id"])  # đăng ký dọn ngay khi có id

    # đọc thẳng DB, không qua API, để chắc dữ liệu thật sự được lưu
    assert db.find_product_by_id(db_conn, product_id) == {"id": product_id, **data}


def test_delete_via_api_removes_row_in_db(demo_client, db_conn, db_product_factory):
    product = db_product_factory()
    assert db.find_product_by_id(db_conn, product["id"]) is not None

    resp = demo_client.delete_product(product["id"])

    assert resp.status_code == 204, f"DELETE trả {resp.status_code}: {resp.text[:200]}"
    assert db.find_product_by_id(db_conn, product["id"]) is None
