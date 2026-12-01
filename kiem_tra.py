"""Kiểm tra tự viết cho bài Viettel Tower Access Log (7 mục)."""
import subprocess
import sys
import time

import quet_the as qt

results = []


def check(name, condition):
    results.append((name, bool(condition)))
    print(("ĐẠT  " if condition else "TRƯỢT"), name)


# 1. Dữ liệu mẫu
a, b = qt.make_logs(), qt.make_logs()
a[0][1] = 0
check("1. make_logs: 8 lượt, 07:50-13:30, bản sao độc lập",
      len(b) == 8 and b[0][1] == 470 and b[-1][1] == 810 and a is not b)

# 2. Xem k lượt gần nhất
logs = qt.make_logs()
snapshot = [list(x) for x in logs]
check("2. latest_logs: mới nhất trước, k lớn hơn n in tất cả, nhật ký không đổi",
      [x[0] for x in qt.latest_logs(logs, 3)] == ["VT4096", "VT3001", "VT1024"]
      and len(qt.latest_logs(logs, 100)) == 8 and qt.latest_logs([], 3) == [] and logs == snapshot)

# 3. Ghi lượt quẹt
logs = qt.make_logs()
err = qt.add_log(logs, "VT1111", 700)
ok_equal = qt.add_log(logs, "VT1111", 810)
check("3. add_log: giờ lùi báo lỗi, bằng giờ lượt cuối hợp lệ",
      err == "Lỗi: Giờ quẹt không được sớm hơn lượt trước (13:30)" and len(logs) == 9 and ok_equal is None)

# 4. Kiểm tra giờ, mã thẻ, k
check("4. parse_time / normalize_card / parse_positive_int",
      qt.parse_time("08:05") == 485 and qt.parse_time("00:00") == 0 and qt.parse_time("23:59") == 1439
      and all(qt.parse_time(x) is None for x in ("7:05", "24:00", "08:60", "08-30", ""))
      and qt.normalize_card(" vt1024 ") == "VT1024"
      and all(qt.normalize_card(x) is None for x in ("VT123", "VT12345", "AB1234", "VT12A4"))
      and qt.parse_positive_int("3") == 3
      and all(qt.parse_positive_int(x) is None for x in ("0", "-2", "1.5", "abc", "")))

# 5. Đếm theo thẻ, giờ đông nhất, hòa lấy giờ sớm
logs = qt.make_logs()
tie = [["VT1000", 60], ["VT1000", 120], ["VT1000", 130], ["VT1000", 61]]
check("5. count_card, busiest_hour (hòa lấy giờ sớm, rỗng trả None)",
      qt.count_card(logs, "VT1024") == 3 and qt.count_card(logs, "VT9999") == 0
      and qt.busiest_hour(logs) == (8, 3) and qt.busiest_hour(tie) == (1, 2)
      and qt.busiest_hour([]) is None)

# 6. Dữ liệu lớn và benchmark
big = qt.make_big_logs(200000)
start = time.perf_counter()
qt.count_card(big, "VT1024")
qt.busiest_hour(big)
elapsed = time.perf_counter() - start
rows = qt.benchmark(loops=3, repeats=2)
check("6. 200.000 lượt trong 3 giây; benchmark trả về 3 mốc n",
      elapsed < 3 and [r[0] for r in rows] == [20000, 40000, 80000] and all(r[1] > 0 and r[2] > 0 for r in rows))


# 7. Chạy main.py với một loạt lựa chọn có dữ liệu sai
def run_main(lines):
    return subprocess.run([sys.executable, "main.py"], input="\n".join(lines) + "\n",
                          capture_output=True, text=True, timeout=60).stdout


out = run_main(["1", "3", "3", "2", "3", "1", "vt1024", "2", "ab12", "2", "VT1111", "7:05",
                "2", "VT1111", "08:00", "1", "0", "9", "3", "7", "5"])
expected = [
    "1. 13:30 | VT4096", "3. 12:00 | VT1024",
    "Giờ đông nhất: 08:00-08:59 với 3 lượt.", "Thẻ VT1024 quẹt 3 lượt.",
    "Lỗi: Mã thẻ phải gồm VT và 4 chữ số",
    "Lỗi: Giờ quẹt phải có dạng HH:MM từ 00:00 đến 23:59",
    "Lỗi: Giờ quẹt không được sớm hơn lượt trước (13:30)",
    "Lỗi: Số lượt phải là số nguyên dương",
    "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.", "Lựa chọn không hợp lệ.",
    "Đã lưu nhật ký. Tạm biệt!",
]
check("7. main.py in đúng các thông báo, không dừng vì lỗi",
      all(e in out for e in expected) and "Traceback" not in out)

passed = sum(ok for _, ok in results)
print(f"\nĐạt {passed}/{len(results)} mục")
sys.exit(0 if passed == len(results) else 1)
