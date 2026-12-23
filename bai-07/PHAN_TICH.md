# Phân tích và thiết kế: lịch hẹn Vinmec

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem lịch hẹn | Chọn `1` (`str`) | Danh sách theo `snapshot()` (giờ tăng dần, cùng giờ mã tăng dần): `<stt>. <HH:MM> \| <mã>` | Lịch trống: `Không còn lịch hẹn` |
| 2. Thêm lịch hẹn | Chọn `2` (`str`), `Mã hẹn` (`str`, dạng `VM` + 4 chữ số, tự chuẩn hóa in hoa), `Giờ khám` (`str`, `HH:MM` từ `07:00` đến `17:00`) | `Đã thêm, đứng thứ <k> trong lịch` | - Mã sai (`VN1008`, `VM12`): `Lỗi: Mã hẹn phải có dạng VM và 4 chữ số`<br>- Mã trùng (`vm1001`): `Lỗi: Mã hẹn đã có: <mã>`<br>- Giờ sai (`17:30`, `17:01`, `6:30`, `08:61`): `Lỗi: Giờ khám phải có dạng HH:MM từ 07:00 đến 17:00` |
| 3. Gọi bệnh nhân tiếp theo | Chọn `3` (`str`) | Lấy lịch sớm nhất ra khỏi danh sách và in: `Mời bệnh nhân <mã> (hẹn <HH:MM>)` | Lịch trống: `Lỗi: Không còn lịch hẹn` |
| 4. Chọn giải pháp | Chọn `4` (`str`), giải pháp `1` hoặc `2` (`str`) | Chuyển sang giải pháp mới, giữ nguyên toàn bộ lịch và mã đã dùng; in: `Đang dùng giải pháp <1\|2>` | Nhập khác `1`, `2` (ví dụ `3`, chữ, rỗng): `Lỗi: Giải pháp phải là 1 hoặc 2` |
| 5. Đo so sánh hai giải pháp | Chọn `5` (`str`) | Bảng thời gian (ms) thêm `n = 100, 200, 400` lịch hẹn ngẫu nhiên (hạt giống 7) cho cả 2 giải pháp | Không có dữ liệu nhập thêm |
| 6. Thoát & chọn sai menu | Chọn `6` (`str`) hoặc chuỗi khác (`0`, `9`, chữ) | Chọn `6`: `Tạm biệt!` và kết thúc chương trình | Chọn ngoài `1–6`: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.` (không crash) |

## 2. Luồng chương trình

1. Khởi tạo `schedule = make_schedule()` (mặc định dùng `ScheduleV2` với 4 lịch mẫu: `07:45 VM1002`, `08:30 VM1001`, `08:30 VM1004`, `10:15 VM1003`).
2. Vào vòng lặp menu (`while True`): gọi `show_menu()` và đọc lựa chọn `1–6`.
3. Điều phối từng chức năng:
   - `1`: Gọi `schedule.snapshot()` để in danh sách mà không sửa dữ liệu bên trong.
   - `2`: Đọc mã hẹn và giờ khám, gọi `schedule.add(code, time_text)` trong `try/except ValueError` để bắt lỗi và in `Lỗi: <thông báo>`.
   - `3`: Gọi `schedule.pop_next()` trong `try/except ValueError`; nếu có lịch thì in thông báo mời bệnh nhân.
   - `4`: Đọc số giải pháp (`1` hoặc `2`), gọi `switch(schedule, which)` để chuyển đổi mà vẫn giữ nguyên toàn bộ lịch hiện có và tập mã đã dùng.
   - `5`: Gọi `benchmark()` và in bảng so sánh `n | giải pháp 1 (ms) | giải pháp 2 (ms)`.
   - `6`: In `Tạm biệt!` và thoát vòng lặp.
   - Lựa chọn khác: Báo không hợp lệ và quay lại menu chính.

## 3. Hai giải pháp: ý tưởng, hình, mã giả

Cả hai giải pháp cùng lưu danh sách `_items` gồm các cặp `(giờ, mã)` theo thứ tự tăng dần và tập `_codes` (`set`) để kiểm tra trùng mã trong **O(1)**.

### Ý tưởng
- **Giải pháp 1 (`ScheduleV1`)**: Thêm lịch mới vào cuối `_items`, sau đó sắp xếp lại toàn bộ danh sách bằng Selection sort, rồi tìm vị trí vừa thêm.
- **Giải pháp 2 (`ScheduleV2`)**: Tận dụng `_items` luôn ở trạng thái đã sắp xếp, dùng **tìm kiếm nhị phân (binary search)** để xác định đúng chỉ số cần chèn rồi gọi `insert` trực tiếp vào vị trí đó (không sắp xếp lại toàn bộ lịch).

### Hình minh họa lịch sau khi thêm `VM1005` lúc `07:00` vào lịch mẫu

Trước khi thêm (4 lịch):
```text
[1] ("07:45", "VM1002") -> [2] ("08:30", "VM1001") -> [3] ("08:30", "VM1004") -> [4] ("10:15", "VM1003")
```

Sau khi thêm `("07:00", "VM1005")` (đứng thứ 1):
```text
[1] ("07:00", "VM1005") -> [2] ("07:45", "VM1002") -> [3] ("08:30", "VM1001") -> [4] ("08:30", "VM1004") -> [5] ("10:15", "VM1003")
```

### Mã giả
```text
Hàm ScheduleV1.add(code, time_text):
    kiểm tra mã, kiểm tra trùng trong _codes, kiểm tra giờ
    thêm (giờ, mã) vào cuối _items và thêm mã vào _codes
    dùng Selection sort sắp xếp lại toàn bộ _items
    trả về vị trí của (giờ, mã) + 1

