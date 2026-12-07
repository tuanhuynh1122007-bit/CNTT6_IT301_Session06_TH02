# Phân tích và thiết kế: sơ đồ ghế CGV

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| Tạo phòng (`make_hall`) | `rows`, `cols` (`int`, không nhận `bool`; `1 <= rows <= 26`, `1 <= cols <= 30`) | List 2D `rows` hàng × `cols` cột toàn `"."`, mỗi hàng là một `list` độc lập | Sai kiểu (`2.0`, `"5"`, `True`) hoặc ngoài khoảng -> `ValueError("Kích thước phòng không hợp lệ")` |
| Menu chính | Lựa chọn `"1"`–`"5"` (`str`, tự `strip()`) | Điều hướng tới chức năng tương ứng; chọn `"5"` -> `Chúc quý khách xem phim vui vẻ!` rồi thoát | Nhập ngoài `"1"`–`"5"` (`"9"`, `"x"`, rỗng) -> `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |
| `1. Xem sơ đồ ghế` | Không cần nhập thêm | In sơ đồ từng hàng `A..E`, dòng `======MÀN HÌNH=====` và `Còn trống <a>/<n> ghế` (mẫu đầu: `44/50`) | Không có bẫy nhập liệu; hàm `render`/`free_count` chỉ đọc ma trận hiện tại |
| `2. Đặt ghế` | Mã ghế (`str`, ví dụ `"C5"`, `"a1"`, hỗ trợ khoảng trắng thừa) | Đổi ô thành `"X"`, in `Đã đặt ghế <GHẾ>.` (chuẩn hóa chữ hoa) | Sai định dạng (`"5B"`, `"C"`, `"CC5"`) -> `Lỗi: Ghế không hợp lệ`; ngoài phòng (`"F1"`, `"Z99"`, `"A0"`) -> `Lỗi: Ghế ngoài phòng chiếu`; ghế đã có người (`"A1"`) -> `Lỗi: Ghế <GHẾ> đã có người đặt` |
| `3. Hủy ghế` | Mã ghế (`str`, ví dụ `"c5"`) | Đổi ô từ `"X"` về `"."`, in `Đã hủy ghế <GHẾ>.` | Sai định dạng / ngoài phòng tương tự mục 2; ghế đang trống (`"B2"`) -> `Lỗi: Ghế <GHẾ> chưa được đặt` |
| `4. Tìm ghế ngồi cùng nhau` | Số người `k` (`str` đổi thành `int`, `1 <= k <= 10`) | Nếu còn khối: `Gợi ý: <ghế đầu> đến <ghế cuối>` (mẫu đầu, `k=4` -> `Gợi ý: A5 đến A8`); nếu hết: `Không còn đủ ghế liền nhau` | Không phải số nguyên hoặc ngoài `1..10` (`"0"`, `"11"`, `"abc"`, `"-2"`) -> `Lỗi: Số người phải là số nguyên từ 1 đến 10` |

## 2. Luồng chương trình

```text
KHỞI TẠO hall = make_sample_hall()   # 5 hàng A..E x 10 ghế, đặt sẵn BOOKED

LẶP VÔ HẠN:
    HIỂN THỊ show_menu()
    ĐỌC choice = input().strip()     # Nếu EOFError -> THOÁT vòng lặp

    NẾU choice == "1":
        IN render(hall)
        free_seats, total_seats = free_count(hall)
        IN f"Còn trống {free_seats}/{total_seats} ghế"

    NẾU choice == "2":
        ĐỌC text
        THỬ: seat = book(hall, text) -> IN f"Đã đặt ghế {seat}."
        NẾU ValueError err -> IN f"Lỗi: {err}"

    NẾU choice == "3":
        ĐỌC text
        THỬ: seat = cancel(hall, text) -> IN f"Đã hủy ghế {seat}."
        NẾU ValueError err -> IN f"Lỗi: {err}"

    NẾU choice == "4":
        ĐỌC raw_count
        KIỂM TRA raw_count là chữ số ASCII và 1 <= int(raw_count) <= 10
            Sai -> IN "Lỗi: Số người phải là số nguyên từ 1 đến 10", QUAY LẠI menu
        GỌI block = find_block(hall, group_size)
            None -> IN "Không còn đủ ghế liền nhau"
            (start, end) -> IN f"Gợi ý: {start} đến {end}"

    NẾU choice == "5":
        IN "Chúc quý khách xem phim vui vẻ!"
        THOÁT vòng lặp

    CÒN LẠI:
        IN "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
