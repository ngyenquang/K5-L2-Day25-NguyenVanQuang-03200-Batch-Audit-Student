# TK-4 · Lỗi quy trình hậu xử lý/xuất pre-label gây lệch cả lô (L-XY, L-YAW, L-SIZE, L-Z) và thiếu pp_score

- **Mã:** TK-4
- **Batch:** lo1, lo3, lo4, lo6 (và thiếu score trên cả lo1, lo3, lo4, lo5, lo6)
- **Mức:** nang (nặng)
- **Trạng thái:** mở
- **Kiểu:** L-XY, L-YAW, L-SIZE, L-Z
- **Hiện tượng:** 4/6 lô mắc lỗi hệ thống cả lô do quy trình xuất/biến đổi nhãn (`lo1` dịch `dx = +0,40; dy = −0,38 m`, `lo3` đảo ngược yaw `Cyclist` `180°`, `lo4` thu nhỏ `Car` ~`0,85×`, `lo6` nâng cao toàn lô `+0,45..+0,52 m`), và **18/30 frame** của 5 lô PointPillars bị để `score = null`.
- **Bằng chứng:** `ket-qua/batch_report.json`, `ket-qua/fix_log.csv`, `ket-qua/audit_log.csv` (Vòng 2 và Vòng 3) cùng kiểm tra camera `lo3 s03f45 cam08` và `lo1/lo4/lo6` trên điểm LiDAR.
- **Ví dụ:** `lo1 s04f15:p1` (số điểm trong box nhảy từ `894 → 2.789` sau dịch); `lo3 s03f45:p2` (`Cyclist` ngược `180°` trên `cam08`); `lo4 s03f52:p13` (`3,84 × 1,52 × 1,16 m → 4,52 × 1,79 × 1,36 m`); `lo6 s01f43:p19` (`dz_g = +0,557 m → +0,107 m`).
- **Tác động:** Nếu không kiểm định lô mà Release, toàn bộ `220` box `lo1`, `38 Cyclist` `lo3`, `135 Car` `lo4` và `192` box `lo6` (tổng `585` box) sẽ hỏng nặng đồng loạt. Ngoài ra thiếu `score` trên một nửa số frame khiến người gán không lọc được box tin cậy thấp.
- **Đề nghị:** Đội model/pipeline khóa unit-test kiểm tra trục tọa độ (`dx, dy, dz, yaw`), hệ số scale trước khi đóng gói pre-label và đảm bảo luôn ghi `pp_score` cho mọi frame xuất ra.
- **Đã làm:** Nhóm đã sửa cả 4 lô bằng `scripts/fix_lot.py` (`lo1_fixed.json`, `lo3_fixed.json`, `lo4_fixed.json`, `lo6_fixed.json`) và xác nhận cả 6 lô về `L-NONE` trong `batch_report_sau_sua.json`.
