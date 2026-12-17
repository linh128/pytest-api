"""Làm việc trực tiếp với DB của demo_app để setup và cleanup dữ liệu test.

Quy tắc an toàn:
- Luôn dùng tham số (?), không ghép chuỗi SQL.
- Chỉ xóa dòng có tên bắt đầu bằng TEST_PREFIX, không bao giờ DELETE không có WHERE.
- Hàm ghi tự commit ngay, để không giữ khóa ghi làm server chờ.
"""

TEST_PREFIX = "QA-"

# So khớp tiền tố bằng substr thay vì LIKE: LIKE trong SQLite không phân biệt hoa thường
# và coi "_", "%" là ký tự đại diện, dễ khớp nhầm dữ liệu không phải của test
_PREFIX_WHERE = "substr(name, 1, ?) = ?"


def _row_to_dict(row):
    return {"id": row[0], "name": row[1], "price": row[2]}


def _check_prefix(prefix):
    if not prefix.startswith(TEST_PREFIX):
        raise ValueError(f"Chỉ được thao tác trên dữ liệu test có tiền tố {TEST_PREFIX!r}")


def insert_product(conn, name, price):
    cur = conn.execute(
        "INSERT INTO products (name, price) VALUES (?, ?)", (name, price)
    )
    conn.commit()
    return cur.lastrowid


def find_product_by_id(conn, product_id):
    row = conn.execute(
        "SELECT id, name, price FROM products WHERE id = ?", (product_id,)
    ).fetchone()
    return _row_to_dict(row) if row else None


def find_products_by_prefix(conn, prefix=TEST_PREFIX):
    rows = conn.execute(
        f"SELECT id, name, price FROM products WHERE {_PREFIX_WHERE} ORDER BY id",
        (len(prefix), prefix),
    ).fetchall()
    return [_row_to_dict(row) for row in rows]


def count_products_by_prefix(conn, prefix=TEST_PREFIX):
    return conn.execute(
        f"SELECT COUNT(*) FROM products WHERE {_PREFIX_WHERE}",
        (len(prefix), prefix),
    ).fetchone()[0]


def delete_product_by_id(conn, product_id):
    cur = conn.execute(
        f"DELETE FROM products WHERE id = ? AND {_PREFIX_WHERE}",
        (product_id, len(TEST_PREFIX), TEST_PREFIX),
    )
    conn.commit()
    return cur.rowcount


def delete_products_by_prefix(conn, prefix=TEST_PREFIX):
    _check_prefix(prefix)
    cur = conn.execute(
        f"DELETE FROM products WHERE {_PREFIX_WHERE}", (len(prefix), prefix)
    )
    conn.commit()
    return cur.rowcount
