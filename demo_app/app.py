"""API demo nhỏ lưu sản phẩm vào SQLite, dùng để minh họa setup/cleanup dữ liệu test qua DB.

Chạy: DEMO_DB_PATH=<file.db> python demo_app/app.py --port <port>
"""

import argparse
import os
import sqlite3
import sys
from contextlib import closing

from flask import Flask, jsonify, request

app = Flask(__name__)


def get_conn():
    # Mỗi request mở kết nối riêng: kết nối sqlite3 không dùng chung được giữa các thread,
    # mà dev server của Flask xử lý mỗi request trên một thread khác nhau
    conn = sqlite3.connect(app.config["DB_PATH"])
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    # closing() để đóng kết nối; "with conn" chỉ commit/rollback chứ không đóng
    with closing(get_conn()) as conn, conn:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS products ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT, "
            "name TEXT NOT NULL, "
            "price REAL NOT NULL)"
        )


def to_dict(row):
    return {"id": row["id"], "name": row["name"], "price": row["price"]}


@app.post("/products")
def create_product():
    data = request.get_json(silent=True) or {}
    name = data.get("name")
    price = data.get("price")
    # bool là lớp con của int trong Python, phải loại riêng để True không thành giá 1
    if not isinstance(name, str) or not name.strip():
        return jsonify(message="name là bắt buộc"), 400
    if isinstance(price, bool) or not isinstance(price, (int, float)):
        return jsonify(message="price phải là số"), 400

    with closing(get_conn()) as conn, conn:
        cur = conn.execute(
            "INSERT INTO products (name, price) VALUES (?, ?)", (name, price)
        )
        product_id = cur.lastrowid
    return jsonify(id=product_id, name=name, price=float(price)), 201


@app.get("/products/<int:product_id>")
def get_product(product_id):
    with closing(get_conn()) as conn:
        row = conn.execute(
            "SELECT id, name, price FROM products WHERE id = ?", (product_id,)
        ).fetchone()
    if row is None:
        return jsonify(message="Không tìm thấy sản phẩm"), 404
    return jsonify(to_dict(row))


@app.delete("/products/<int:product_id>")
def delete_product(product_id):
    with closing(get_conn()) as conn, conn:
        cur = conn.execute("DELETE FROM products WHERE id = ?", (product_id,))
    if cur.rowcount == 0:
        return jsonify(message="Không tìm thấy sản phẩm"), 404
    return "", 204


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, required=True)
    args = parser.parse_args()

    db_path = os.environ.get("DEMO_DB_PATH")
    if not db_path:
        sys.exit("Thiếu biến môi trường DEMO_DB_PATH")
    app.config["DB_PATH"] = db_path
    init_db()

    # Tắt reloader: reloader sinh thêm một process con, khi test terminate process cha
    # thì process con vẫn sống và giữ cổng
    app.run(host="127.0.0.1", port=args.port, debug=False, use_reloader=False)


if __name__ == "__main__":
    main()