```

**Luồng tìm khối ghế liền nhau (`find_block(hall, k)`):**
- Duyệt tuần tự từng hàng từ trên xuống (`A -> B -> ...`). Nếu `len(row) < k` thì bỏ qua hàng đó.
- Trên mỗi hàng, duyệt một lượt từ trái sang phải với bộ đếm `streak = 0`:
  - Gặp `"."`: tăng `streak += 1`; khi `streak == k`, trả về ngay cặp tên ghế `(đầu_khối, cuối_khối)`.
  - Gặp `"X"`: đặt lại `streak = 0`.
- Hết tất cả các hàng mà chưa đủ `k` thì trả về `None`.

## 3. Sơ đồ tham chiếu; kiểm chứng bằng is

### Trường hợp lỗi: `bug = [["."] * 3] * 2`

Toán tử `* 2` nhân bản tham chiếu của **cùng một** đối tượng `list` hàng:

```text
bug ──► [ ref_H , ref_H ]
            │       │
            └───┬───┘
                ▼
         ['.', '.', '.']   (cùng một list trong bộ nhớ)
```

Khi gán `bug[0][1] = "X"`, ô số 1 của đối tượng chung đổi thành `"X"`, kéo theo `bug[1][1]` cũng bị đổi (giống lỗi đặt `A3` làm cả `B3, C3, D3, E3` đều hiện `"X"`).

### Cách sửa đúng: `ok = [["."] * 3 for _ in range(2)]` (`make_hall(2, 3)`)

List comprehension chạy biểu thức `["."] * 3` ở mỗi vòng lặp nên cấp phát hai đối tượng `list` hàng độc lập (lưu ý `["."] * cols` an toàn cho phần tử vì chuỗi `"."` là bất biến `immutable`):

```text
ok ───► [ ref_H0 , ref_H1 ]
            │        │
            ▼        ▼
     ['.', '.', '.'] ['.', '.', '.']   (hai list riêng biệt)
```

### Kết quả kiểm chứng trực tiếp bằng Python (`is`)

- `bug = [["."] * 3] * 2`: `bug[0] is bug[1]` cho `True`; sau `bug[0][1] = "X"`, kết quả là `[['.', 'X', '.'], ['.', 'X', '.']]`.
- `ok = make_hall(2, 3)`: `ok[0] is ok[1]` cho `False`; sau `ok[0][1] = "X"`, kết quả là `[['.', 'X', '.'], ['.', '.', '.']]`.

## 4. Công thức chỉ số và Big-O

### Công thức đổi tên ghế sang chỉ số mảng 2 chiều (ví dụ `"C5"`)

Sau khi chuẩn hóa chuỗi đầu vào (`cleaned = text.strip().upper()`):
- Ký tự đầu là tên hàng `row_char` (`"A"`–`"Z"`), phần còn lại là số thứ tự ghế `col_str` (số nguyên dương tính từ `1`).
- Chỉ số hàng (tính từ `0`): `row_idx = ord(row_char) - 65` (vì `ord("A") = 65`).
  - Với `"C5"`: `row_idx = ord("C") - 65 = 67 - 65 = 2`.
- Chỉ số ghế trong hàng (tính từ `0`): `col_idx = int(col_str) - 1`.
  - Với `"C5"`: `col_idx = int("5") - 1 = 5 - 1 = 4`.
- Kết quả `parse_seat(hall, "C5") -> (2, 4)`, trỏ thẳng tới phần tử `hall[2][4]`.
- Đổi ngược từ chỉ số sang tên ghế chuẩn: `f"{chr(65 + row_idx)}{col_idx + 1}"`.

### Phân tích độ phức tạp theo số hàng R và số ghế mỗi hàng C

| Thao tác | Big-O theo R, C | Lý do |
|---|---|---|
| Đặt / hủy ghế (`book`, `cancel`) | `O(1)` | `parse_seat` tính thẳng `(row_idx, col_idx)` bằng phép trừ mã ASCII và chuyển số nguyên, rồi truy cập và cập nhật trực tiếp `hall[row_idx][col_idx]` qua chỉ số mảng trong thời gian hằng số. |
| Đếm ghế trống (`free_count`) | `O(R * C)` | Duyệt qua toàn bộ `R` hàng, mỗi hàng đếm `C` ô bằng `row.count(".")` và lấy `len(row)` để tính tổng số ghế trống và tổng số ghế. |
| Tìm khối `k` ghế liền nhau (`find_block`) | `O(R * C)` | Mỗi hàng được duyệt tối đa một lượt từ trái sang phải nhờ biến đếm `streak` (gặp `"."` cộng 1, gặp `"X"` về 0), tránh quay lui so sánh lại từng đoạn dài `k` (`O(R * C * k)`). Trường hợp xấu nhất (không đủ chỗ hoặc nằm cuối hàng cuối) duyệt đủ `R * C` ô. |
