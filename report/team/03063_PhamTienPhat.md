# Báo cáo cá nhân · Day 25

- **Họ và tên:** Phạm Tiến Phát
- **MSSV:** `03063`
- **Mã vai:** `P3`
- **Nhóm / Lớp:** `03200` · `K5-L2`
- **Phần việc chính:** Quản lý nhật ký mở box & sửa ([audit_log.csv](../../ket-qua/audit_log.csv), [fix_log.csv](../../ket-qua/fix_log.csv)) và ngân sách 40 lượt soi, Vòng 1 đọc báo cáo script (`lo5`, `lo6`), Vòng 2 mở box và sửa (`lo3`, `lo4`), Vòng 3 xác minh sau sửa (`lo1`), viết báo cáo lỗi model ([model_defect_report.md](../../ket-qua/model_defect_report.md)) và 4 phiếu lỗi (`TK-1`–`TK-4`), QC chéo & chuẩn bị slide.
- **Ngân sách soi cá nhân đã dùng:** `9` lượt `opened=Y` (Vòng 2: 3 box `lo3` + 3 box `lo4`; Vòng 3: 3 box `lo1`).

---

## 1. Phiếu cá nhân (T1, T4 và tự đối chiếu)

| Phần | Kết luận của tôi | Dấu hiệu tôi nhìn thấy | Cần xem thêm gì, làm gì tiếp |
| --- | --- | --- | --- |
| T1 · Frame đo mốc đối chiếu (`s01f14`) | Dùng pre-label giúp tiết kiệm công rõ rệt (`60,0%` theo `t1_final`, `33,8%` theo `day24_v1`), nhưng phải cẩn trọng với lỗi bỏ sót `Bus` và box ma điểm tin cậy thấp. | Giữ nguyên được 5–8 box tốt (`p1`–`p4`), phải xóa 8–11 box ma (`p7, p8, p9, p15`) và thêm mới `Bus 5977` ở `28,1 m`. | Đối chiếu lại đúng các mẫu lỗi này (`E5 Truck/Bus`, `E6 ego`) khi tổng hợp T5 cho 6 lô Day 25. |
| Lô của tôi ở vòng 1 (`lo5`, `lo6`) | `lo5` sạch (**`L-NONE`**); `lo6` bị lỗi cả lô **`L-Z`**. | `lo5`: `Car` `4,12 × 1,74 × 1,50 m`, `dz_g = +0,143 m`, `E2 = 29%`, `E3 = 0%`. `lo6`: `Car dz_g = +0,518 m` (`E2 = 71,1%`), `Cyclist dz_g = +0,555 m` (`E2 = 67,8%`). | Chuyển `lo5`, `lo6` sang `P1` mở box kiểm chứng và sửa ở Vòng 2. |
| Lô của tôi ở vòng 2 (`lo3`, `lo4`) | `lo3` bị **`L-YAW`** toàn bộ `Cyclist` (đã sửa `--class Cyclist --dyaw 3.1416`); `lo4` bị **`L-SIZE`** toàn bộ `Car` (đã sửa `--class Car --scale-l/w/h 1.176 --keep-base`). | `lo3`: mở ảnh `cam08` tại `s03f45` xác nhận `p2` (`yaw = 173,6°`) và `p34` (`174,8°`) đều ngược đầu 180°, `s03f14:p17` lệch `−177,1°` so với `Car p4`. `lo4`: 3 box `Car` (`s03f52:p13`, `s02f06:p12`, `s03f52:p14`) đều co nhỏ ~`0,85×` dưới thân xe; sau scale điểm tăng mạnh (`251 → 1.333`, `216 → 661`, `315 → 569`). | Xuất `lo3_fixed.json` và `lo4_fixed.json`, ghi `fix_log.csv`, chuyển `P1` xác minh ở Vòng 3. |
| Lô của tôi ở vòng 3 (`lo1`) | Phép sửa `lo1` (`--dx -0.40 --dy 0.38`) đạt yêu cầu, giữ `lo1_fixed.json`. | Soi 3 box mới (`s01f29:p33`, `s05f39:p29`, `s05f39:p24`): mật độ điểm trong box đều tăng vọt (`1.113 → 1.760`, `139 → 852`, `211 → 382`) và khung khớp chặt thân vật thể. | Tổng hợp `audit_report.py` (`34/40` lượt, dư 6 lượt) và hoàn thiện T5 (`model_defect_report.md` + `TK-1`–`TK-4`). |
| Một cảnh báo của script mà tôi cho là nhầm | Cảnh báo `L-Z` / `L-SIZE` trên mẫu nhỏ `Pedestrian` (`n = 5–10` ở `lo3, lo4, lo5`) ở phiên bản script đầu tiên. | Người đi bộ đi trên vỉa hè cao hơn mặt đường (độ cao đáy tham chiếu `−1,46 m` so với `Car −1,74 m`) và mẫu chỉ có 5–10 box nên rất dễ vượt ngưỡng thống kê giả. | Yêu cầu ngưỡng mẫu tối thiểu `n ≥ 10` (`L-Z`) / `n ≥ 12` (`L-SIZE`) và cộng bù độ cao vỉa hè theo `REF_BASE`. |
| Một box tôi định giữ nguyên nhưng xem kỹ lại phải sửa / lưu ý | Các box `Cyclist` trong `lo3` (`s03f45:p2`, `p34`) nhìn trên point cloud LiDAR khớp kích thước và trục dọc hoàn hảo, ban đầu rất dễ tưởng là đúng. | Chỉ khi bật ảnh camera `cam08` đối chiếu đầu xe máy điện/xe đạp thực tế mới thấy mũi tên `yaw` quay ngược hẳn `180°`. | Với mọi dấu hiệu `L-YAW` của `Cyclist`, luôn bắt buộc xác nhận bằng ảnh camera chứ không chỉ nhìn hình hộp LiDAR. |

