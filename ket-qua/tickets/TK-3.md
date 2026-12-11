# TK-3 · Box ma gần tâm xe ego (d < 2,5 m) và lỗi kích thước/độ cao trên Pedestrian

- **Mã:** TK-3
- **Batch:** lo1, lo3, lo4, lo5, lo6 (và 1 box ở lo2)
- **Mức:** chinh (đáng kể)
- **Trạng thái:** mở
- **Kiểu:** E6, E3, E2
- **Hiện tượng:** Model liên tục sinh box `Car` ma ngay tại vị trí xe thu dữ liệu (**30 box `d < 2,5 m`** trên 5 lô PointPillars, điểm tin cậy `0,35–0,51`), đồng thời class `Pedestrian` ở `lo5` có tỉ lệ sai kích thước `E3 = 30%` (chỉ `20%` nằm trong Bảng 4.3) và `E2 = 70%`.
- **Bằng chứng:** Thống kê trên 6 lô (`batch_report_sau_sua.json` và đối chiếu `lidar/*.bin`) phát hiện 31 box ở `d < 2,5 m`, lặp lại đúng lỗi `s01f14:p15` (`d = 0,4 m`) từng ghi nhận ở Day 24 T1; với `Pedestrian`, trung vị dài ở `lo5` lên tới `0,98 m` (vượt trần `0,90 m` của Bảng 4.3).
- **Ví dụ:** `lo1 s04f15:p17` (`Car`, d = `0,40 m`, `score = 0,509`, 605 điểm thân xe ego); `lo5 s02f33:p17` (`Car`, d = `0,42 m`, `score = 0,423`, 588 điểm); `lo6 s05f41:p23` (`Car`, d = `0,29 m`, 636 điểm); `lo5 s02f33:p4` (`Pedestrian`, d = 48,2 m, `1,43 × 0,66 × 1,81 m` — vượt quá giới hạn dài `0,9 m`).
- **Tác động:** Box ma nằm đè lên thân xe ego gây nguy hiểm nếu dùng trực tiếp cho bài toán tránh va chạm gần; các box `Pedestrian` phình kích thước làm sai lệch khoảng cách an toàn.
- **Đề nghị:** Lọc bỏ điểm thuộc vùng thân xe ego trước khi đưa vào voxel PointPillars (hoặc lọc hậu xử lý `d < 2,2 m`) và siết hậu xử lý kích thước theo Bảng 4.3 cho `Pedestrian`.
- **Đã làm:** Ghi nhận đầy đủ các ví dụ box ma gần ego và `Pedestrian` ngoại cỡ trong `model_defect_report.md` để đội model xử lý ở pipeline tiền/hậu xử lý.
