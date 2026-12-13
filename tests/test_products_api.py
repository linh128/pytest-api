import json

import pytest

from utils.schema_validator import assert_schema


def test_list_products_default(products_client):
    resp = products_client.list_products()
    body = resp.json()

    assert resp.status_code == 200
    assert_schema(body, "product_list.json")
    assert len(body["products"]) > 0
    assert body["total"] >= len(body["products"])
    for product in body["products"]:
        assert_schema(product, "product.json")


@pytest.mark.parametrize("limit", [1, 5, 10])
def test_pagination_limit(products_client, limit):
    body = products_client.list_products(limit=limit).json()

    assert len(body["products"]) == limit
    assert body["limit"] == limit
    assert body["skip"] == 0


def test_pagination_pages_do_not_overlap(products_client):
    page1 = products_client.list_products(limit=5, skip=0).json()
    page2 = products_client.list_products(limit=5, skip=5).json()

    ids1 = {p["id"] for p in page1["products"]}
    ids2 = {p["id"] for p in page2["products"]}

    assert page2["skip"] == 5
    assert ids1.isdisjoint(ids2)
    assert page1["total"] == page2["total"]


def test_get_product_by_id(products_client):
    resp = products_client.get_product(1)
    body = resp.json()

    assert resp.status_code == 200
    assert_schema(body, "product.json")
    assert body["id"] == 1


def test_get_product_not_found(products_client):
    resp = products_client.get_product(999999)

    assert resp.status_code == 404
    assert resp.json()["message"] == "Product with id '999999' not found"
    assert_schema(resp.json(), "error_response.json")


def test_search_returns_matching_products(products_client):
    body = products_client.search("phone").json()

    assert body["total"] > 0
    assert len(body["products"]) > 0
    for p in body["products"]:
        assert "phone" in json.dumps(p).lower(), f"Sản phẩm id={p['id']} không chứa 'phone'"


def test_search_no_match(products_client):
    body = products_client.search("zzzzzzzzqqqq").json()

    assert body["total"] == 0
    assert body["products"] == []


def test_add_product(products_client):
    resp = products_client.add_product({"title": "Test product"})
    body = resp.json()

    assert resp.status_code == 201
    assert body["title"] == "Test product"
    assert "id" in body


def test_product_values_in_valid_range(products_client):
    products = products_client.list_products(limit=30).json()["products"]

    for p in products:
        assert p["price"] >= 0, f"id={p['id']} giá âm"
        assert 0 <= p["rating"] <= 5, f"id={p['id']} rating ngoài 0-5"
        assert p["stock"] >= 0, f"id={p['id']} tồn kho âm"