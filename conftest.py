import pytest
import warnings
import requests
import os
import socket
import sqlite3
import subprocess
import sys
from contextlib import closing
from pathlib import Path

from api.auth_client import AuthClient
from api.booker_client import BookerClient
from api.demo_client import DemoClient
from api.products_client import ProductsClient
from config.config import (
    BOOKER_PASSWORD,
    BOOKER_USERNAME,
    TEST_PASSWORD,
    TEST_USERNAME,
)
from utils import db
from utils.data_factory import build_booking, build_product
from utils.waiter import wait_until

DEMO_APP = Path(__file__).resolve().parent / "demo_app" / "app.py"
# Nơi demo_server ghi lại đường dẫn DB, để fixture kiểm tra cuối phiên biết có DB nào cần soát
DEMO_DB_PATH_KEY = pytest.StashKey[str]()


@pytest.fixture
def auth_client():
    return AuthClient()


@pytest.fixture(scope="session")
def token():
    resp = AuthClient().login(TEST_USERNAME, TEST_PASSWORD)
    assert resp.status_code == 200, f"Không đăng nhập được: {resp.status_code}"
    return resp.json()["accessToken"]


@pytest.fixture
def products_client():
    return ProductsClient()

@pytest.fixture
def booker_client():
    return BookerClient()


@pytest.fixture(scope="session")
def booker_token():
    resp = BookerClient().create_token(BOOKER_USERNAME, BOOKER_PASSWORD)
    assert resp.status_code == 200, f"Không lấy được token: {resp.status_code}"
    return resp.json()["token"]


@pytest.fixture
def cleanup_ids(booker_client, booker_token):
    """Danh sách id cần dọn. Sau khi test xong, xóa hết, kể cả khi test fail."""
    ids = []
    yield ids
    for booking_id in ids:
        try:
            booker_client.delete_booking(booking_id, booker_token)
        except requests.exceptions.RequestException as exc:
            warnings.warn(f"Không dọn được booking {booking_id}: {exc!r}"[:200])


@pytest.fixture
def booking_factory(booker_client, cleanup_ids):
    """Trả về hàm tạo booking; mỗi booking tạo ra được đăng ký để tự xóa."""

    def create(**overrides):
        data = build_booking(**overrides)
        resp = booker_client.create_booking(data)
        assert resp.status_code == 200, f"Không tạo được booking: {resp.status_code}"
        booking_id = resp.json()["bookingid"]
        cleanup_ids.append(booking_id)
        return {"id": booking_id, "data": data}

    return create


@pytest.fixture
def booking(booking_factory):
    """Một booking có sẵn cho test: tạo trước, tự xóa sau."""
    return booking_factory()


# ---------- Test data qua DB (demo_app + SQLite) ----------


def _free_port():
    # Bind cổng 0 để hệ điều hành cấp một cổng đang trống, tránh đụng cổng cố định
    # khi máy dev hoặc CI đã có tiến trình khác chiếm
    with closing(socket.socket(socket.AF_INET, socket.SOCK_STREAM)) as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def _stop_process(proc):
    # terminate() chạy được trên cả Windows (TerminateProcess) và Linux (SIGTERM);
    # quá hạn mà chưa thoát thì kill() cho chắc, tránh process mồ côi giữ cổng
    if proc.poll() is not None:
        return
    proc.terminate()
    try:
        proc.wait(timeout=5)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.wait(timeout=5)


@pytest.fixture(scope="session")
def demo_server(request, tmp_path_factory):
    """Chạy demo_app trong process riêng với file DB tạm, dùng chung cho cả phiên test."""
    tmp_dir = tmp_path_factory.mktemp("demo_app")
    db_path = str(tmp_dir / "demo.db")
    log_path = tmp_dir / "server.log"
    port = _free_port()
    base_url = f"http://127.0.0.1:{port}"

    # Ghi log ra file thay vì PIPE: không ai đọc PIPE thì bộ đệm đầy và server bị treo
    log_file = open(log_path, "wb")
    proc = subprocess.Popen(
        [sys.executable, str(DEMO_APP), "--port", str(port)],
        env={**os.environ, "DEMO_DB_PATH": db_path},
        stdout=log_file,
        stderr=subprocess.STDOUT,
    )
    request.config.stash[DEMO_DB_PATH_KEY] = db_path

    def server_ready():
        if proc.poll() is not None:
            log = log_path.read_text(encoding="utf-8", errors="replace")
            raise RuntimeError(f"demo_app đã thoát (mã {proc.returncode}):\n{log[-2000:]}")
        # id 0 không bao giờ tồn tại, nhận được 404 nghĩa là server đã nhận request
        return requests.get(f"{base_url}/products/0", timeout=2).status_code == 404

    try:
        wait_until(
            server_ready,
            timeout=15,
            interval=0.2,
            message="demo_app chưa sẵn sàng",
            ignore_exceptions=(
                requests.exceptions.ConnectionError,
                requests.exceptions.Timeout,
            ),
        )
        yield {"base_url": base_url, "db_path": db_path}
    finally:
        _stop_process(proc)
        log_file.close()


@pytest.fixture
def demo_client(demo_server):
    return DemoClient(demo_server["base_url"])


@pytest.fixture
def db_conn(demo_server):
    """Kết nối thẳng tới đúng file DB mà demo_server đang dùng."""
    with closing(sqlite3.connect(demo_server["db_path"])) as conn:
        yield conn


def _delete_rows(conn, product_ids):
    # Teardown không assert: lỗi ở đây chỉ cảnh báo, để không che kết quả thật của test.
    # Dòng nào còn sót sẽ được fixture kiểm tra cuối phiên dọn nốt
    for product_id in product_ids:
        try:
            db.delete_product_by_id(conn, product_id)
        except sqlite3.Error as exc:
            warnings.warn(f"Không xóa được product {product_id} trong DB: {exc!r}"[:200])


@pytest.fixture
def db_product_factory(db_conn):
    """Trả về hàm INSERT sản phẩm thẳng vào DB; mọi dòng tạo ra được xóa sau test."""
    created_ids = []

    def create(**overrides):
        data = build_product(**overrides)
        product_id = db.insert_product(db_conn, data["name"], data["price"])
        created_ids.append(product_id)
        return {"id": product_id, "data": data}

    yield create
    _delete_rows(db_conn, created_ids)


@pytest.fixture
def track_product_id(db_conn):
    """Trả về hàm đăng ký id của sản phẩm tạo qua API; sau test xóa thẳng trong DB."""
    tracked_ids = []

    def track(product_id):
        tracked_ids.append(product_id)
        return product_id

    yield track
    _delete_rows(db_conn, tracked_ids)


@pytest.fixture(scope="session", autouse=True)
def demo_db_leftover_check(request):
    """Cuối phiên, soát DB của demo_app: còn dòng QA- nào thì xóa nốt và cảnh báo."""
    yield
    # Phiên không dùng demo_server thì không có DB nào để soát
    db_path = request.config.stash.get(DEMO_DB_PATH_KEY, None)
    if db_path is None:
        return
    try:
        with closing(sqlite3.connect(db_path)) as conn:
            leftover = db.count_products_by_prefix(conn)
            if leftover:
                db.delete_products_by_prefix(conn)
                warnings.warn(
                    f"Còn sót {leftover} dòng dữ liệu test {db.TEST_PREFIX!r} trong DB, đã xóa nốt"
                )
    except sqlite3.Error as exc:
        warnings.warn(f"Không soát được dữ liệu test còn sót trong DB: {exc!r}"[:200])
