# Báo cáo lỗi model · Nhóm 03200

## 1. Tóm tắt

Trong 6 lô pre-label, **4 lô bị lỗi cả lô** rõ rệt: `lo1` lệch mặt bằng toàn lô (`L-XY`, dịch tối ưu `dx = −0,40 m, dy = +0,38 m`), `lo3` ngược đầu 180° toàn bộ `Cyclist` (`L-YAW`, tỉ lệ ngược hướng cùng phương `70,0%`), `lo4` thu nhỏ kích thước toàn bộ `Car` còn ~`0,85×` (`L-SIZE`, `in_table_4_3 = 0%`, `E3 = 35,6%`), và `lo6` nâng độ cao toàn lô lên ~`+0,45..+0,52 m` (`L-Z`, `E2_car = 71,1%`). Hai lô `lo2` và `lo5` không mắc lỗi cả lô (`L-NONE`), trong đó `lo2` có 5 class (gồm `Truck`, `Bus`), không có `pp_score` và có 31 box ngoài `50 m`, còn 5 lô `lo1, lo3, lo4, lo5, lo6` đến từ PointPillars (thiếu hẳn `Truck`/`Bus`, 18/30 frame để `score = null`). Sau khi chạy `fix_lot.py` sửa cả 4 lô hỏng, toàn bộ 6 lô về trạng thái `L-NONE` và tổng số cờ box giảm từ `516` xuống `395`.

## 2. Lỗi theo class × khoảng cách × batch

Số liệu dạng `số_box_bị_cờ / tổng_box (tỉ_lệ%)` trên `≤ 50 m` trước sửa từ `ket-qua/flags.csv` (`batch_checks.py`):

| Batch | Class | < 15 m | 15–30 m | 30–50 m | Nguồn số |
|---|---|---:|---:|---:|---|
| lo1 | Car | 10/29 (34%) | 22/55 (40%) | 24/57 (42%) | `flags.csv`, `batch_report.json` |
| lo1 | Cyclist | 7/9 (78%) | 23/35 (66%) | 8/25 (32%) | `flags.csv`, `batch_report.json` |
| lo1 | Pedestrian | 0/1 (0%) | 2/3 (67%) | 4/5 (80%) | `flags.csv`, `batch_report.json` |
| lo2 | Car | 1/17 (6%) | 3/17 (18%) | 4/27 (15%) | `flags.csv`, `batch_report.json` |
| lo2 | Truck | 0/3 (0%) | 1/3 (33%) | 0/2 (0%) | `flags.csv`, `batch_report.json` |
| lo2 | Bus | 0/0 (–) | 0/0 (–) | 1/2 (50%) | `flags.csv`, `batch_report.json` |
| lo2 | Cyclist | 0/3 (0%) | 5/16 (31%) | 4/11 (36%) | `flags.csv`, `batch_report.json` |
| lo2 | Pedestrian | 1/3 (33%) | 0/5 (0%) | 1/5 (20%) | `flags.csv`, `batch_report.json` |
| lo3 | Car | 4/31 (13%) | 6/43 (14%) | 23/64 (36%) | `flags.csv`, `batch_report.json` |
| lo3 | Cyclist | 4/9 (44%) | 5/15 (33%) | 6/14 (43%) | `flags.csv`, `batch_report.json` |
| lo3 | Pedestrian | 0/0 (–) | 1/3 (33%) | 2/4 (50%) | `flags.csv`, `batch_report.json` |
| lo4 | Car | 17/28 (61%) | 24/51 (47%) | 24/56 (43%) | `flags.csv`, `batch_report.json` |
| lo4 | Cyclist | 3/4 (75%) | 10/16 (62%) | 1/10 (10%) | `flags.csv`, `batch_report.json` |
| lo4 | Pedestrian | 0/0 (–) | 0/2 (0%) | 2/3 (67%) | `flags.csv`, `batch_report.json` |
| lo5 | Car | 8/29 (28%) | 17/36 (47%) | 16/58 (28%) | `flags.csv`, `batch_report.json` |
| lo5 | Cyclist | 3/4 (75%) | 9/24 (38%) | 6/21 (29%) | `flags.csv`, `batch_report.json` |
| lo5 | Pedestrian | 2/2 (100%) | 3/6 (50%) | 2/2 (100%) | `flags.csv`, `batch_report.json` |
| lo6 | Car | 29/32 (91%) | 32/51 (63%) | 32/45 (71%) | `flags.csv`, `batch_report.json` |
| lo6 | Cyclist | 9/9 (100%) | 25/31 (81%) | 6/19 (32%) | `flags.csv`, `batch_report.json` |
| lo6 | Pedestrian | 0/0 (–) | 2/3 (67%) | 2/2 (100%) | `flags.csv`, `batch_report.json` |

> Sau sửa trên 5 lô PointPillars (`lo1, lo3, lo4, lo5, lo6`): tỉ lệ cờ `E2/E3/E6` còn lại là `34,7%` (`< 15 m`), `40,8%` (`15–30 m`), `33,6%` (`30–50 m`).

## 3. Nguyên nhân gốc

