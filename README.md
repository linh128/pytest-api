![API Tests](https://github.com/linh128/pytest-api/actions/workflows/api-tests.yml/badge.svg)

# API Automation Tests + CI

Bộ test API cho [DummyJSON](https://dummyjson.com) và
[Restful-booker](https://restful-booker.herokuapp.com), gồm kiểm tra
**auth**, **schema**, **business logic**, **test data (setup/cleanup)** và
xử lý **flaky/async**. Test chạy tự động trên GitHub Actions và xuất report HTML.

## Công nghệ
- Python 3.13, pytest, requests, jsonschema, pytest-html
- GitHub Actions (CI)

## Cấu trúc thư mục
```
├── .github/workflows/  # Workflow CI (api-tests.yml)
├── api/                # API client: gom việc gọi HTTP
│   ├── base_client.py      # Ghép URL, timeout
│   ├── auth_client.py      # DummyJSON: đăng nhập, /auth/me
│   ├── products_client.py  # DummyJSON: sản phẩm
│   ├── booker_client.py    # Restful-booker: booking, token, retry lỗi mạng
│   └── demo_client.py      # demo_app: sản phẩm lưu trong SQLite
├── config/             # URL, timeout, tài khoản demo công khai
├── schemas/            # JSON schema để kiểm tra cấu trúc response
├── tests/              # Test case
├── utils/
│   ├── schema_validator.py # Kiểm tra schema
│   ├── data_factory.py     # Tạo dữ liệu test không trùng (QA-<uuid>)
│   ├── db.py               # Đọc/ghi/xóa thẳng trong SQLite (chỉ dữ liệu QA-)
│   └── waiter.py           # wait_until: chờ điều kiện bất đồng bộ
├── demo_app/           # API Flask nhỏ lưu vào SQLite, dùng cho test data qua DB
├── demos/              # Demo flaky: sleep cứng vs wait_until (không chạy mặc định)
├── conftest.py         # Fixture dùng chung (client, token, tạo/dọn dữ liệu)
└── pytest.ini
```

## Thiết kế
- **Client tách khỏi test**: client lo việc gọi API và trả về response,
  test lo việc assert (cùng tinh thần POM bên UI).
- **BaseClient** gom ghép URL và timeout một chỗ, các client con truyền thêm
  `json`, `headers`, `params` qua `**kwargs`.
- **Schema validation**: cấu trúc response khai báo trong `schemas/*.json`,
  kiểm tra bằng `jsonschema`.
- **Fixture `token`** (scope session) đăng nhập một lần, cả phiên test dùng lại.

## Test data: setup và cleanup
- `booking_factory` tạo booking với tên duy nhất (`QA-xxxxxxxx`), ghi lại id.
- `cleanup_ids` dùng `yield`: phần sau `yield` **luôn chạy**, kể cả khi test fail,
  nên dữ liệu test được xóa trên server.
- Test kiểm tra theo kiểu ghi rồi đọc lại (create → GET để xác nhận đã lưu).

## Test data qua DB
Hai API công khai ở trên không cho truy cập DB, nên repo có `demo_app/` (Flask + SQLite)
để minh họa mô hình **setup qua DB → test qua API → cleanup qua DB**:
- `demo_server` (scope session) chạy `demo_app` ở process riêng, trên cổng trống,
  với file DB tạm; hết phiên thì tắt server.
- **Setup**: `db_product_factory` INSERT thẳng vào DB dòng có tên `QA-xxxxxxxx`.
- **Test**: gọi API rồi đối chiếu với DB (`tests/test_db_cleanup.py`): dữ liệu seed vào DB
  đọc được qua API, POST qua API thì DB có dòng đó, DELETE qua API thì DB mất dòng đó.
- **Cleanup**: phần sau `yield` xóa thẳng trong DB các dòng đã tạo (cả dòng tạo qua API,
  đăng ký bằng `track_product_id`), kể cả khi test fail. Cuối phiên, một fixture
  autouse soát lại: còn dòng `QA-` nào thì xóa nốt và cảnh báo.
- SQL luôn dùng tham số `?`; chỉ xóa dòng có tên bắt đầu bằng `QA-`, không có câu xóa
  nào thiếu `WHERE`.

Chạy riêng nhóm này: `pytest tests/test_db_cleanup.py` (cần Flask trong `requirements.txt`).

## Flaky và bất đồng bộ
- Dùng `wait_until(condition, timeout, interval)` (polling) thay cho `sleep` cứng.
  Demo trong `demos/test_flaky_demo.py`: `sleep` cứng fail 4/10 lần chạy,
  `wait_until` fail 0/10.
- `BookerClient` tự thử lại **chỉ với lỗi kết nối** (`ConnectionError`),
  tối đa 2 lần. Không thử lại lỗi khác để không che lỗi thật.
  Có unit test riêng cho cơ chế này (`tests/test_booker_retry.py`).
- Không dùng `pytest-rerunfailures` vì nó che mất test fail thật.

## Phạm vi test
| Nhóm | Nội dung |
|---|---|
| Auth | Đăng nhập đúng/sai, `/auth/me` có token, không token, token sai |
| Schema | Response thành công và response lỗi |
| Business logic | Phân trang, tìm kiếm, id không tồn tại (404), thêm sản phẩm (201), giá trị trong khoảng hợp lệ |
| Booking (Restful-booker) | Tạo và lưu thật, sửa có token, sửa không token (403), xóa (rồi GET 404) |
| Tiện ích | `wait_until` và cơ chế retry (unit test, không gọi mạng) |

## Lỗi đã biết của API
- DummyJSON `GET /auth/me` với token sai trả **500** thay vì **401**. Test
  `test_get_me_invalid_token` đánh dấu `xfail(strict=True)`: khi server sửa lỗi,
  test sẽ báo đỏ để gỡ dấu xfail.
- DummyJSON **không lưu thật** thao tác thêm/sửa/xóa (chỉ mô phỏng response),
  nên phần kiểm tra dữ liệu được lưu dùng Restful-booker.

## Cách chạy
```bash
python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt
pytest
```
Kết quả mong đợi: `34 passed, 1 xfailed`.

Xuất report HTML:
```bash
pytest --html=report.html --self-contained-html
```
Chạy demo flaky (không nằm trong lần chạy mặc định):
```bash
pytest demos/test_flaky_demo.py
```

## CI (GitHub Actions)
Workflow `.github/workflows/api-tests.yml` chạy khi push và pull request vào `main`:
cài Python, cài thư viện, chạy pytest, rồi upload `report.html` làm artifact
**kể cả khi test fail** (`if: always()`). Tải report ở tab Actions, mục Artifacts
của lần chạy tương ứng.
