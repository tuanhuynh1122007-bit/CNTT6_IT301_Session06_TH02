"""Chương trình menu dòng lệnh sơ đồ ghế CGV. Chạy: python main.py"""
from ghe_cgv import make_sample_hall, render, book, cancel, free_count, find_block


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== CGV VINCOM BÀ TRIỆU - PHÒNG 3 =====")
    print("1. Xem sơ đồ ghế")
    print("2. Đặt ghế")
    print("3. Hủy ghế")
    print("4. Tìm ghế ngồi cùng nhau")
    print("5. Thoát")


def _run_seat_action(hall, action_fn, prompt, success_prefix):
    """Đọc mã ghế, thực hiện đặt hoặc hủy và in kết quả hoặc thông báo lỗi."""
    seat_input = input(prompt)
    try:
        seat_name = action_fn(hall, seat_input)
        print(f"{success_prefix} {seat_name}.")
    except ValueError as err:
        print(f"Lỗi: {err}")


def _handle_find_block(hall):
    """Đọc số người k (1-10) và gợi ý khối k ghế trống liền nhau đầu tiên."""
    raw_count = input("Số người: ").strip()
    if not (raw_count.isascii() and raw_count.isdigit()):
        print("Lỗi: Số người phải là số nguyên từ 1 đến 10")
        return
    group_size = int(raw_count)
    if not 1 <= group_size <= 10:
        print("Lỗi: Số người phải là số nguyên từ 1 đến 10")
        return

    block = find_block(hall, group_size)
    if block is None:
        print("Không còn đủ ghế liền nhau")
    else:
        start_seat, end_seat = block
        print(f"Gợi ý: {start_seat} đến {end_seat}")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    hall = make_sample_hall()
    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-5): ").strip()
        except EOFError:
            break

        if choice == "1":
            print(render(hall))
            free_seats, total_seats = free_count(hall)
            print(f"Còn trống {free_seats}/{total_seats} ghế")
        elif choice == "2":
            _run_seat_action(hall, book, "Ghế (ví dụ C5): ", "Đã đặt ghế")
        elif choice == "3":
            _run_seat_action(hall, cancel, "Ghế cần hủy (ví dụ C5): ", "Đã hủy ghế")
        elif choice == "4":
            _handle_find_block(hall)
        elif choice == "5":
            print("Chúc quý khách xem phim vui vẻ!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()
