from api.base_client import BaseClient

client = BaseClient()


def show(title, resp, extra=None):
    print(f"=== {title} ===")
    print("STATUS:", resp.status_code)
    try:
        body = resp.json()
    except ValueError:
        print("BODY (không phải JSON):", resp.text[:200])
        return
    if isinstance(body, dict):
        print("KEYS:", list(body.keys()))
        if resp.status_code >= 400:
            print("BODY:", body)
        if extra:
            extra(body)


def page_info(body):
    products = body.get("products", [])
    print("total/skip/limit:", body.get("total"), body.get("skip"), body.get("limit"))
    print("số sản phẩm:", len(products))
    print("id:", [p["id"] for p in products])
    if products:
        print("KEYS sản phẩm:", list(products[0].keys()))


show("Danh sách (limit=5)", client.get("/products", params={"limit": 5}), page_info)
show(
    "Trang 2 (limit=5, skip=5)",
    client.get("/products", params={"limit": 5, "skip": 5}),
    page_info,
)
show("Chi tiết sản phẩm id=1", client.get("/products/1"))
show("Chi tiết sản phẩm không tồn tại", client.get("/products/999999"))
show(
    "Tìm kiếm q=phone",
    client.get("/products/search", params={"q": "phone"}),
    lambda b: (
        print("total:", b.get("total")),
        print("title:", [p["title"] for p in b.get("products", [])][:5]),
    ),
)
show("Thêm sản phẩm", client.post("/products/add", json={"title": "Test product"}))