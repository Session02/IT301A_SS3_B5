# Phân tích: Viettel Tower Access Log CLI

Mỗi lượt quẹt là `[mã thẻ, giờ quẹt (phút từ 00:00)]`, nhật ký xếp từ cũ đến mới. Gọi n là số lượt trong nhật ký, k là số lượt cần xem.

## 1. Input / Output của từng chức năng

| Chức năng | Input | Output trường hợp thường | Các bẫy |
|---|---|---|---|
| 1. Xem lượt gần nhất | `k` | k lượt, mới nhất trước: `1. 13:30 \| VT4096` | k không phải số nguyên dương: `Lỗi: Số lượt phải là số nguyên dương`. k lớn hơn n: in tất cả. Nhật ký rỗng: `Nhật ký chưa có lượt quẹt nào.` |
| 2. Ghi lượt mới | mã thẻ, giờ `HH:MM` | `Đã ghi: 13:30 \| VT1111`, lượt mới nằm cuối nhật ký | Mã sai: `Lỗi: Mã thẻ phải gồm VT và 4 chữ số`. Giờ sai (`7:05`, `24:00`, `08:60`, `08-30`): `Lỗi: Giờ quẹt phải có dạng HH:MM từ 00:00 đến 23:59`. Giờ sớm hơn lượt cuối: `Lỗi: Giờ quẹt không được sớm hơn lượt trước (<HH:MM>)`. Bằng giờ lượt cuối: vẫn ghi. Mọi lỗi đều không ghi gì vào nhật ký |
| 3.1 Đếm theo thẻ | mã thẻ (không phân biệt hoa thường, `vt1024` thành `VT1024`) | `Thẻ VT1024 quẹt 3 lượt.` | Mã sai dạng: thông báo lỗi mã thẻ. Thẻ chưa quẹt lần nào: `quẹt 0 lượt` |
| 3.2 Giờ đông nhất | không có | `Giờ đông nhất: 08:00-08:59 với 3 lượt.` | Hai giờ bằng nhau: lấy giờ sớm hơn. Nhật ký rỗng: thông báo rỗng |
| 3. Menu phụ sai | | `Lựa chọn không hợp lệ.` | |
| 4. Đo hiệu năng | không có | Bảng thời gian (ms) và tỉ lệ so với n trước | |
| 5. Thoát | không có | `Đã lưu nhật ký. Tạm biệt!` | Menu chính sai: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

## 2. Luồng chương trình

```
logs = make_logs()
lặp mãi:
    in menu chính, nhập lựa chọn
    5: in lời tạm biệt, dừng
    1: nhập k -> sai thì báo lỗi; ngược lại in latest_logs(logs, k)
    2: nhập mã thẻ -> sai thì báo lỗi
       nhập giờ -> sai dạng thì báo lỗi
       add_log: giờ sớm hơn lượt cuối thì báo lỗi, ngược lại thêm vào cuối
    3: hỏi 1 hoặc 2
       1: nhập mã thẻ -> in count_card
       2: in busiest_hour
       khác: "Lựa chọn không hợp lệ."
    4: benchmark() rồi in bảng
    khác: thông báo menu chính sai
```

Mọi lỗi nhập đều in thông báo rồi quay về menu chính, chương trình không dừng.

## 3. Độ phức tạp của bốn thao tác

| Thao tác | Thời gian | Bộ nhớ phụ | Cách làm |
|---|---|---|---|
| Xem k lượt gần nhất (`latest_logs`) | O(k) | O(k) | Đi lùi từ cuối, chỉ tạo list `min(k, n)` phần tử; không đảo cả nhật ký (đảo cả nhật ký sẽ là O(n)) |
| Ghi lượt (`add_log`) | O(1) | O(1) | So với lượt cuối, rồi `append` vào cuối |
| Đếm theo thẻ (`count_card`) | O(n) | O(1) | Một vòng lặp cộng dồn vào một biến |
| Giờ đông nhất (`busiest_hour`) | O(n) | O(1) | Mảng đếm cố định 24 ô (mỗi giờ một ô), số ô không phụ thuộc n; rồi quét 24 ô để chọn giờ lớn nhất, bằng nhau giữ giờ sớm hơn |

Với giờ đông nhất, bộ nhớ phụ là O(1) vì mảng đếm luôn đúng 24 phần tử dù có 8 hay 200.000 lượt.

## 4. Số đo của chức năng 4

**Máy chạy:** Python 3.13.18. Mỗi mốc n chạy `timeit` 20 lần để lấy trung bình một lần gọi, lặp 5 lượt và lấy lượt nhanh nhất. Dưới đây là 3 lần chạy liên tiếp chức năng 4 (đơn vị ms; trong ngoặc là tỉ lệ so với n trước đó):

| Lần chạy | n | Đếm lượt một thẻ (ms) | Giờ đông nhất (ms) |
|---|---|---|---|
| 1 | 20000 | 0.65 | 1.39 |
| | 40000 | 1.18 (x1.8) | 1.89 (x1.4) |
| | 80000 | 2.30 (x2.0) | 3.82 (x2.0) |
| 2 | 20000 | 0.58 | 0.89 |
| | 40000 | 1.21 (x2.1) | 1.76 (x2.0) |
| | 80000 | 2.34 (x1.9) | 3.38 (x1.9) |
| 3 | 20000 | 0.56 | 0.82 |
| | 40000 | 1.11 (x2.0) | 1.71 (x2.1) |
| | 80000 | 2.34 (x2.1) | 3.52 (x2.1) |

**n gấp đôi thì thời gian tăng khoảng bao nhiêu lần?** Khoảng **2 lần** (từ 1,4 đến 2,1 trong các lần đo, phần lớn quanh 2,0). Điều này **khớp với O(n)**: dữ liệu gấp đôi thì phải duyệt gấp đôi số lượt, nên thời gian gấp đôi.

Với trưởng bộ phận: nhật ký dài gấp đôi thì tra cứu chậm đi khoảng gấp đôi, nhưng ở 80.000 lượt vẫn chỉ vài mili giây, và 200.000 lượt xong trong chưa đến 3 giây (thực tế nhanh hơn nhiều). Chưa cần nâng cấp máy chủ vì lý do tra cứu.

**Vì sao không kết luận từ một lần chạy?** Thời gian đo bị nhiễu bởi máy: các tiến trình khác, bộ nhớ đệm CPU, Python chưa "nóng". Chính các lần đo ở trên cho thấy điều đó: mốc 20.000 ở lần 1 là 1,39 ms nhưng lần 3 chỉ 0,82 ms, nên tỉ lệ x1,4 của lần 1 chỉ là nhiễu. Vì vậy phải chạy nhiều lần, lấy lượt nhanh nhất hoặc trung bình, rồi mới so sánh tỉ lệ.

Thao tác giờ đông nhất chậm hơn đếm theo thẻ khoảng 1,5 lần vì mỗi lượt phải chia lấy phần nguyên (`// 60`) và cập nhật mảng đếm, trong khi đếm theo thẻ chỉ so sánh một chuỗi. Cả hai đều cùng O(n), chỉ khác hằng số.
