# Báo cáo cá nhân · Day 25

- **Họ và tên:** Lê Việt Long
- **MSSV:** `03043`
- **Mã vai:** `P2`
- **Nhóm / Lớp:** `03200` · `K5-L2`
- **Phần việc chính:** Thiết kế và hoàn thiện script đo cả lô ([src/batch_checks.py](../../src/batch_checks.py)), vận hành `scripts/fix_lot.py` (T3–T4), Vòng 1 đọc báo cáo script (`lo3`, `lo4`), Vòng 2 mở box và sửa (`lo1`, `lo2`), Vòng 3 xác minh sau sửa (`lo5`, `lo6`), tổng hợp số liệu cho slide.
- **Ngân sách soi cá nhân đã dùng:** `11` lượt `opened=Y` (Vòng 2: 3 box `lo1` + 3 box `lo2`; Vòng 3: 2 box `lo5` + 3 box `lo6`).

---

## 1. Phiếu cá nhân (T1, T4 và tự đối chiếu)

| Phần | Kết luận của tôi | Dấu hiệu tôi nhìn thấy | Cần xem thêm gì, làm gì tiếp |
| --- | --- | --- | --- |
| T1 · Frame đo mốc đối chiếu (`s01f14`) | Pre-label giảm mạnh công dựng hộp ở vùng gần (`Car < 26 m, score ≥ 0,80`), nhưng tạo nhiều box ma ở xa và ngay gốc ego (`p15`). | Công sửa `4,4` (vs vẽ mới `11,0`) trên `t1_final` và `5,3` (vs `8,0`) trên `day24_v1`; `checks.py` bắt được `E2` trên `p6, p16` nhưng bỏ sót `E5` (`Bus 5977`) và box ma `p7, p8, p9`. | Dùng các giới hạn hình học này để thiết kế quy tắc lọc nhiễu trong `src/batch_checks.py`. |
| Lô của tôi ở vòng 1 (`lo3`, `lo4`) | `lo3` bị lỗi cả lô **`L-YAW`** trên `Cyclist`; `lo4` bị lỗi cả lô **`L-SIZE`** trên `Car`. | `lo3`: `cyc_opp_collinear_rate = 7/10 (70,0%)`, `cyc_mean_ang_deg = 114,6°`. `lo4`: `Car` `median = 3,540 × 1,486 × 1,274 m`, `in_table_4_3 = 0,0%`, `e3_rate = 35,6%` (trong khi `Cyclist` vẫn đạt `96,7%`). | Chuyển `lo3`, `lo4` sang `P3` mở camera/LiDAR xác nhận ở Vòng 2. |
| Lô của tôi ở vòng 2 (`lo1`, `lo2`) | `lo1` bị lỗi cả lô **`L-XY`** (dịch toàn lô `dx = −0,40 m, dy = +0,38 m`); `lo2` sạch (**`L-NONE`**). | `lo1`: mở `s04f15:p1` (`Car`, d = 6,5 m), `s04f15:p22`, `s03f49:p7` (`Cyclist`) đều trượt lệch hẳn khỏi thân điểm LiDAR; sau dịch số điểm tăng mạnh (`894 → 2.789`, `200 → 919`, `158 → 438`). `lo2`: `s03f33:p4` (3.786 điểm, `dz_g = +0,110 m`) và `s01f44:p23` (`cam07` đúng hướng) đạt chuẩn; `s01f44:p8` chỉ là lỗi lẻ vỉa hè (`E2 nhe`). | Xuất `lo1_fixed.json`, chuyển `lo1` sang `P3` và `lo2` sang `P1` xác minh ở Vòng 3. |
| Lô của tôi ở vòng 3 (`lo5`, `lo6`) | `lo5` sạch (**`L-NONE`**); phép sửa `lo6` (`--dz -0.45`) đạt yêu cầu. | `lo5`: `s04f13:p12` (2.346 điểm) và `s01f18:p17` không có lỗi hệ thống. `lo6`: `s04f47:p5` (`dz_g +0,490 → +0,040 m`, điểm `1.506 → 1.756`), `s04f47:p8` (`+0,603 → +0,153 m`, `2.380 → 2.745`), `s01f43:p7` (`+0,560 → +0,110 m`, `151 → 192`). | Xác nhận giữ `lo6_fixed.json` và chạy `batch_checks.py --fixed ket-qua` cho cả 6 lô. |
| Một cảnh báo của script mà tôi cho là nhầm | Ở bản script thử nghiệm đầu tiên, ngưỡng `in_table_4_3 < 0,60` làm bật cờ nhầm `L-SIZE` trên `lo1` (`0,574`), `lo2` (`0,508`) và `lo6` (`0,531`). | PointPillars tự nhiên dự đoán `Car` hơi ngắn (`median l = 3,99–4,12 m`), nhiều box sát ngưỡng dưới `3,8 m` nhưng vẫn trong dung sai ±15% (`e3_rate` chỉ `0%–1,6%`). | Kết hợp `e3_rate > 30%` và `in_table_4_3 < 25%` + kiểm tra 2/3 chiều ngoài `[0,85; 1,15]` chuẩn `Car` → hết hoàn toàn báo nhầm. |
| Một box tôi định giữ nguyên nhưng xem kỹ lại phải sửa / lưu ý | `lo1 s04f15:p1` có `score = 0,935` và vẫn chứa 894 điểm LiDAR nên nếu chỉ lọc theo `E6` (`< 5` điểm) sẽ bị bỏ qua hoàn toàn. | Khi chạy tối ưu mật độ điểm phi-mặt-đất và soi trực tiếp LiDAR, khung bị dịch khoảng `0,5 m` so với cụm điểm thực tế; sau dịch `(-0,40; +0,38) m` số điểm tăng hơn 3 lần (`894 → 2.789`). | Không dùng mỗi `E6` để tìm `L-XY`; phải đo độ tăng điểm khi dịch khung (`xy_log_gain`). |

