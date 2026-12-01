from quet_the import (
    MSG_BAD_CARD, MSG_BAD_K, MSG_BAD_TIME, MSG_EMPTY,
    add_log, benchmark, busiest_hour, count_card, format_time, latest_logs,
    make_logs, normalize_card, parse_positive_int, parse_time,
)

MAIN_MENU = """===== VIETTEL TOWER - NHẬT KÝ QUẸT THẺ =====
1. Xem các lượt quẹt gần nhất
2. Ghi lượt quẹt mới
3. Tra cứu
4. Đo hiệu năng
5. Thoát"""
BAD_SUB = "Lựa chọn không hợp lệ."
BAD_MAIN = "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."


def show_latest(logs):
    k = parse_positive_int(input("Số lượt cần xem: "))
    if k is None:
        print(MSG_BAD_K)
        return
    if not logs:
        print(MSG_EMPTY)
        return
    for index, (card, minutes) in enumerate(latest_logs(logs, k), start=1):
        print(f"{index}. {format_time(minutes)} | {card}")


def record_swipe(logs):
    card = normalize_card(input("Mã thẻ: "))
    if card is None:
        print(MSG_BAD_CARD)
        return
    minutes = parse_time(input("Giờ quẹt (HH:MM): "))
    if minutes is None:
        print(MSG_BAD_TIME)
        return
    error = add_log(logs, card, minutes)
    print(error if error else f"Đã ghi: {format_time(minutes)} | {card}")


def look_up(logs):
    print("1. Số lượt của một thẻ  2. Giờ đông nhất")
    choice = input("Chọn tra cứu: ").strip()
    if choice == "1":
        card = normalize_card(input("Mã thẻ: "))
        if card is None:
            print(MSG_BAD_CARD)
        else:
            print(f"Thẻ {card} quẹt {count_card(logs, card)} lượt.")
    elif choice == "2":
        result = busiest_hour(logs)
        if result is None:
            print(MSG_EMPTY)
        else:
            hour, count = result
            print(f"Giờ đông nhất: {hour:02d}:00-{hour:02d}:59 với {count} lượt.")
    else:
        print(BAD_SUB)


def show_benchmark(logs):
    print("Đang đo, vui lòng chờ...")
    rows = benchmark()
    print("n | đếm lượt một thẻ (ms) | giờ đông nhất (ms)")
    previous = None
    for n, count_ms, busy_ms in rows:
        if previous is None:
            print(f"{n} | {count_ms:.2f} | {busy_ms:.2f}")
        else:
            print(f"{n} | {count_ms:.2f} (x{count_ms / previous[0]:.1f})"
                  f" | {busy_ms:.2f} (x{busy_ms / previous[1]:.1f})")
        previous = (count_ms, busy_ms)


def main():
    logs = make_logs()
    handlers = {"1": show_latest, "2": record_swipe, "3": look_up, "4": show_benchmark}
    first = True
    while True:
        if not first:
            print()
        first = False
        print(MAIN_MENU)
        try:
            choice = input("Chọn chức năng (1-5): ").strip()
            if choice == "5":
                print("Đã lưu nhật ký. Tạm biệt!")
                return
            if choice in handlers:
                handlers[choice](logs)
            else:
                print(BAD_MAIN)
        except EOFError:  # hết dữ liệu nhập thì thoát êm
            return


if __name__ == "__main__":
    main()
