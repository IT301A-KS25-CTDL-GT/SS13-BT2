"""Gom đơn thuốc theo khách cho Nhà thuốc An Khang: tạo đơn, tra đơn của khách, thuốc mua nhiều nhất, hủy đơn."""


def make_book():
    """Có sẵn. Sổ đơn mẫu: 3 đơn của 2 khách."""
    book = {"orders": {}, "by_phone": {}, "next": 1}
    for phone, items in (("0912345678", "PARA x2, VITC x1"), ("0987654321", "AMOX x1"), ("0912345678", "VITC x3")):
        add_order(book, phone, items)
    return book


def _normalize_phone(phone_text):
    if not isinstance(phone_text, str):
        raise ValueError("Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0")
    phone = phone_text.replace(" ", "")
    if len(phone) != 10 or not phone.isdigit() or not phone.startswith("0"):
        raise ValueError("Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0")
    return phone


def parse_items(text):
    """List (mã thuốc, số lượng) từ chuỗi kiểu "PARA x2, VITC x1"."""
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Dòng thuốc sai dạng: ")

    raw_parts = text.split(",")
    items = []
    seen = set()

    for raw in raw_parts:
        part = raw.strip()
        parts = part.split(" ")
        # Bắt buộc đúng dạng "<MÃ> x<SỐ>" (không dư/thiếu khoảng trắng)
        if len(parts) != 2:
            raise ValueError(f"Dòng thuốc sai dạng: {part}")
        code_raw, qty_part = parts[0], parts[1]
        if len(qty_part) < 2 or qty_part[0].lower() != "x":
            raise ValueError(f"Dòng thuốc sai dạng: {part}")

        code = code_raw.upper()
        if not (2 <= len(code) <= 8) or not code.isalnum():
            raise ValueError(f"Dòng thuốc sai dạng: {part}")

        qty_str = qty_part[1:]
        if not qty_str.isdigit():
            raise ValueError(f"Dòng thuốc sai dạng: {part}")
        qty = int(qty_str)
        if not (1 <= qty <= 10):
            raise ValueError(f"Dòng thuốc sai dạng: {part}")

        if code in seen:
            raise ValueError(f"Thuốc lặp trong đơn: {code}")
        seen.add(code)
        items.append((code, qty))

    return items


def add_order(book, phone_text, items_text):
    """Tạo đơn mới; trả mã đơn DTxxxx."""
    phone = _normalize_phone(phone_text)
    items = parse_items(items_text)

    order_id = f"DT{book['next']:04d}"
    book["next"] += 1
    book["orders"][order_id] = {"phone": phone, "items": items}
    book["by_phone"].setdefault(phone, []).append(order_id)
    return order_id


def orders_of(book, phone_text):
    """List mã đơn của khách theo thứ tự tạo."""
    phone = _normalize_phone(phone_text)
    order_ids = book["by_phone"].get(phone)
    if not order_ids:
        raise ValueError(f"Khách {phone} chưa có đơn")
    return list(order_ids)


def top_medicine(book, phone_text):
    """(mã thuốc, tổng số lượng) khách mua nhiều nhất; bằng nhau thì thuốc xuất hiện trước."""
    order_ids = orders_of(book, phone_text)
    totals = {}
    order_first = []

    for oid in order_ids:
        order = book["orders"].get(oid)
        if not order:
            continue
        for code, qty in order["items"]:
            if code not in totals:
                totals[code] = 0
                order_first.append(code)
            totals[code] += qty

    best_code = order_first[0]
    best_qty = totals[best_code]
    for code in order_first[1:]:
        if totals[code] > best_qty:
            best_code = code
            best_qty = totals[code]
    return (best_code, best_qty)


def cancel_order(book, order_text):
    """Hủy đơn; trả số điện thoại của đơn."""
    order_id = (order_text or "").strip().upper()
    order = book["orders"].pop(order_id, None)
    if order is None:
        raise ValueError(f"Không có đơn {order_id}")

    phone = order["phone"]
    phone_orders = book["by_phone"].get(phone)
    if phone_orders is not None:
        if order_id in phone_orders:
            phone_orders.remove(order_id)
        if not phone_orders:
            del book["by_phone"][phone]
    return phone