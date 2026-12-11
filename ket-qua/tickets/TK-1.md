# TK-1 · PointPillars bỏ sót hoàn toàn class Truck và Bus trên 5 lô

- **Mã:** TK-1
- **Batch:** lo1, lo3, lo4, lo5, lo6 (đối chiếu lo2)
- **Mức:** nang (nặng)
- **Trạng thái:** mở
- **Kiểu:** E5
- **Hiện tượng:** Cả 5 lô PointPillars (`lo1, lo3, lo4, lo5, lo6`, tổng 30 frame / 947 box) đều có **0 `Truck` và 0 `Bus`**, trong khi `lo2` (6 frame) ghi nhận tới **11 `Truck`** (8 trong 50 m) và **4 `Bus`** (2 trong 50 m).
- **Bằng chứng:** `check_setup.py --data data --counts` và `ket-qua/batch_report.json` cho thấy `n_truck = 0, n_bus = 0` trên `lo1, lo3, lo4, lo5, lo6`; tương ứng hoàn toàn với lỗi `E5` từng gặp ở Day 24 (`s01f14` thiếu `Bus 5977` ở cự ly 28,1 m).
- **Ví dụ:** Ở lô đối chiếu `lo2`, tồn tại rõ các xe tải/xe buýt lớn như `s04f12:p15` (`Bus`, d = 43,4 m, 12,36 × 2,94 × 3,04 m), `s05f28:p9` (`Bus`, d = 33,2 m), `s01f05:p8` (`Truck`, d = 21,9 m, 5,69 × 2,46 × 2,84 m); trong khi các lô PointPillars hoàn toàn trắng hai class này.
- **Tác động:** Mất toàn bộ nhãn phương tiện cỡ lớn (`Truck`, `Bus`), nếu Release trực tiếp vào tập huấn luyện hoặc kiểm thử sẽ gây sót nặng (`E5`) và đánh tụt recall nhóm xe tải/buýt.
- **Đề nghị:** Đội model kiểm tra lại threshold phân lớp, anchor size cho `Truck`/`Bus` (hoặc quy tắc `truck_l_min`/`bus_l_min` ở khâu hậu xử lý PointPillars) và bổ sung dữ liệu huấn luyện xe cỡ lớn.
- **Đã làm:** Giữ trạng thái đánh dấu trong báo cáo lỗi model (`model_defect_report.md`), không thể tự thêm hàng loạt bằng phép biến đổi hình học nên đưa vào phiếu lỗi bàn giao đội model.
