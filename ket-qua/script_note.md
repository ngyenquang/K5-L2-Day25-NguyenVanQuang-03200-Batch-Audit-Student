# Ghi chú script · Nhóm 03200

1. **Quy tắc đo cả batch bắt được gì, với ngưỡng nào:**
   - `batch_rule_base` (`L-Z`, cho class `n ≥ 10`): dùng độ cao so với mặt đường quanh box `base − ground_z` có bù độ cao vỉa hè theo `REF_BASE` cho `Cyclist` (`+0,18 m`) và `Pedestrian` (`+0,28 m`) — bật cờ khi `n_ground ≥ 10`, `|median_dz_ground − expected_offset| > 0,30 m`, `e2_rate ≥ 55%` và `|median_base − REF_BASE| > 0,25 m`. Bắt đúng **`lo6: L-Z`** (`Car`: `median_dz_ground = +0,518 m`, `E2 = 71,1%`, `median_base = −1,230 m` vs `−1,74 m`; `Cyclist`: `+0,555 m`, `E2 = 67,8%`).
   - `batch_rule_size` (`L-SIZE`, cho class `n ≥ 12`): kiểm tra `e3_rate > 30%`, `in_table_4_3 < 25%`, hoặc `≥ 2` chiều ngoài Bảng 4.3 / ngoài `[0,85; 1,15]` lần `Car` chuẩn `(4,42; 1,80; 1,55)`. Bắt đúng **`lo4: L-SIZE`** trên `Car` (`median = 3,540 × 1,486 × 1,274 m`, `in_table_4_3 = 0,0%`, `e3_rate = 35,6%`).
   - `batch_rule_xy` (`L-XY`): tìm phép dịch ngang `(dx, dy)` tối ưu mật độ điểm LiDAR phi-mặt-đất rơi vào trong box trên lưới thô-tinh `[-1,0; +1,0] m` (bật cờ khi `best_fix_hypot ≥ 0,30 m` và `xy_log_gain ≥ 0,25`). Bắt đúng **`lo1: L-XY`** (`best_fix = (-0,40; +0,32) m`, `hypot = 0,512 m`, `xy_log_gain = 0,533`).
   - `batch_rule_yaw` (`L-YAW`): kiểm tra tỉ lệ `Cyclist` ngược đầu (`> 135°`) với `Car` gần nhất trong 8 m trên tập cùng phương (`< 45°` hoặc `> 135°`) với ngưỡng `cyc_opp_collinear_rate ≥ 65%` và `cyc_mean_ang_deg > 105°`, kết hợp kiểm tra `Car` xoay ngang 90° qua `span_v > span_u`. Bắt đúng **`lo3: L-YAW`** (`cyc_opp_collinear_rate = 7/10 = 70,0%`, `cyc_mean_ang_deg = 114,6°`).
   - `batch_rule_ghost` (`L-OTHER`, `n ≥ 10`): bắt lô có `e6_rate ≥ 55%` (không lô nào bật cờ).

2. **Cảnh báo nhầm đã thấy (batch nào, vì sao):**
   - Ở bản thử nghiệm đầu tiên (ngưỡng `in_table_4_3 < 0,60` và chưa lọc nhiễu điểm mặt trước LiDAR), script từng báo nhầm `L-SIZE` trên `lo1` (`0,574`), `lo2` (`0,508`), `lo6` (`0,531`) và `L-XY` trên `lo2` (`median_dxy_car = 0,465 m`). Nguyên nhân:
     - Model PointPillars tự nhiên dự đoán `Car` hơi ngắn (`median l = 3,99–4,12 m`, nhiều box dưới `3,8 m` nhưng vẫn trong dung sai `±15%` tức `E3 = 0–1%`), còn `lo2` có nhiều `Car` ngắn/rộng vượt nhẹ Bảng 4.3 dù `E3 = 1,6%`.
     - Tia LiDAR chỉ quét mặt xe hướng về ego làm tâm điểm bên trong box lệch về phía trước (`du ≈ −0,42 m` ở `lo2`), dễ bị nhầm với dịch ngang `L-XY` nếu chỉ đo tâm điểm trong box mà không kiểm tra độ tăng điểm khi dịch khung box.
     - Mẫu nhỏ `Pedestrian` (`n = 5–10` ở `lo3, lo4, lo5`) từng làm nhảy cờ `L-Z` hoặc `L-SIZE` do vỉa hè cao hơn mặt đường.
   - Sau khi nâng ngưỡng mẫu tối thiểu (`n ≥ 10` / `n ≥ 12`), dùng độ tăng chứa điểm phi-mặt-đất cho `L-XY` và xét `e2_rate`/`e3_rate` kết hợp, toàn bộ cảnh báo nhầm trên `lo2` và `lo5` đã biến mất (`L-NONE`).

3. **Thứ script không bắt được và cách nhóm bù bằng cách mở box:**
   - Script không thấy ảnh camera nên không phân biệt được vật thật vs box ma có đủ điểm (như bụi cây, biển báo, xe máy dựng không người lái), không kiểm tra được lỗi thiếu vật (`E5`), nhầm class (`E4`), hay thuộc tính che khuất (`E8`).
   - Với `L-YAW` của `Cyclist`, LiDAR chỉ cho thấy trục dọc–ngang (`mod 180°`), không phân biệt đầu–đuôi nếu đứng riêng; ngay cả so với `Car` trong 8 m cũng bị nhiễu tại ngã tư hoặc đường hai chiều (nên `cyc_opp_car_rate = 41,2%`, phải lọc `cyc_opp_collinear_rate = 70%`).
   - Nhóm bù bằng cách dùng ngân sách mở box ở Vòng 2 và Vòng 3 để soi trực tiếp LiDAR + ảnh camera (`cam01`–`cam09`) ở các xe/xe đạp gần ego, xác nhận đầu xe thực tế ở `lo3`, kiểm chứng điểm LiDAR ôm thân xe sau dịch ở `lo1`, kích thước chạm vạch ở `lo4`, và chiều cao bánh xe chạm mặt đường ở `lo6`.
