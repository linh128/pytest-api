![API Tests](https://github.com/linh128/pytest-api/actions/workflows/api-tests.yml/badge.svg)

# API Automation Tests (pytest + requests)

Bộ test API cho [DummyJSON](https://dummyjson.com), gồm kiểm tra
**auth**, **schema** và **business logic**.

## Công nghệ
- Python 3.13, pytest, requests, jsonschema

## Cấu trúc thư mục
```
├── api/            # API client: gom việc gọi HTTP (BaseClient, AuthClient, ProductsClient)
├── config/         # URL, timeout, tài khoản demo công khai
├── schemas/        # JSON schema để kiểm tra cấu trúc response
├── tests/          # Test case
├── utils/          # Hàm hỗ trợ (kiểm tra schema)
├── conftest.py     # Fixture dùng chung (client, token)
└── pytest.ini
```

## Thiết kế
- **Client tách khỏi test**: client lo việc gọi API và trả về response,
  test lo việc assert (cùng tinh thần POM bên UI).
- **BaseClient** gom ghép URL và timeout một chỗ, các client con truyền thêm
  `json`, `headers`, `params` qua `**kwargs`.
- **Schema validation**: cấu trúc response khai báo trong `schemas/*.json`,
  kiểm tra bằng `jsonschema`.
- **Fixture `token`** đăng nhập sẵn để các test cần xác thực dùng lại.

## Phạm vi test
| Nhóm | Nội dung |
|---|---|
| Auth | Đăng nhập đúng/sai, `/auth/me` có token, không token, token sai |
| Schema | Response thành công và response lỗi |
| Business logic | Phân trang, tìm kiếm, id không tồn tại (404), thêm sản phẩm (201), giá trị trong khoảng hợp lệ |

## Lỗi đã biết của API
`GET /auth/me` với token sai trả **500** thay vì **401**. Test
`test_get_me_invalid_token` đánh dấu `xfail(strict=True)`: khi server sửa lỗi,
test sẽ báo đỏ để gỡ dấu xfail.

## Cách chạy
```bash
python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt
pytest
```
Kết quả mong đợi: `19 passed, 1 xfailed`.
