# Báo cáo cá nhân · Day 25

- **Họ và tên:** Nguyễn Văn Quang
- **MSSV:** `03200`
- **Mã vai:** `P1`
- **Nhóm / Lớp:** `03200` · `K5-L2`
- **Phần việc chính:** Lập kế hoạch kiểm định (T1–T2), Vòng 1 đọc báo cáo script (`lo1`, `lo2`), Vòng 2 mở box và sửa (`lo5`, `lo6`), Vòng 3 xác minh sau sửa (`lo3`, `lo4`) và kiểm chéo (`lo2`), chủ trì rút mẫu QC 60 box (`random.seed("03200")`) & quyết định (T6), điều phối các mốc Git (`lock-d25`, `submit-d25`).
- **Ngân sách soi cá nhân đã dùng:** `14` lượt `opened=Y` (Vòng 2: 3 box `lo5` + 3 box `lo6`; Vòng 3: 2 box `lo2` + 3 box `lo3` + 3 box `lo4`).

---

## 1. Phiếu cá nhân (T1, T4 và tự đối chiếu)

| Phần | Kết luận của tôi | Dấu hiệu tôi nhìn thấy | Cần xem thêm gì, làm gì tiếp |
| --- | --- | --- | --- |
| T1 · Frame đo mốc đối chiếu (`s01f14`) | Pre-label tiết kiệm **33,8%–60,0%** công sửa (`4,4` vs `11,0` trên `t1_final`; `5,3` vs `8,0` trên `day24_v1`), chỉ đáng tin ở `Car < 26 m, pp_score ≥ 0,80`. | `p1, p2, p4` (`score ≥ 0,82`, `< 20 m`) giữ nguyên 100%; ngược lại `p6` bay cao `+1,05 m`, `p15` là box ma ngay gốc ego (`d = 0,4 m`), `p8` Pedestrian ma ở `29,3 m`. | Ghi ngưỡng tin cậy vào kế hoạch T2 và lưu ý mẫu lỗi box ma gần ego / thiếu `Bus` cho T5. |
| Lô của tôi ở vòng 1 (`lo1`, `lo2`) | `lo1` bị lỗi cả lô **`L-XY`**; `lo2` sạch (**`L-NONE`**). | `lo1`: `batch_rule_xy` báo `best_fix = (-0,40; +0,32) m`, `xy_log_gain = 0,533`. `lo2`: `Car` `4,39 × 1,83 × 1,56 m`, `dz_g = +0,079 m`, `E2 = 11%`, `E6 = 0%`. | Chuyển `lo1`, `lo2` sang `P2` mở soi xác nhận ở Vòng 2. |
| Lô của tôi ở vòng 2 (`lo5`, `lo6`) | `lo5` sạch (**`L-NONE`**); `lo6` bị lỗi cả lô **`L-Z`** (toàn lô bay cao ~`+0,45..+0,52 m`), đã sửa bằng `--dz -0.45`. | `lo5`: soi `s01f18:p26` (`Car`, 2.118 điểm, `dz_g = +0,199 m`) và 2 `Cyclist` (`s04f58:p10`, `s05f19:p23`) khớp camera. `lo6`: `Car` `s01f43:p19` (`+0,557 m`), `p10` (`+0,526 m`), `Cyclist` `p23` (`+0,549 m`) đều lơ lửng; sau `--dz -0.45` số điểm trong box đều tăng (`2.132 → 2.455`, `1.357 → 1.569`, `354 → 528`). | Chuyển `lo5`, `lo6` sang `P2` xác minh chéo ở Vòng 3; không sửa `lo5`. |
| Lô của tôi ở vòng 3 (`lo3`, `lo4`, kiểm chéo `lo2`) | Phép sửa `lo3` (`--class Cyclist --dyaw 3.1416`) và `lo4` (`--class Car --scale-l/w/h 1.176 --keep-base`) đều đạt; `lo2` sạch. | `lo3`: `s03f14:p25` (`yaw = 7,0°` đồng chiều `Car p4 = 9,8°`), `s05f24:p9`, `s01f33:p9` đều đúng hướng. `lo4`: `s04f27:p7` tăng `1.086 → 2.490` điểm (`4,61 × 1,85 × 1,45 m`), `s04f07:p6` tăng `2.424 → 4.423` điểm. `lo2`: `s05f28:p8` (2.320 điểm) và `s01f44:p19` (cam07) đạt chuẩn. | Chạy `batch_report_sau_sua.json` (6/6 `L-NONE`), rút mẫu QC 60 box (`seed="03200"`), chốt `Release` cả 6 lô. |
| Một cảnh báo của script mà tôi cho là nhầm | Cảnh báo `L-XY` ở bản script thử nghiệm đầu tiên trên `lo2` (`median_dxy_car = 0,465 m`). | Tia LiDAR chỉ quét mặt xe hướng về ego làm tâm điểm bên trong box lệch về phía trước (`du ≈ -0,42 m`), không phải khung box bị dịch. | Đổi sang tiêu chí độ tăng điểm phi-mặt-đất khi dịch khung (`xy_log_gain ≥ 0,25`) để loại cảnh báo giả trên `lo2`. |
| Một box tôi định giữ nguyên nhưng xem kỹ lại phải sửa / lưu ý | Nhóm `Car` trong `lo6` ở góc nhìn từ trên xuống (BEV) trông khớp thân xe hoàn toàn (`s01f43:p19`, `score = 0,932`), rất dễ tưởng là đúng nếu không chuyển góc nhìn bên. | Khi xoay góc nhìn bên và đối chiếu `ground_z`, đáy box bay cao `+0,557 m` trên không (và lặp ở `71,1%` box `Car` toàn lô). | Luôn kiểm tra góc nhìn bên và chỉ số `base − ground_z` trước khi kết luận lô sạch. |