**Một điều tôi đổi hoặc vẫn còn phân vân sau khi tự đối chiếu:**
Trong quá trình viết `batch_rule_xy`, ban đầu tôi định đo trực tiếp độ lệch giữa tâm box và tâm điểm bên trong `points_in`, nhưng cách đó báo nhầm `lo2` (`median_dxy_car = 0,465 m`) vì LiDAR chỉ quét mặt trước xe. Chuyển sang tối ưu lưới mật độ điểm phi-mặt-đất (`xy_log_gain`) đã tách rạch ròi `lo1` (`0,533`) khỏi 5 lô còn lại. Điều tôi vẫn muốn cải thiện thêm là tách riêng ước lượng `(dx, dy)` theo hướng dọc/ngang xe để thu hẹp khoảng chênh nhỏ giữa `best_fix_dy = +0,32 m` và tham số áp dụng `+0,38 m`.

---

## 2. Exit ticket

1. **Lỗi cả lô của lô khác lỗi một box thế nào? Nêu một mã `L-*` và một số đo đủ để người khác xác minh kết luận của bạn.**
   - **Khác biệt:** Lỗi một box là sai số đơn lẻ trên một đối tượng cụ thể (do che khuất, tầm xa hoặc điểm thưa), không lặp lại đồng nhất trên toàn tập. Lỗi cả lô (`L-*`) là sai lệch có tính hệ thống (cùng hướng dịch, cùng hệ số co giãn hoặc cùng góc xoay) tác động lên toàn bộ một class hoặc cả lô qua nhiều frame, làm phân phối thống kê của lô lệch hẳn khỏi các lô khác.
   - **Ví dụ và số đo xác minh:** Mã **`L-XY`** trên **`lo1`** — trong `ket-qua/batch_report.json`, quy tắc `batch_rule_xy` đo phép dịch ngang tối ưu mật độ điểm phi-mặt-đất toàn lô là `best_fix_dx = −0,40 m, best_fix_dy = +0,32 m` (`best_fix_hypot = 0,512 m`) với độ tăng log điểm `xy_log_gain = 0,533` (vượt xa ngưỡng `0,25` và vượt hẳn các lô sạch), đồng thời cả 3 class đều lệch cùng hướng (`median_dx`: Car `−0,198 m`, Cyclist `−0,174 m`, Pedestrian `−0,199 m`). Người khác chạy lại `python src/batch_checks.py data` sẽ xác minh được ngay các số liệu này.

2. **Sau một phép sửa, bằng chứng nào cho bạn giữ hay hoàn tác? Nêu một chỉ số trước và sau sửa, và cách xác minh trên box khác.**
   - **Tiêu chí giữ hay hoàn tác:** Phép sửa chỉ được giữ khi báo cáo sau sửa (`batch_report_sau_sua.json`) gỡ sạch cờ `L-*` về `L-NONE`, các chỉ số định lượng (mật độ điểm trong box, tỉ lệ `E2`/`E3`/`E6`, trung vị hình học) cải thiện rõ rệt, và việc soi trực tiếp trên **≥ 2 box độc lập** (khác các box Vòng 2) xác nhận box ôm đúng vật thể. Nếu chỉ số xấu hơn bản gốc hoặc phát sinh cờ mới thì hoàn tác ngay.
   - **Ví dụ chỉ số trước/sau & xác minh trên box khác:** Ở **`lo1`** sau khi áp dụng `--dx -0.40 --dy 0.38` (`lo1_fixed.json`), trạng thái chuyển từ `L-XY` (`xy_log_gain = 0,533`, `E6_car = 9%`) về **`L-NONE`** (`E6_car = 4%`, `E6_cyc = 0%`, `E6_ped = 0%`). Khi `P3` kiểm chứng Vòng 3 trên **3 box khác hoàn toàn Vòng 2** (`s01f29:p33`, `s05f39:p29`, `s05f39:p24`), số điểm LiDAR nằm trong box đều tăng vọt (`1.113 → 1.760`, `139 → 852`, `211 → 382`), chứng minh khung đã ôm trọn thân xe/xe đạp.

3. **Nếu lô sau sửa chỉ còn 7 box đủ điều kiện QC, nhóm chọn quyết định gì và ghi ở đâu?**
   - Nhóm phải xem hết cả **7 box** của lô đó (mẫu QC sẽ bù thêm từ các lô khác để đủ tổng 60 box), chọn quyết định **`Hold`** và giữ nguyên **`Hold`** đến khi nộp bài.
   - Ghi trường **`"qc_shortfall"`** ngay trong mục của lô đó tại **`ket-qua/diagnosis.json`** (ví dụ `"qc_shortfall": "Còn 7 box trong bán kính 50 m sau sửa"`) kèm `root_cause` hợp lệ, và giải thích rõ số mẫu thực tế trong **`ket-qua/decision.md`**.