Hàm ScheduleV2.add(code, time_text):
    kiểm tra mã, kiểm tra trùng trong _codes, kiểm tra giờ
    low = 0, high = độ dài _items
    trong khi low < high:
        mid = (low + high) // 2
        nếu _items[mid] < (giờ, mã): low = mid + 1
        ngược lại: high = mid
    chèn (giờ, mã) vào _items tại vị trí low và thêm mã vào _codes
    trả về low + 1
```

## 4. Số phép so sánh mỗi lần thêm

Giả sử lịch hiện có `n` phần tử (sau khi thêm có `n + 1` phần tử):

- **Giải pháp 1 (`ScheduleV1`)**:
  - Selection sort trên `n + 1` phần tử luôn thực hiện đúng `n(n + 1) / 2` phép so sánh → **O(n²)** cho **mỗi lần thêm**.
  - Khi thêm liên tiếp `n` lịch hẹn từ đầu, tổng số phép so sánh tăng theo bậc ba **O(n³)** (khi `n` tăng gấp đôi, thời gian tăng khoảng **8 lần**).
- **Giải pháp 2 (`ScheduleV2`)**:
  - Tìm kiếm nhị phân chia đôi khoảng tìm kiếm ở mỗi bước nên chỉ tốn khoảng `⌈log₂(n + 1)⌉` phép so sánh → **O(log n)** cho **mỗi lần thêm** (thao tác dịch chuyển con trỏ khi `insert` tốn O(n) nhưng chạy ở tầng C nên rất nhanh).
  - Ví dụ với `n = 5.000`, mỗi lần thêm chỉ cần khoảng **13 phép so sánh** thay vì ~12,5 triệu phép so sánh như giải pháp 1.

## 5. So sánh 5 tiêu chí và số đo

| Tiêu chí | Giải pháp 1 (`ScheduleV1`) | Giải pháp 2 (`ScheduleV2`) |
|---|---|---|
| 1. Tốc độ | Rất chậm khi `n` lớn: mỗi lần thêm `O(n²)` phép so sánh, thêm `n` lịch tốn `O(n³)`. | Rất nhanh: tìm vị trí `O(log n)` phép so sánh; thêm 5.000 lịch chỉ mất ~60 ms. |
| 2. Bộ nhớ | `O(n)` cho `_items` và `_codes`. | `O(n)` cho `_items` và `_codes` (tương đương giải pháp 1). |
| 3. Độ dễ đọc | Trực quan với người mới (thêm cuối rồi sắp lại). | Rất gọn và rõ ràng nhờ kế thừa `ScheduleV1` và vòng lặp binary search ngắn. |
| 4. Dễ bảo trì | Chung giao diện, dễ thay thuật toán sắp xếp nhưng dễ gặp nút thắt hiệu năng. | Dễ bảo trì, tách bạch rõ kiểm tra dữ liệu và tìm vị trí chèn, dễ mở rộng. |
| 5. Phù hợp bối cảnh | Chỉ phù hợp làm mốc đối chứng hoặc lịch rất nhỏ (vài chục ca). | Phù hợp thực tế bệnh viện có hàng trăm đến hàng nghìn lịch hẹn phát sinh liên tục trong ngày. |

### Bảng số đo thực tế (chức năng 5)

| n | giải pháp 1 (ms) | giải pháp 2 (ms) |
|---:|---:|---:|
| 100 | 51.80 | 0.72 |
| 200 | 458.32 | 2.60 |
| 400 | 3521.75 | 4.73 |

- Đo bổ sung `ScheduleV2` với `n = 5.000` lịch hẹn ngẫu nhiên: **59.83 ms** (dưới ngưỡng 2.000 ms hơn 33 lần).
- Phiên bản Python, máy đo: **Python 3.14.6 (64-bit), Windows**.

## 6. Lựa chọn

Chọn **Giải pháp 2 (`ScheduleV2`)** làm giải pháp chính:
- Đảm bảo đúng hoàn toàn thứ tự, vị trí trả về và thông báo lỗi như `ScheduleV1`.
- Nhanh hơn **~745 lần** ở `n = 400` và xử lý 5.000 lịch hẹn chỉ trong **~60 ms** trong khi dùng cùng lượng bộ nhớ `O(n)` và mã nguồn vẫn rất gọn, dễ bảo trì.
