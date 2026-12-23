"""Chương trình menu dòng lệnh lịch hẹn khám Vinmec. Chạy: python main.py"""
from lich_hen import make_schedule, switch, benchmark


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== VINMEC - LỊCH HẸN KHÁM =====")
    print("1. Xem lịch hẹn")
    print("2. Thêm lịch hẹn")
    print("3. Gọi bệnh nhân tiếp theo")
    print("4. Chọn giải pháp")
    print("5. Đo so sánh hai giải pháp")
    print("6. Thoát")


def main():
    """Vòng lặp menu; bắt đầu với giải pháp 2; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    schedule = make_schedule()
    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-6): ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nTạm biệt!")
            break

        if choice == "1":
            items = schedule.snapshot()
            if not items:
                print("Không còn lịch hẹn")
            else:
                for index, (time_text, code) in enumerate(items, start=1):
                    print(f"{index}. {time_text} | {code}")
        elif choice == "2":
            code = input("Mã hẹn: ")
            time_text = input("Giờ khám (HH:MM): ")
            try:
                position = schedule.add(code, time_text)
                print(f"Đã thêm, đứng thứ {position} trong lịch")
            except ValueError as error:
                print(f"Lỗi: {error}")
        elif choice == "3":
            try:
                time_text, code = schedule.pop_next()
                print(f"Mời bệnh nhân {code} (hẹn {time_text})")
            except ValueError as error:
                print(f"Lỗi: {error}")
        elif choice == "4":
            which = input("Chọn giải pháp (1 hoặc 2): ").strip()
            try:
                schedule = switch(schedule, which)
                print(f"Đang dùng giải pháp {which}")
            except ValueError as error:
                print(f"Lỗi: {error}")
        elif choice == "5":
            print("n | giải pháp 1 (ms) | giải pháp 2 (ms)")
            for n_val, v1_ms, v2_ms in benchmark():
                print(f"{n_val} | {v1_ms:.2f} | {v2_ms:.2f}")
        elif choice == "6":
            print("Tạm biệt!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.")


if __name__ == "__main__":
    main()