**Một điều tôi đổi hoặc vẫn còn phân vân sau khi tự đối chiếu:**
Trước khi làm T5, tôi cho rằng tỉ lệ `E2` cao (`22%–37%`) trên các lô PointPillars như `lo5` có thể là dấu hiệu của một lỗi `L-Z` nhẹ. Tuy nhiên, khi lập bảng so sánh `class × khoảng cách × lô` và đối chiếu với `lo2` (`E2 = 11%`) cùng kinh nghiệm Day 24, tôi đổi nhận định: đó là sai số nền tự nhiên của model ở tầm xa (`15–50 m`) chứ không phải lỗi cả lô, nên giữ `lo5` ở `Release` và tách thành phiếu `TK-2` thay vì dịch `dz` gây hỏng vùng gần. Điểm còn phân vân là chưa kịp đo toàn diện tỉ lệ bỏ sót vật `E5` bằng mắt trên tất cả 36 frame.

---

## 2. Exit ticket

1. **Lỗi cả lô của lô khác lỗi một box thế nào? Nêu một mã `L-*` và một số đo đủ để người khác xác minh kết luận của bạn.**
   - **Khác biệt:** Lỗi một box chỉ xảy ra đơn lẻ trên một vài đối tượng cá biệt (như 1 box `Bus` ngắn ở `lo2 s05f28:p9` hay 1 box ma `E6` ở xa), không thể sửa bằng một phép biến đổi chung; ngược lại, lỗi cả lô (`L-*`) là sai lệch hệ thống đồng nhất lặp trên phần lớn hoặc toàn bộ một class/lô qua nhiều frame (ví dụ do lỗi quy trình xuất dữ liệu) và có thể phát hiện bằng thống kê cả lô rồi sửa đồng loạt.
   - **Ví dụ và số đo xác minh:** Mã **`L-SIZE`** trên **`lo4`** (class `Car`) — trong `ket-qua/batch_report.json`, trung vị kích thước `Car` của `lo4` chỉ là **`3,540 × 1,486 × 1,274 m`** (`n = 135`), tỉ lệ nằm trong Bảng 4.3 là **`in_table_4_3_car = 0,0%`**, tỉ lệ cờ `e3_rate_car = 35,6%` (trong khi `Cyclist` cùng lô vẫn chuẩn `96,7%`, và `Car` ở `lo2`/`lo5` đạt `4,39 m` / `4,12 m`, `E3 ≤ 2%`). Mọi người đều có thể tái lập đúng các con số này bằng `python src/batch_checks.py data`.

2. **Sau một phép sửa, bằng chứng nào cho bạn giữ hay hoàn tác? Nêu một chỉ số trước và sau sửa, và cách xác minh trên box khác.**
   - **Tiêu chí giữ hay hoàn tác:** Giữ phép sửa khi: (1) chạy lại `batch_checks.py --fixed ket-qua` cho thấy lô không còn cờ `L-*` (về `L-NONE`) và các chỉ số lệch giảm mạnh về mức chuẩn của lô sạch; (2) mở xác minh độc lập ít nhất **2 box khác** Vòng 2 xác nhận cải thiện thực tế trên point cloud/camera (và không làm phát sinh lỗi mới). Nếu chỉ số xấu đi hoặc lỗi nặng tăng lên thì hoàn tác ngay.
   - **Ví dụ chỉ số trước/sau & xác minh trên box khác:** Với **`lo4`** sau phép sửa `--class Car --scale-l 1.176 --scale-w 1.176 --scale-h 1.176 --keep-base` (`lo4_fixed.json`), trung vị `Car` tăng từ **`3,540 × 1,486 × 1,274 m` → `4,16 × 1,75 × 1,50 m`**, tỉ lệ trong Bảng 4.3 nhảy từ **`0,0%` → `64%`**, `e3_rate_car` giảm từ **`35,6%` → `1%`**, và trạng thái chuyển từ `L-SIZE` về **`L-NONE`**. Ở Vòng 3, `P1` mở xác minh trên **3 box khác** (`s04f27:p7`, `s04f07:p6`, `s03f52:p31` — khác 3 box Vòng 2): cả 3 đều ôm gọn thân xe, số điểm LiDAR trong box tăng mạnh (`1.086 → 2.490`, `2.424 → 4.423`, `832 → 1.274`) và đáy giữ sát mặt đường (`dz_g = +0,083 m`), khẳng định phép sửa đáng giữ lại.

3. **Nếu lô sau sửa chỉ còn 7 box đủ điều kiện QC, nhóm chọn quyết định gì và ghi ở đâu?**
   - Vì lô không đạt tối thiểu 8 box trong bán kính ngang 50 m, nhóm kiểm tra hết cả **7 box** hiện có (bù phần thiếu từ các lô khác cho đủ 60 box QC), bắt buộc chọn quyết định **`Hold`** và giữ nguyên **`Hold`** cho đến lúc nộp cuối.
   - Ghi rõ trường **`"qc_shortfall"`** trong mục của lô đó ở **`ket-qua/diagnosis.json`** (ví dụ `"qc_shortfall": "Còn 7 box trong bán kính 50 m sau sửa"`) cùng `root_cause` phù hợp, và ghi giải thích cụ thể trong **`ket-qua/decision.md`**.
