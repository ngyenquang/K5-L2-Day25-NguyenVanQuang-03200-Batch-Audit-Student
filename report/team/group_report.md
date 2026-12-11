# Báo cáo nhóm · Day 25

- **Mã nhóm:** `03200`
- **Lớp / Level:** `K5-L2`
- **Nhiệm vụ:** Kiểm định 6 lô pre-label 3D LiDAR (`lo1`–`lo6`, 36 frame, tổng 1.092 box) với ngân sách tối đa 40 lượt mở box (`opened=Y`), phát hiện và sửa lỗi cả lô, lập báo cáo lỗi model + phiếu lỗi và ra quyết định `Release` / `Hold` / `Rework`.
- **Phân công chi tiết:** xem [TEAM.md](../../TEAM.md)
  - **P1 (`03200` · Nguyễn Văn Quang):** Kế hoạch (T1–T2), Vòng 1 `lo1, lo2`, Vòng 2 `lo5, lo6`, Vòng 3 `lo3, lo4`, kiểm chéo `lo2`, chủ trì QC & quyết định (T6), điều phối mốc Git (`lock-d25`, `submit-d25`).
  - **P2 (`03043` · Lê Việt Long):** Script đo & sửa lô (`src/batch_checks.py`, `fix_lot.py`, T3–T4), Vòng 1 `lo3, lo4`, Vòng 2 `lo1, lo2`, Vòng 3 `lo5, lo6`, số liệu slide.
  - **P3 (`03063` · Phạm Tiến Phát):** Nhật ký soi/sửa & quản lý ngân sách 40 lượt (T4), Vòng 1 `lo5, lo6`, Vòng 2 `lo3, lo4`, Vòng 3 `lo1`, báo cáo lỗi model & phiếu lỗi (T5), QC chéo & slide.

---

## 1. Bảng tổng hợp 6 batch

| Batch | Chẩn đoán ban đầu | Bằng chứng trước sửa | Phép sửa giữ lại (`fix_lot.py`) | Sau sửa (`batch_report_sau_sua.json`) | Kết quả QC (`qc.csv`, `n=60`, seed `"03200"`) | Quyết định | Nguyên nhân gốc |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `lo1` | **`L-XY`** (toàn lô) | `best_fix = (-0,40; +0,32) m`, `hypot = 0,512 m`, `xy_log_gain = 0,533`; soi 3 box Vòng 2 lệch cụm điểm (`s04f15:p1`: 894 → 2.789 điểm) | `--dx -0.40 --dy 0.38` (`lo1_fixed.json`, 220 box) | `L-NONE` (`E6_car`: 9% → 4%) | 9 box: `0 nang`, `1 chinh` (`E2 1/9 = 11,1%`) | **Release** | `quy trình` |
| `lo2` | **`L-NONE`** | `Car` `4,39 × 1,83 × 1,56 m`, `dz_g = +0,079 m`, `E2 = 11%`, `E3 = 2%`, `E6 = 0%`; 5 box soi + `cam07` khớp | Giữ nguyên pre-label gốc (`""`) | `L-NONE` | 9 box: `0 nang`, `1 chinh` (`E3 1/9 = 11,1%`) | **Release** | `model` |
| `lo3` | **`L-YAW`** (`Cyclist`) | `cyc_opp_collinear = 7/10 (70,0%)`, `mean_ang = 114,6°`; `cam08` (`s03f45:p2`, `p34`) xác nhận ngược 180° | `--class Cyclist --dyaw 3.1416` (`lo3_fixed.json`, 38 box) | `L-NONE` (`cyc_opp_collinear`: 70% → 30%) | 11 box: `2 nang` (`E6, E1`), `1 chinh` (`E2`, lặp max `1/11 = 9,1%`) | **Release** | `quy trình` |
| `lo4` | **`L-SIZE`** (`Car`) | `Car` `3,54 × 1,49 × 1,27 m`, `in_table_4_3 = 0,0%`, `E3 = 35,6%`; `Cyclist` vẫn chuẩn `96,7%` | `--class Car --scale-l/w/h 1.176 --keep-base` (`lo4_fixed.json`, 135 box) | `L-NONE` (`Car` `4,16 × 1,75 × 1,50 m`, `in4.3 = 64%`, `E3 = 1%`) | 11 box: `1 nang` (`E6`), `1 chinh` (`E2`, lặp max `1/11 = 9,1%`) | **Release** | `quy trình` |
| `lo5` | **`L-NONE`** | `Car` `4,12 × 1,74 × 1,50 m`, `dz_g = +0,143 m`, `E2 = 29%`, `E3 = 0%`; 5 box soi + `cam01/cam06` đúng hướng | Giữ nguyên pre-label gốc (`""`) | `L-NONE` | 11 box: `0 nang`, `1 chinh` (`E2 1/11 = 9,1%`) | **Release** | `model` |
| `lo6` | **`L-Z`** (toàn lô) | `Car dz_g = +0,518 m` (`E2 = 71,1%`), `Cyclist dz_g = +0,555 m` (`E2 = 67,8%`) | `--dz -0.45` (`lo6_fixed.json`, 192 box) | `L-NONE` (`Car dz_g = +0,068 m`, `E2 = 27%`) | 9 box: `0 nang`, `1 chinh` (`E2 1/9 = 11,1%`) | **Release** | `quy trình` |

