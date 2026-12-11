# Quyết định cho 6 batch · Nhóm 03200

Seed QC: `random.seed("03200")` · lệnh: `python scripts/qc_sample.py draw data --group 03200 --fixed ket-qua --out ket-qua/qc.csv` · số box: `60`

| Batch | Quyết định | Lỗi hàng loạt | Số lỗi `chinh` trong mẫu | Số lỗi `nang` | Nguyên nhân gốc | Số liệu |
|---|---|---|---:|---:|---|---|
| lo1 | **Release** | `L-XY` (đã sửa) | 1 | 0 | `quy trình` | `best_fix = (−0,40; +0,32) m` (`xy_log_gain = 0,533`); sau `--dx −0,40 --dy 0,38`: `L-NONE`, QC `0 nang, 1 chinh (E2 1/9)` |
| lo2 | **Release** | `L-NONE` | 1 | 0 | `model` | `Car 4,39 × 1,83 × 1,56 m`, `E2 = 11%`, `E6 = 0%`; QC `0 nang, 1 chinh (E3 1/9)` |
| lo3 | **Release** | `L-YAW` (đã sửa) | 1 | 2 | `quy trình` | `cyc_opp_collinear = 70,0%` (`114,6°`); sau `--class Cyclist --dyaw 3,1416`: `L-NONE`, QC `2 nang (E6, E1), 1 chinh (E2)` |
| lo4 | **Release** | `L-SIZE` (đã sửa) | 1 | 1 | `quy trình` | `Car 3,54 × 1,49 × 1,27 m` (`in4.3 = 0%`, `E3 = 35,6%`); sau `scale 1,176 --keep-base`: `4,16 × 1,75 × 1,50 m`, `L-NONE`, QC `1 nang (E6), 1 chinh (E2)` |
| lo5 | **Release** | `L-NONE` | 1 | 0 | `model` | `Car 4,12 × 1,74 × 1,50 m`, `E2 = 29%`, `E3 = 0%`; QC `0 nang, 1 chinh (E2 1/11)` |
| lo6 | **Release** | `L-Z` (đã sửa) | 1 | 0 | `quy trình` | `dz_ground_car = +0,518 m` (`E2 = 71,1%`), `dz_ground_cyc = +0,555 m`; sau `--dz −0,45`: `dz_car = +0,068 m`, `L-NONE`, QC `0 nang, 1 chinh (E2 1/9)` |

Luật quyết định nhóm dùng: giữ đúng luật trong README và ngưỡng `qc_sample.py`: sau khi sửa cả lô bằng `fix_lot.py` và xác minh bằng `batch_report_sau_sua.json` (cả 6 lô về `L-NONE`) cùng mẫu QC 60 box (tỉ lệ cùng một mã lỗi `chinh`/`nang` trên mọi lô đều ≤ `1/9 = 11,1%`, dưới ngưỡng lặp `30%`), cả 6 lô đều đủ điều kiện **Release**; các lỗi lẻ tự nhiên của model (thiếu `Truck`/`Bus`, box ma gần ego `d < 2,5 m`, `E2` cục bộ ở tầm xa) đã được lập phiếu `TK-1`–`TK-4` gửi đội model.
