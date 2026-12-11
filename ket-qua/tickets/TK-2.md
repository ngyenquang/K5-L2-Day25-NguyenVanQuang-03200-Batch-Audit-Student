# TK-2 · Box Car của PointPillars ngắn hơn chuẩn và sai độ cao / thiếu điểm ở tầm 15–50 m

- **Mã:** TK-2
- **Batch:** lo1, lo3, lo4, lo5, lo6
- **Mức:** chinh (đáng kể)
- **Trạng thái:** mở
- **Kiểu:** E2, E3, E6
- **Hiện tượng:** Ngay cả trên các lô không bị lỗi cả lô (`lo3, lo5`) và sau khi sửa lỗi cả lô, `Car` do PointPillars sinh ra có trung vị chiều dài chỉ **3,99–4,16 m** (ngắn hơn `4,39 m` của `lo2` và `4,42 m` chuẩn VF ~`0,3–0,4 m`) và tỉ lệ `E2` vẫn duy trì **32,3%–38,4%** across `< 50 m`, kèm **26 box `E6`** (< 5 điểm LiDAR) ở tầm `15–50 m`.
- **Bằng chứng:** `ket-qua/batch_report.json`, `ket-qua/batch_report_sau_sua.json`, `ket-qua/flags.csv` (trong `lo3` trước sửa, tỉ lệ box `Car` bị cờ tăng từ `13%` ở `< 15 m` và `14%` ở `15–30 m` lên **`36%` ở `30–50 m`**; trên 5 lô PP sau sửa có `142/370` box `E2` ở `15–30 m` và `125/387` box `E2` ở `30–50 m`).
- **Ví dụ:** `lo3 s03f45:p18` (`Car`, d = 33,0 m, `score = 0,9044`, chỉ có `3` điểm LiDAR — dính `E6`); `lo5 s01f18:p10` (`Car`, d = 34,4 m, `1` điểm); `lo6 s04f47:p14` (`Car`, d = 36,1 m, `2` điểm); `lo3 s03f14:p22` (`Car`, l = `3,83 m`).
- **Tác động:** Ảnh hưởng trực tiếp hơn 330 box `E2` và gần 30 box `E6` trong tổng `947` box của 5 lô PointPillars; box bị cắt ngắn phần đuôi khuất LiDAR và sai độ cao bánh xe nếu không hạ/căn lại.
- **Đề nghị:** Đội model bổ sung ground-plane snapping cho `z − h/2` theo địa hình cục bộ và điều chỉnh loss hồi quy chiều dài `l` với xe bị che khuất một mặt.
- **Đã làm:** Đã loại trừ lỗi hệ thống toàn lô bằng `fix_lot.py` (như `-0,45 m` ở `lo6`, `×1,176` ở `lo4`); các sai số lẻ theo từng box ở xa được ghi nhận trong phiếu này và `qc.csv`.
