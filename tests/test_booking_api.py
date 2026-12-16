from utils.data_factory import build_booking


def test_create_booking_is_persisted(booker_client, cleanup_ids):
    data = build_booking()

    resp = booker_client.create_booking(data)
    body = resp.json()
    cleanup_ids.append(body["bookingid"])  # đăng ký dọn ngay, trước mọi assert

    assert resp.status_code == 200
    assert body["booking"]["firstname"] == data["firstname"]

    # đọc lại để chắc chắn dữ liệu thật sự đã được lưu
    saved = booker_client.get_booking(body["bookingid"])
    assert saved.status_code == 200, f"GET trả {saved.status_code}: {saved.text[:200]}"
    assert saved.json() == data


def test_update_booking_with_token(booker_client, booker_token, booking):
    new_data = {**booking["data"], "firstname": booking["data"]["firstname"] + "-edit"}

    resp = booker_client.update_booking(booking["id"], new_data, booker_token)

    assert resp.status_code == 200
    saved = booker_client.get_booking(booking["id"])
    assert saved.status_code == 200, f"GET trả {saved.status_code}: {saved.text[:200]}"
    assert saved.json()["firstname"] == new_data["firstname"]


def test_update_booking_without_token_is_forbidden(booker_client, booking):
    new_data = {**booking["data"], "firstname": "hacker"}

    resp = booker_client.update_booking(booking["id"], new_data, token=None)

    assert resp.status_code == 403
    # chặn rồi thì dữ liệu cũng phải còn nguyên
    saved = booker_client.get_booking(booking["id"])
    assert saved.status_code == 200, f"GET trả {saved.status_code}: {saved.text[:200]}"
    assert saved.json()["firstname"] == booking["data"]["firstname"]



def test_delete_booking(booker_client, booker_token, booking):
    resp = booker_client.delete_booking(booking["id"], booker_token)

    assert resp.status_code == 201  # API này trả 201 khi xóa thành công
    assert booker_client.get_booking(booking["id"]).status_code == 404