| Batch | Nguyên nhân (nhãn / model / cảm biến / quy trình) | Bằng chứng |
|---|---|---|
| lo1 | **quy trình** (kèm lỗi tự nhiên của **model** về dài `Car` & box gần ego) | Toàn lô lệch ngang `(dx ≈ +0,40; dy ≈ −0,38) m` đồng nhất trên cả `Car`, `Cyclist`, `Pedestrian` qua cả 6 frame (`xy_log_gain = 0,533`); không thể do một frame đơn lẻ mà do biến đổi tọa độ khi xuất/chuyển gói. |
| lo2 | **model** (lỗi lẻ nhẹ, không có lỗi cả lô) | `Car` chuẩn `(4,39 × 1,83 × 1,56 m)`, `dz_g = +0,079 m`, `E2 = 11%`, `E6 = 0%`; chỉ còn vài lỗi lẻ như `Bus` ngắn (`s05f28:p9`, `l = 6,35 m`) hoặc `Cyclist` thấp (`E3 = 27%`). |
| lo3 | **quy trình** (hậu xử lý/gán hướng `Cyclist`, kèm lỗi tự nhiên của **model**) | Toàn bộ `Cyclist` bị xoay ngược `180°`: `cyc_opp_collinear = 70,0%`, `cam08` ở `s03f45` xác nhận `p2` (`yaw = 173,6°`) và `p34` (`174,8°`) ngược hẳn chiều xe chạy thực tế; `Car` vẫn bình thường. |
| lo4 | **quy trình** (nhân nhầm hệ số kích thước `~0,85×` trên `Car`, kèm lỗi **model**) | Chỉ riêng `Car` bị co xuống `3,540 × 1,486 × 1,274 m` (`in_table_4_3 = 0,0%`, `E3 = 35,6%`), trong khi `Cyclist` ở cùng lô vẫn chuẩn `1,901 × 0,684 × 1,769 m` (`in4.3 = 96,7%`). |
| lo5 | **model** (không có lỗi cả lô) | Điểm yếu cố hữu của PointPillars: 0 `Truck`/`Bus`, `Car` hơi ngắn (`4,12 m`), box ma quanh xe ego (`d < 2,5 m`, 5 box) và `Pedestrian` quá dài/lơ lửng (`E3 = 30%`, `E2 = 70%`). |
| lo6 | **quy trình** (kèm lỗi **model**) | Toàn bộ 3 class bay cao đồng loạt ~`+0,45..+0,55 m` trên tất cả 6 frame (`Car dz_g = +0,518 m, E2 = 71,1%`; `Cyclist dz_g = +0,555 m, E2 = 67,8%`), đúng kiểu cộng nhầm offset trục Z khi xuất lô. |

## 4. So với Day 24

Đối chiếu với hồ sơ Vòng 1 Day 24 (`Day-24/.../ket-qua/member_report_v0.md`, 132 dòng lỗi):
1. **Lỗi thiếu `Truck`/`Bus` và đối tượng nhỏ (`E5 = 22,0%`, 29/132 dòng ở Day 24):** ở Day 24, tác giả và model bỏ sót nhiều vật thể như `Bus 5977` ở `s01f14` (28,1 m) và `Cyclist`/`Pedestrian` ở tầm trung. Sang Day 25, điểm yếu này lặp lại đúng bản chất trên cả 5 lô PointPillars (`lo1, lo3, lo4, lo5, lo6`): **0 box `Truck` và 0 box `Bus`** trên toàn bộ 30 frame, trong khi lô chuẩn `lo2` có `11 Truck` và `4 Bus`.
2. **Lỗi box ma gần cảm biến/xe dựng (`E6 = 9,1%`, 12/132 dòng ở Day 24) và đáy box lơ lửng (`E2 = 5,3%` ở Day 24):** ở Day 24 nhóm đã gặp PointPillars sinh box ngay tâm cảm biến (như `s01f14:p15` ở `d = 0,4 m`) và box bay cao (`s01f14:p6`, `dz = +1,05 m`). Ở Day 25, mẫu lỗi này tái diễn trên diện rộng: **30 box `Car` ở `d < 2,5 m`** quanh xe ego trên 5 lô PointPillars (vd `lo5 s02f33:p17`, `lo6 s05f41:p23`) và tỉ lệ `E2` nền ở mức `22–37%` ngay cả trên lô sạch `lo3, lo5` (đặc biệt ở tầm xa `30–50 m` và `Pedestrian` trên vỉa hè).
3. **Điểm khác biệt chính:** ở Day 24 phần lớn lỗi do thao tác gán tay (`E8 = 47,7%`, sót `occluded=1`), còn ở Day 25 các lỗi nghiêm trọng nhất là **lỗi quy trình cả lô** (`L-XY, L-YAW, L-SIZE, L-Z`) làm biến dạng hàng trăm box cùng lúc — nếu sửa bằng tay từng box như Day 24 sẽ không kịp ngân sách.

## 5. Chưa xem

- **Các box ngoài bán kính `50 m` của `lo2` (31 box):** bị loại khỏi phạm vi chấm và kiểm tra theo quy ước `MAX_RANGE = 50,0 m`.
- **Độ phủ bỏ sót vật (`E5`) toàn lô trên 36 frame:** script chỉ kiểm tra hình học trên các box đã có sẵn trong `prelabel.json`, không chạy detector độc lập nên chưa đo hết số vật thật bị sót trên từng frame (ngoài đối chiếu chéo `Truck`/`Bus` với `lo2`).
- **Thuộc tính che khuất `E8` (`occluded`) và `yaw` của `Pedestrian` (`n = 5–14`/lô):** không kiểm tra hàng loạt vì mật độ điểm trên người đi bộ quá đẳng hướng (không phân biệt hướng bằng PCA) và cần soi ảnh camera từng trường hợp.