---

## 2. Tóm tắt kết quả theo từng chặng & dẫn chứng

- **T1 · Đo mốc đối chiếu ([ket-qua/prelabel_report.md](../../ket-qua/prelabel_report.md)):** Đo trên frame Day 24 `s01f14` (không tiêu tốn ngân sách 6 lô). Sửa pre-label tốn công `4,4` (vs vẽ mới `11,0` trên `t1_final`, tiết kiệm **60,0%**) và `5,3` (vs `8,0` trên `day24_v1`, tiết kiệm **33,8%**). Kết luận: tin model ở `Car < 26 m` khi `pp_score ≥ 0,80`; cần loại/kiểm tra box ở `d > 28 m`, `pp_score < 0,68`, hoặc ngay gốc cảm biến (`d < 1 m`).
- **T2 · Kế hoạch & ngân sách ([ket-qua/audit_plan.md](../../ket-qua/audit_plan.md)):** Đã push trước mốc 15:00 (`58909d4`, 14:54), đề xuất 4 giả thuyết bác bỏ được (H1–H4) và phân bổ 40 lượt soi. Thực tế cả nhóm chỉ dùng **34/40 lượt** (`opened=Y` trong [ket-qua/audit_log.csv](../../ket-qua/audit_log.csv), còn dư 6 lượt; phân bổ `lo1:6, lo2:5, lo3:6, lo4:6, lo5:5, lo6:6`; theo vai `P1:14, P2:11, P3:9`).
- **T3 · Script đo cả lô ([src/batch_checks.py](../../src/batch_checks.py), [ket-qua/batch_report.json](../../ket-qua/batch_report.json), [ket-qua/flags.csv](../../ket-qua/flags.csv), [ket-qua/script_note.md](../../ket-qua/script_note.md)):** Viết 5 quy tắc lô (`batch_rule_base`, `batch_rule_size`, `batch_rule_xy`, `batch_rule_yaw`, `batch_rule_ghost`), bắt đúng 4/4 lô lỗi (`lo1 L-XY`, `lo3 L-YAW`, `lo4 L-SIZE`, `lo6 L-Z`) và 0 báo nhầm trên 2 lô sạch (`lo2`, `lo5`).
- **T4 · Mở box, sửa & xác minh ([ket-qua/audit_log.csv](../../ket-qua/audit_log.csv), [ket-qua/fix_log.csv](../../ket-qua/fix_log.csv), [ket-qua/batch_report_sau_sua.json](../../ket-qua/batch_report_sau_sua.json)):** Sửa 585 box trên 4 lô hỏng (`lo1_fixed.json`, `lo3_fixed.json`, `lo4_fixed.json`, `lo6_fixed.json`); tổng số cờ box giảm từ **516 → 395** và toàn bộ 6/6 lô về `L-NONE`. Mọi lô đã sửa đều được xác minh trên 3 box khác ở Vòng 3.
- **T5 · Báo cáo lỗi model & 4 phiếu lỗi ([ket-qua/model_defect_report.md](../../ket-qua/model_defect_report.md)):**
  - [TK-1.md](../../ket-qua/tickets/TK-1.md): PointPillars bỏ sót hoàn toàn `Truck`/`Bus` (0 box trên 30 frame của 5 lô PP vs 11 `Truck`, 4 `Bus` ở `lo2`).
  - [TK-2.md](../../ket-qua/tickets/TK-2.md): `Car` của PointPillars ngắn hơn chuẩn (`3,99–4,16 m` vs `4,39–4,42 m`) và nền `E2` cao (`32,3–38,4%`), kèm 26 box `E6` ở tầm 15–50 m.
  - [TK-3.md](../../ket-qua/tickets/TK-3.md): 30 box `Car` ma gần tâm xe ego (`d < 2,5 m`) và `Pedestrian` phình kích thước/lơ lửng (`lo5`: `E3 = 30%`, `E2 = 70%`).
  - [TK-4.md](../../ket-qua/tickets/TK-4.md): Lỗi quy trình xuất pre-label gây lệch 4 lô (`L-XY`, `L-YAW`, `L-SIZE`, `L-Z`) và thiếu `pp_score` trên 18/30 frame.
