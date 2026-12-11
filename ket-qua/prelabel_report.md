# Pre-label có tiết kiệm công không · Nhóm 03200

Frame Day 24 đã đo: `s01f14` · bản CSV sau khi sửa: `local/t1_final.csv` (đối chiếu với bản kiểm cuối `local/day24_v1.csv`) · lệnh: `python scripts/prelabel.py cost ... --frame s01f14`

| So sánh | Giữ nguyên | Sửa | Xóa | Thêm | Công sửa (0,3·xóa + 1·thêm + 0,5·sửa) |
|---|---:|---:|---:|---:|---:|
| pre-label → bản bạn sửa (`t1_pre` → `t1_final`) | 8 | 2 | 8 | 1 | **4,4** |
| pre-label → Day 24 v1 (`t1_pre` → `day24_v1`) | 5 | 2 | 11 | 1 | **5,3** |
| bản bạn sửa → Day 24 v1 (`t1_final` → `day24_v1`) | 8 | 0 | 3 | 0 | **0,9** |

Vẽ mới toàn bộ tốn 1 × số box (`11` với `t1_final`, `8` với `day24_v1`). Sửa pre-label tiết kiệm được: **60,0%** công so với vẽ mới theo `t1_final` (4,4 vs 11,0) và **33,8%** so với `day24_v1` (5,3 vs 8,0). Dù điểm tin cậy thấp sinh nhiều box ma cần xóa (`0,3`/box), vẫn giữ nguyên được 5–8 box tốt mà không phải vẽ lại từ đầu.

Một lỗi `checks.py` bắt được: `p6` (`Car`, `pp_score = 0,6755`, d = 36,2 m) bị cờ `E2` từ `R_DAY` vì đáy box lơ lửng (`z = 0,0907 m`, phải hạ `dz = -1,047 m` trong `day24_v1`); tương tự `p16` (`Cyclist`) cũng bị `R_DAY` bắt `E2` (cần nâng `dz = +0,456 m`). · Một lỗi nó bỏ sót: thiếu hoàn toàn `Bus` ở d = 28,1 m (box `5977` phải thêm mới trong `day24_v1`, `checks.py` không bắt được `E5`) và các box ma có sẵn ≥ 5 điểm LiDAR gần mặt đất như `p7` (`Car`, d = 38,7 m), `p8` (`Pedestrian`, d = 29,3 m), `p9` (`Car`, d = 31,9 m) không bị gắn cờ nào nhưng đều phải xóa ở bản cuối.

## 3 box tôi tin

| Frame | box_id | Class | pp_score | Vì sao tin |
|---|---|---|---:|---|
| `s01f14` | `p1` | Car | 0,9585 | Gần (14,9 m), 604 điểm LiDAR, 0 cờ từ `checks.py`, giữ nguyên hoàn toàn ở cả `t1_final` và `day24_v1`. |
| `s01f14` | `p2` | Car | 0,8959 | Rất gần (3,5 m), 2.995 điểm LiDAR dày đặc, kích thước/độ cao chuẩn, giữ nguyên ở cả `t1_final` và `day24_v1`. |
| `s01f14` | `p4` | Car | 0,8222 | Cự ly 19,8 m với 324 điểm LiDAR, 0 cờ từ `checks.py`, tâm và hướng khớp chuẩn nên được giữ nguyên ở `day24_v1`. |

## 3 box tôi không tin

| Frame | box_id | Class | pp_score | Vì sao không tin |
|---|---|---|---:|---|
| `s01f14` | `p6` | Car | 0,6755 | Bị `checks.py` gắn cờ `E2 (R_DAY)`: tâm box ở `z = 0,0907 m` (bay cao hơn mặt đường `1,047 m`), chỉ có 20 điểm ở xa 36,2 m. |
| `s01f14` | `p15` | Car | 0,4347 | Đặt ngay tâm cảm biến (`d = 0,4 m`, `x = -0,42`, `y = -0,15`), nhận nhầm điểm thân xe thu dữ liệu (ego) thành `Car`, bị `R_DAY` bắt `E2` và phải xóa. |
| `s01f14` | `p8` | Pedestrian | 0,6339 | Ở xa 29,3 m chỉ có 35 điểm, không có cờ từ `checks.py` nhưng thực tế là box ma và bị xóa hoàn toàn ở `t1_final` và `day24_v1`. |

Tôi tin model ở **class `Car` trong phạm vi < 26 m khi `pp_score ≥ 0,80`** (`p1`–`p4` đều đạt ngưỡng này và giữ nguyên 100% ở `day24_v1`). Ngược lại, các dự đoán `pp_score < 0,68`, khoảng cách `> 28 m`, hoặc `Cyclist`/`Pedestrian` ở xa và box ngay gốc tọa độ `d < 1 m` cần mở kiểm tra hoặc loại bỏ.

> Ghi chú nguồn đối chiếu T1: thực hiện trên dữ liệu Day 24 L2 đã lưu của nhóm (`local/t1_pp.json` trích frame `s01f14` từ `pp_L2.json`, `local/t1_final.csv` từ `r1_L2_T.csv`, `local/day24_v1.csv` từ `r1_L2_K2.csv`); có thể chạy lại ngay nếu Coach chỉ định frame hoặc file CSV khác trên lớp.
