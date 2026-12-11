# Kế hoạch kiểm định · Nhóm 03200

Dữ liệu đầu vào từ `python check_setup.py --data data --counts` (6 lô, mỗi lô 6 frame):
- `lo1`: 6 frame (`Car`: 142, `Cyclist`: 69, `Pedestrian`: 9; tổng 220)
- `lo2`: 6 frame (`Bus`: 4, `Car`: 82, `Cyclist`: 34, `Pedestrian`: 14, `Truck`: 11; tổng 145)
- `lo3`: 6 frame (`Car`: 138, `Cyclist`: 38, `Pedestrian`: 7; tổng 183)
- `lo4`: 6 frame (`Car`: 135, `Cyclist`: 30, `Pedestrian`: 5; tổng 170)
- `lo5`: 6 frame (`Car`: 123, `Cyclist`: 49, `Pedestrian`: 10; tổng 182)
- `lo6`: 6 frame (`Car`: 128, `Cyclist`: 59, `Pedestrian`: 5; tổng 192)

## 1. Giả thuyết (≥ 3, mỗi giả thuyết có cách bác bỏ)

- **H1 (`L-Z`):** Một hoặc nhiều lô bị lệch độ cao đồng loạt trên các class có mẫu đủ lớn (`n ≥ 10`) do sai trục Z khi xuất pre-label. **Bác bỏ nếu** `|median(base − ground_z)| ≤ 0,30 m`, tỉ lệ cờ `E2 < 55%` và `|median_base − REF_BASE| ≤ 0,25 m` trên mọi class có `n ≥ 10`.
- **H2 (`L-SIZE`):** Một hoặc nhiều lô bị co giãn sai tỉ lệ kích thước (`l, w, h`) trên một class chủ lực (`n ≥ 12`), chẳng hạn `Car` nhỏ/lớn hơn chuẩn `4,42 × 1,80 × 1,55 m` hoặc văng khỏi Bảng 4.3. **Bác bỏ nếu** tỉ lệ cờ `E3 ≤ 30%`, tỉ lệ nằm trong Bảng 4.3 `≥ 25%` và trung vị `(l, w, h)` nằm trong khoảng hợp lý (với `Car`: ít nhất 2/3 chiều nằm trong `[0,85; 1,15]` lần chuẩn).
- **H3 (`L-XY`):** Một hoặc nhiều lô bị dịch tọa độ mặt bằng `(dx, dy)` làm box trượt khỏi cụm điểm LiDAR vật thể. **Bác bỏ nếu** phép dịch tối ưu hóa mật độ điểm phi-mặt-đất trong box trên toàn lô có biên độ `hypot(dx, dy) < 0,30 m` hoặc mức tăng `xy_log_gain < 0,25`.
- **H4 (`L-YAW`):** Một hoặc nhiều lô bị xoay ngược hướng (`L-YAW`, đặc biệt `Cyclist` ngược đầu với `Car` lân cận trong `8 m`, hoặc `Car` xoay ngang 90°). **Bác bỏ nếu** tỉ lệ `Cyclist` ngược hướng `Car` (`> 135°`) trong nhóm cùng phương (`< 45°` hoặc `> 135°`) `< 65%` với góc lệch trung bình `≤ 105°`, và `Car` có `span_u ≥ span_v`.

## 2. Thống kê sẽ tính (script `src/batch_checks.py`)

| Chỉ số | Theo class | So với | Ngưỡng cảnh báo |
|---|---|---|---|
| Trung vị đáy box `z − h/2` và `base − ground_z` | Class `n ≥ 10` | `REF_BASE` trong README và mặt đất LiDAR `ground_z` | `|med_dz| > 0,30 m`, `E2 ≥ 55%`, `|med_base − ref| > 0,25 m` |
| Trung vị `l, w, h`, tỉ lệ trong Bảng 4.3 và `E3` | Class `n ≥ 12` | Bảng 4.3 và `Car` chuẩn `(4,42; 1,80; 1,55)` | `E3 > 30%` hoặc `in_table < 25%` hoặc ≥ 2 chiều ngoài ngưỡng |
| Phép dịch `(dx, dy)` tối ưu điểm phi-mặt-đất + tâm điểm trong box | Toàn lô & từng class `n ≥ 5` | Điểm LiDAR quanh box (`ctx.footprint`, `ctx.points_in`) | `hypot(best_dx, best_dy) ≥ 0,30 m` và `xy_log_gain ≥ 0,25` |
| Góc `yaw` của `Cyclist` so với `Car` gần nhất trong 8 m; độ trải `span_u/v` của `Car` | `Cyclist`, `Car` | `ctx.neighbors(..., 8.0)` và phân bố điểm `Car` | `opp_collinear ≥ 65%` (`mean > 105°`) hoặc `span_v > span_u` & `> 2,2 m` |
| Tỉ lệ box ít/không điểm LiDAR (`E6`) | Class `n ≥ 10` | `len(ctx.points_in(box)) < 5` | `E6 ≥ 55%` (`L-OTHER`) |

## 3. Ngân sách 40 lần mở box

| Batch | T1 đã mở | Vòng 2 | Vòng 3 | Dự phòng | Tổng |
|---|---:|---:|---:|---:|---:|
| lo1 | 0 | 3 | 3 | 1 | 7 |
| lo2 | 0 | 3 | 2 | 1 | 6 |
| lo3 | 0 | 3 | 3 | 1 | 7 |
| lo4 | 0 | 3 | 3 | 1 | 7 |
| lo5 | 0 | 3 | 2 | 1 | 6 |
| lo6 | 0 | 3 | 3 | 1 | 7 |
| **Cộng** | **0** | **18** | **16** | **6** | **40** |

> T1 dùng frame `s01f14` từ bộ dữ liệu Day 24 của nhóm nên không tiêu tốn ngân sách của 6 lô Day 25 (`T1 = 0`).

Cách rút box: ở Vòng 2, với lô bị script cảnh báo thì chọn 3 box đại diện bị cờ hoặc gần tâm điểm/camera rõ nhất để xác nhận lỗi cả lô; với lô sạch (`L-NONE`) chọn 3 box trải đều các class chính và khoảng cách để kiểm chứng không bỏ sót. Ở Vòng 3, mở 2–3 box **khác** Vòng 2 trên bản sau sửa (hoặc kiểm chéo lô sạch) để xác nhận phép sửa hiệu quả.

## 4. Khi nào dừng, khi nào kết luận

- **Script cảnh báo một batch:** mở tối đa **3 box** ở Vòng 2, đối chiếu điểm LiDAR và ảnh camera/góc nhìn bên để xác nhận trước khi áp dụng phép sửa cả lô.
- **Coi batch không có lỗi hàng loạt khi:** không hàm `batch_rule_*` nào bật cờ (`L-NONE`), các chỉ số trung vị khớp các lô sạch khác, và mở kiểm tra ngẫu nhiên 3 box ở Vòng 2 + 2 box ở Vòng 3 đều không thấy cùng một lỗi lặp hệ thống.
- **Kết luận là lỗi hàng loạt khi:** script bật cờ kèm bằng chứng số trên class có mẫu đủ lớn (`n ≥ 10` hoặc `n ≥ 12`), chênh lệch rõ so với các lô còn lại, và ≥ 2–3 box mở soi trực tiếp xác nhận cùng một kiểu lệch hệ thống.

## 5. Thay đổi sau khóa (ghi giờ và lý do)

-
