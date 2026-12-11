# TEAM · Day 25

- Mã nhóm: 03200
- Lớp: K5-L2

Mỗi người có một mã vai `P1` … `P3`; dùng đúng mã này trong mọi nhật ký. T4 có 3 vòng, sau mỗi vòng lô chuyển sang người kế tiếp, nên mỗi lô qua 3 người. `lo1` … `lo6` trong bảng là 6 lô; số lô trong ô là lô bạn phụ trách ở vòng đó.

## Thành viên

Mỗi người một dòng. Giữ nguyên cột MSSV vì `labkit` đối chiếu cột này với tên tệp báo cáo cá nhân.

| MSSV | Họ và tên | Mã vai | Phần việc |
| --- | --- | --- | --- |
| 03200 | Nguyễn Văn Quang | P1 | Kế hoạch (T1–T2), QC & quyết định (T6), điều phối mốc Git (`lock-d25`, `submit-d25`) |
| 03043 | Lê Việt Long | P2 | Script đo & sửa lô (`batch_checks.py`, `fix_lot.py`, T3–T4), số liệu slide |
| 03063 | Phạm Tiến Phát | P3 | Nhật ký soi/sửa & ngân sách 40 lượt (T4), báo cáo lỗi model & phiếu lỗi (T5), QC chéo & slide |

## Chia vòng

**Nhóm 3 người**

| Vòng | P1 | P2 | P3 |
| --- | --- | --- | --- |
| 1 · Đọc báo cáo script | lo1, lo2 | lo3, lo4 | lo5, lo6 |
| 2 · Mở box và sửa | lo5, lo6 | lo1, lo2 | lo3, lo4 |
| 3 · Xác minh sau sửa | lo3, lo4 | lo5, lo6 | lo1, lo2 |

| Vai trò | Thành viên |
| --- | --- |
| Phụ trách hướng dẫn: kế hoạch, mã lỗi, luật quyết định, nguyên nhân gốc | Nguyễn Văn Quang (P1) |
| Phụ trách script: `batch_checks.py`, `fix_lot.py` | Lê Việt Long (P2) |
| Phụ trách nhật ký: nhật ký mở box và sửa, ngân sách, báo cáo lỗi model, phiếu lỗi | Phạm Tiến Phát (P3) |
| Phụ trách QC: QC ≥ 60 box, `qc.csv`, `decision.md` | Nguyễn Văn Quang (P1) chủ trì; cả nhóm QC chéo |
| Điều phối chung: nhắc giờ, đổi vòng, tên tệp, slide | Nhóm 3 người kiêm nhiệm (P1 nhắc mốc & Git, P2 số liệu, P3 slide) |

Làm lô nào thì ngồi máy giữ task của lô đó; máy chung giữ đủ 6 lô (xem [RULES](RULES.md)). Mỗi người ghi một quyết định mình đã đổi sau khi mở box, đưa vào slide 4.
