"""Viettel Tower Access Log: các hàm nghiệp vụ (không gọi input()/print()).

Mỗi lượt quẹt là [mã thẻ, giờ quẹt tính bằng phút từ 00:00]; nhật ký xếp theo thời gian (cũ -> mới).
"""
import re
import timeit

MSG_BAD_TIME = "Lỗi: Giờ quẹt phải có dạng HH:MM từ 00:00 đến 23:59"
MSG_BAD_CARD = "Lỗi: Mã thẻ phải gồm VT và 4 chữ số"
MSG_BAD_K = "Lỗi: Số lượt phải là số nguyên dương"
MSG_EMPTY = "Nhật ký chưa có lượt quẹt nào."


def make_logs():
    # Trả về bản sao dữ liệu mẫu: 8 lượt từ 07:50 đến 13:30, mỗi lần gọi là một list mới
    return [
        ["VT2002", 470],   # 07:50
        ["VT1024", 485],   # 08:05
        ["VT3001", 510],   # 08:30
        ["VT2002", 535],   # 08:55
        ["VT1024", 615],   # 10:15
        ["VT1024", 720],   # 12:00
        ["VT3001", 725],   # 12:05
        ["VT4096", 810],   # 13:30
    ]


def make_big_logs(n):
    # Nhật ký giả lập n lượt để đo hiệu năng: giờ tăng dần đều trong ngày, 5.000 mã thẻ xoay vòng
    return [[f"VT{1000 + i % 5000}", i * 1440 // n] for i in range(n)]


def parse_time(text):
    # Đổi "HH:MM" thành số phút từ 00:00; sai dạng hoặc ngoài 00:00-23:59 thì trả về None
    match = re.fullmatch(r"([0-9]{2}):([0-9]{2})", text.strip())
    if match is None:
        return None
    hour, minute = int(match.group(1)), int(match.group(2))
    if hour > 23 or minute > 59:
        return None
    return hour * 60 + minute


def format_time(minutes):
    # Số phút -> "HH:MM"
    return f"{minutes // 60:02d}:{minutes % 60:02d}"


def normalize_card(text):
    # Chuẩn hóa mã thẻ (bỏ khoảng trắng, viết hoa); không đúng dạng VT + 4 chữ số thì trả về None
    code = text.strip().upper()
    return code if re.fullmatch(r"VT[0-9]{4}", code) else None


def parse_positive_int(text):
    # Chuỗi -> số nguyên dương; không hợp lệ thì trả về None
    text = text.strip()
    if not re.fullmatch(r"[0-9]+", text):
        return None
    value = int(text)
    return value if value > 0 else None


def latest_logs(logs, k):
    # k lượt mới nhất, mới nhất trước. Chỉ tạo list min(k, n) phần tử, không đảo cả nhật ký:
    # thời gian O(k), bộ nhớ phụ O(k); k lớn hơn số lượt thì trả về tất cả
    n = len(logs)
    return [logs[n - 1 - i] for i in range(min(k, n))]


def add_log(logs, card, minutes):
    # Ghi lượt quẹt vào cuối nhật ký: O(1). Giờ sớm hơn lượt cuối thì không ghi, trả về thông báo lỗi;
    # bằng giờ lượt cuối vẫn hợp lệ. Ghi được thì trả về None
    if logs and minutes < logs[-1][1]:
        return f"Lỗi: Giờ quẹt không được sớm hơn lượt trước ({format_time(logs[-1][1])})"
    logs.append([card, minutes])
    return None


def count_card(logs, card):
    # Số lượt của một thẻ: một vòng lặp, thời gian O(n), bộ nhớ phụ O(1)
    count = 0
    for log_card, _ in logs:
        if log_card == card:
            count += 1
    return count


def busiest_hour(logs):
    # Giờ đông nhất: trả về (giờ, số lượt), nhật ký rỗng thì trả về None.
    # Mảng đếm cố định 24 ô (một ô cho mỗi giờ) nên bộ nhớ phụ O(1), không phụ thuộc số lượt; thời gian O(n)
    counts = [0] * 24
    for _, minutes in logs:
        counts[minutes // 60] += 1
    if not logs:
        return None
    best_hour = 0
    for hour in range(1, 24):
        if counts[hour] > counts[best_hour]:  # so sánh chặt: bằng nhau giữ giờ sớm hơn
            best_hour = hour
    return best_hour, counts[best_hour]


def benchmark(sizes=(20000, 40000, 80000), loops=20, repeats=5):
    # Đo thời gian MỘT lần gọi (ms) của hai thao tác tra cứu trên nhật ký giả lập.
    # Mỗi mốc n chạy `loops` lần rồi chia trung bình, lặp `repeats` lượt và lấy lượt nhanh nhất
    # để giảm nhiễu. Trả về list (n, ms_đếm_một_thẻ, ms_giờ_đông_nhất)
    rows = []
    for n in sizes:
        logs = make_big_logs(n)
        count_ms = min(timeit.repeat(lambda: count_card(logs, "VT1024"), number=loops, repeat=repeats)) / loops * 1000
        busy_ms = min(timeit.repeat(lambda: busiest_hour(logs), number=loops, repeat=repeats)) / loops * 1000
        rows.append((n, count_ms, busy_ms))
    return rows
