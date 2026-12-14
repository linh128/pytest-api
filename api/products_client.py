from api.base_client import BaseClient


class ProductsClient(BaseClient):
    def list_products(self, limit=None, skip=None):
        params = {}
        if limit is not None:
            params["limit"] = limit
        if skip is not None:
            params["skip"] = skip
        return self.get("/products", params=params)

    def get_product(self, product_id):
        return self.get(f"/products/{product_id}")

    def search(self, query):
        return self.get("/products/search", params={"q": query})

    def add_product(self, data):
        return self.post("/products/add", json=data)

    def update_product(self, product_id, data):
        return self.put(f"/products/{product_id}", json=data)

    def delete_product(self, product_id):
        return self.delete(f"/products/{product_id}")