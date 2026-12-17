from api.base_client import BaseClient


class DemoClient(BaseClient):
    # Không có URL mặc định: demo_app chạy trên cổng chọn ngẫu nhiên lúc test
    def __init__(self, base_url):
        super().__init__(base_url)

    def create_product(self, data):
        return self.post("/products", json=data)

    def get_product(self, product_id):
        return self.get(f"/products/{product_id}")

    def delete_product(self, product_id):
        return self.delete(f"/products/{product_id}")
