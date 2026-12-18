# Phân tích và thiết kế: đơn thuốc An Khang

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Tạo đơn | `phone` (`str`), `items` (`str`) | `Đã tạo đơn DTxxxx.` | - SĐT sai: `Lỗi: Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0`<br>- Dòng thuốc sai: `Lỗi: Dòng thuốc sai dạng: <phần sai>`<br>- Thuốc lặp (kể cả khác hoa/thường): `Lỗi: Thuốc lặp trong đơn: <MÃ>` |
| 2. Tra cứu (1. Danh sách đơn) | `phone` (`str`), chọn `1` | `Các đơn: DT0001, DT0003` | - SĐT sai: `Lỗi: Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0`<br>- Không có đơn / đã hủy hết: `Lỗi: Khách <số> chưa có đơn` |
| 2. Tra cứu (2. Thuốc mua nhiều nhất) | `phone` (`str`), chọn `2` | `Mua nhiều nhất: VITC (4)` | - SĐT sai / chưa có đơn: tương tự mục trên |
| 3. Hủy đơn | `order_id` (`str`) | `Đã hủy đơn của khách <số>.` | - Không có đơn / hủy lại: `Lỗi: Không có đơn <MÃ>` |
| 4. Thoát | Chọn `4` | `Đang lưu <n> đơn. Tạm biệt!` | - Menu chính sai: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.`<br>- Menu phụ sai: `Lựa chọn không hợp lệ.` |

## 2. Luồng chương trình

1. Khởi tạo sổ đơn mẫu `book = make_book()` (`orders`, `by_phone`, `next`).
2. Lặp vô hạn in menu chính và đọc lựa chọn:
   - `1`: đọc SĐT và danh sách thuốc -> gọi `add_order()`; nếu `ValueError`, in `Lỗi: <msg>`, không tăng `next`.
   - `2`: đọc SĐT và lựa chọn phụ (`1` hoặc `2`) -> gọi `orders_of()` hoặc `top_medicine()`; nếu `ValueError`, in `Lỗi: <msg>`.
   - `3`: đọc mã đơn -> gọi `cancel_order()`; xóa khỏi `orders` và `by_phone` (bỏ khóa SĐT nếu rỗng); nếu `ValueError`, in `Lỗi: <msg>`.
   - `4`: in số đơn đang lưu và thoát.
   - Khác: in thông báo lựa chọn không hợp lệ.

## 3. Hai dict sau từng thao tác

Sau `make_book()`:
- `orders`: `DT0001` (`0912345678`, `PARA x2, VITC x1`), `DT0002` (`0987654321`, `AMOX x1`), `DT0003` (`0912345678`, `VITC x3`), `next = 4`.
- `by_phone`: `0912345678 -> [DT0001, DT0003]`, `0987654321 -> [DT0002]`.

| Thao tác | orders | by_phone |
|---|---|---|
| Tra `0912345678` (1, 2) | Không đổi (`DT0001..DT0003`) | Không đổi |
| Tạo lỗi (`PARA x1, VITC x2, para x3`) | Không đổi, `next` vẫn `4` | Không đổi |
| Tạo lỗi (`AMOX 2`) | Không đổi, `next` vẫn `4` | Không đổi |
| Tạo hợp lệ (`0987 654 321`, `AMOX x2`) | Thêm `DT0004`, `next` thành `5` | `0987654321 -> [DT0002, DT0004]` |
| Tra `0900000000` (lỗi) | Không đổi | Không đổi |
| Hủy `dt0001` | Xóa `DT0001` | `0912345678 -> [DT0003]` |
| Hủy `DT0009` (lỗi) | Không đổi | Không đổi |
| Tra `0912345678` (1) | Không đổi | `0912345678 -> [DT0003]` |

## 4. Thời điểm tạo mã đơn; Big-O tra theo khách

- **Vì sao tạo mã đơn sau khi kiểm tra xong dữ liệu:** Nếu tăng `book["next"]` trước khi validate SĐT hoặc dòng thuốc, các đơn lỗi sẽ làm mã đơn bị nhảy cóc (vi phạm tính liên tục ở Bẫy 3).
- **Big-O tra đơn theo khách:**
  - Dùng `by_phone` (`dict` -> `list`): **$O(1)$** trung bình để lấy danh sách mã đơn của khách (không duyệt toàn bộ `orders`).
  - Duyệt `list` toàn bộ đơn: **$O(N)$** với $N$ là tổng số đơn của toàn chuỗi nhà thuốc (với $N = 30.000$ và $3.000$ lần tra, chi phí tăng tuyến tính theo quy mô chuỗi).