**Một điều tôi đổi hoặc vẫn còn phân vân sau khi tự đối chiếu:**
Ban đầu trước khi chạy script, tôi nghi `lo2` có nguy cơ lỗi cả lô vì là lô duy nhất có `Bus`/`Truck` và ít `Car` nhất (`82` box), nhưng sau khi đối chiếu số liệu (`Car` `4,39 × 1,83 × 1,56 m`, `E2 = 11%`, `E6 = 0%`) và soi 5 box Vòng 2–3, tôi đổi sang kết luận `lo2` là lô sạch (`L-NONE`). Điểm còn phân vân sau khi khóa `lock-d25` là 30 box `Car` ma gần thân xe ego (`d < 2,5 m`) trên 5 lô PointPillars chưa được lọc tự động ở T4 nên vẫn xuất hiện rải rác ở QC (`E6` trên `lo3`, `lo4`); nhóm đã tách sang phiếu `TK-3` cho đội model.

---

## 2. Exit ticket

1. **Lỗi cả lô của lô khác lỗi một box thế nào? Nêu một mã `L-*` và một số đo đủ để người khác xác minh kết luận của bạn.**
   - **Khác biệt:** Lỗi một box (`E1`–`E8`) xuất hiện rời rạc trên từng vật thể cụ thể (ví dụ 1 box ma `E6` ở xa hay 1 xe bị che khuất sai độ cao) do giới hạn tự nhiên của model hoặc nhiễu cục bộ; trong khi **lỗi cả lô (`L-*`)** là sai lệch hệ thống lặp lại cùng kiểu, cùng chiều trên phần lớn hoặc toàn bộ một class (hay toàn lô) qua nhiều frame, thường sửa được bằng một phép biến đổi hình học đồng loạt (`fix_lot.py`).
   - **Ví dụ và số đo xác minh:** Mã **`L-Z`** trên **`lo6`** — trong `ket-qua/batch_report.json`, trung vị độ lệch đáy box so với mặt đường cục bộ của `Car` là `median_dz_ground_car = +0,518 m` (`n_ground = 117`, `e2_rate_car = 71,1%`, `median_base_car = −1,230 m` so với tham chiếu `−1,74 m`) và `Cyclist` là `median_dz_ground_cyclist = +0,555 m` (`e2_rate_cyclist = 67,8%`), chênh lệch hẳn so với lô sạch `lo2` (`+0,079 m`, `E2 = 11%`) và `lo5` (`+0,143 m`, `E2 = 29%`). Người khác chạy `python src/batch_checks.py data` sẽ tái lập đúng số đo này.

2. **Sau một phép sửa, bằng chứng nào cho bạn giữ hay hoàn tác? Nêu một chỉ số trước và sau sửa, và cách xác minh trên box khác.**
   - **Tiêu chí giữ hay hoàn tác:** Chỉ **giữ** phép sửa khi: (a) chạy lại `batch_checks.py --fixed ket-qua` cho thấy lô hết cảnh báo cả lô (về `L-NONE`) và các chỉ số lệch về gần chuẩn/lô sạch mà không phát sinh lỗi mới; (b) xác minh trực tiếp trên **≥ 2 box khác** với các box đã mở ở Vòng 2 xác nhận khung ôm khít điểm LiDAR/mặt đường/hướng thực tế. Nếu chỉ số xấu đi hoặc lỗi nặng tăng lên thì phải **hoàn tác** ngay (xóa bản thử khỏi `ket-qua/`).
   - **Ví dụ chỉ số trước/sau & xác minh trên box khác:** Ở **`lo6`** sau lệnh `--dz -0.45`, `median_dz_ground_car` giảm từ **`+0,518 m` → `+0,068 m`**, `e2_rate_car` giảm từ **`71,1%` → `27,0%`**, và báo cáo `batch_report_sau_sua.json` chuyển từ `L-Z` về **`L-NONE`**. Ở Vòng 3, nhóm mở xác minh trên **3 box khác** (`s04f47:p5`, `s04f47:p8`, `s01f43:p7` — khác hẳn 3 box `s01f43:p19, p10, p23` ở Vòng 2): cả 3 box đều hạ sát mặt đường (`dz_g` từ `+0,490 → +0,040 m`, `+0,603 → +0,153 m`, `+0,560 → +0,110 m`) và số điểm LiDAR trong box đều tăng (`1.506 → 1.756`, `2.380 → 2.745`, `151 → 192`), đủ bằng chứng để giữ phép sửa.

3. **Nếu lô sau sửa chỉ còn 7 box đủ điều kiện QC, nhóm chọn quyết định gì và ghi ở đâu?**
   - Vì lô có **dưới 8 box** đủ điều kiện QC (trong bán kính ngang 50 m), nhóm vẫn kiểm tra **toàn bộ 7 box** đó (lệnh `qc_sample.py draw` sẽ tự bù thêm từ các lô khác cho đủ tổng 60 box), bắt buộc chọn quyết định **`Hold`** và **giữ nguyên `Hold` đến lúc nộp bài**.
   - Ghi rõ lý do thiếu mẫu vào trường **`"qc_shortfall"`** của lô đó trong **`ket-qua/diagnosis.json`** (ví dụ: `"qc_shortfall": "Còn 7 box trong bán kính 50 m sau sửa"`), đồng thời ghi `root_cause` hợp lệ (`nhãn`, `model`, `cảm biến` hoặc `quy trình`) trong `diagnosis.json` và giải thích chi tiết trong **`ket-qua/decision.md`**.