- **T6 · QC & Quyết định ([ket-qua/qc.csv](../../ket-qua/qc.csv), [ket-qua/decision.md](../../ket-qua/decision.md), [ket-qua/diagnosis.json](../../ket-qua/diagnosis.json)):** Kiểm định độc lập 60 box (`random.seed("03200")`, 9–11 box/lô trong 50 m), không lô nào có mã lỗi lặp vượt `11,1%` → khóa `Release` cả 6 lô ở tag `lock-d25`.
- **T7–T8 · Trình bày & Báo cáo cá nhân:** Slide tổng hợp tại [ket-qua/present.pdf](../../ket-qua/present.pdf), cùng 3 báo cáo cá nhân kèm Exit Ticket: [03200_NguyenVanQuang.md](03200_NguyenVanQuang.md), [03043_LeVietLong.md](03043_LeVietLong.md), [03063_PhamTienPhat.md](03063_PhamTienPhat.md).

---

## 3. Kết luận sau phản biện và điều nhóm bỏ sót

- **Giữ nguyên 6 quyết định `Release` (không tạo `verdict_revised.json`):** Sau khi rà soát lại bằng chứng ở `lock-d25`, cả 4 lô bị cài lỗi (`lo1`, `lo3`, `lo4`, `lo6`) đều đã được phát hiện đúng mã `L-*`, sửa bằng tham số nhất quán (`batch_report_sau_sua.json` về `L-NONE` 6/6) và xác minh chéo qua 12 box Vòng 3 + 60 box QC độc lập (lỗi lặp lớn nhất mỗi lô ≤ `1/9 = 11,1%`). Hai lô `lo2`, `lo5` sạch lỗi cả lô (`L-NONE`, 0 lỗi nặng trong QC). Các lỗi lẻ cố hữu của model (thiếu `Truck`/`Bus`, box ma gần ego, `E2` tầm xa) được tách rõ sang 4 phiếu `TK-1`–`TK-4` đúng luật quyết định.
- **Những điều nhóm bỏ sót / chưa kiểm trong buổi lab:**
  1. **Chưa đo định lượng độ phủ bỏ sót vật (`E5`) trên từng frame:** `batch_checks.py` chỉ kiểm tra hình học trên các box có sẵn nên chỉ phát hiện việc thiếu `Truck`/`Bus` qua đối chiếu chéo với `lo2`, chưa đếm được số vật thật bị sót trên 36 frame.
  2. **Chưa tự động lọc 30 box ma gần thân xe ego (`d < 2,5 m`) ở T4:** Dù đã phát hiện mẫu lỗi này ở T1 (`s01f14:p15`) và lập phiếu `TK-3`, nhóm chưa thêm bộ lọc hậu xử lý xóa các box đè lên thân xe ego (nên QC trên `lo3`, `lo4` vẫn còn gặp lỗi nặng `E6`).
  3. **Chưa kiểm tra thuộc tính che khuất (`E8`) và hướng (`yaw`) của `Pedestrian`:** Mật độ điểm người đi bộ đẳng hướng nên script không kiểm được và nhóm chỉ soi camera giới hạn trong ngân sách 34/40 lượt.
  4. **Biên độ dịch `dy` ở `lo1` (`+0,38 m` vs `best_fix_dy = +0,32 m`):** Tham số tối ưu lưới và tham số áp dụng chênh nhẹ `0,06 m` (vẫn nằm trong dung sai `0,15 m` và tăng mạnh mật độ điểm LiDAR trong box), nhưng nếu có bước quét lưới mịn hơn trên `Car + Cyclist` tách riêng thì ước lượng sẽ còn chặt hơn.
