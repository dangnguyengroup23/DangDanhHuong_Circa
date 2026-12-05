# Bài thực hành A05

Bài làm viết bằng **Python 3** (chỉ dùng thư viện chuẩn, không cần cài thêm package).

## Danh sách file
- `clean_orders.py`: Xử lý Bài 1, tạo `clean.csv`, `excluded.csv`, `summary.json`.
- `solve_problem_2.py`: Tính thanh toán ở bài 2.
- `solve_problem_3.py`: Tính thanh toán phiên bản ở bài 3.

## Cách chạy

```bash
# Bài 1
python3 clean_orders.py

# Bài 2 (v1) - đọc từ file hoặc stdin
python3 solve_problem_2.py sample_v1.json

# Bài 3 (v2) - đọc từ file hoặc stdin
python3 solve_problem_3.py sample_v2.json

```

---

## Bài 1: Kiểm tra và sửa báo cáo

**1. Các lỗi trong `report.txt`**
Báo cáo nháp cộng thẳng cả 50 dòng thành `24,470,150 VND` nên bị sai ở 4 chỗ:
- Tính trùng 5 đơn có cùng `order_id`: `O001`, `O002`, `O006`, `O012`, `O030`.
- Cộng cả 22 đơn không phải `COMPLETED` (`CANCELLED`, `PENDING`, `REFUNDED`).
- Không xử lý ngoại tệ: cộng thẳng `25 USD` (`O006`) như `25 VND` thay vì nhân `24,500`, và cộng cả `200 EUR` (`O024` - không hỗ trợ).
- Cộng số âm `-100` (`O018`) và bỏ qua dòng thiếu số tiền (`O012` dòng 12).

**2. Kết quả sau khi làm sạch**
- Có **20 đơn hợp lệ**, tổng doanh thu **`9,582,500 VND`**.
- Khách có doanh thu cao nhất là **`C02`** (`2,290,000 VND`), tiếp theo là `C07` (`1,792,500 VND`) và `C03` (`1,620,000 VND`).

**3. Về lợi nhuận và phân bổ ngân sách ưu đãi**
Không thể kết luận `C02` là khách có lợi nhuận cao nhất hay nên dồn hết ngân sách ưu đãi cho khách này. Dữ liệu hiện chỉ có doanh thu gộp, chưa phản ánh chi phí và hành vi mua hàng. Dồn toàn bộ ngân sách vào một khách vừa rủi ro tập trung vừa chưa chắc mang lại thêm doanh thu mới.

Để quyết định được, cần thêm: giá vốn (COGS) / biên lợi nhuận từng đơn, chi phí vận hành - giao hàng - khuyến mãi, lịch sử mua dài hơn (tần suất, tỷ lệ hoàn/hủy, CLV), và dữ liệu phản hồi khi có/không có ưu đãi.

**4. Đối chiếu kết quả**
- Số dòng: `20` (`clean.csv`) + `30` (`excluded.csv`) = `50` dòng gốc.
- Tổng theo khách trong `summary.json` = `9,582,500 VND`, khớp `revenue_vnd`.
- Đối chiếu với báo cáo nháp (`24,470,150 VND`):

| Mục | Số dòng | Điều chỉnh (VND) |
|---|---:|---:|
| Báo cáo nháp (`report.txt`) | 50 | `24,470,150` |
| Loại `STATUS` | 22 | `-13,950,000` |
| Loại `DUPLICATE` | 5 | `-1,550,025` |
| Loại `CURRENCY` (`O024`: `200 EUR`) | 1 | `-200` |
| Loại `NEGATIVE_AMOUNT` (`O018`: `-100`) | 1 | `+100` |
| Loại `MISSING_AMOUNT` (`O012` dòng 12) | 1 | `0` |
| Quy đổi tỷ giá `O006` (`25 * 24,500 - 25`) | — | `+612,475` |
| **Doanh thu sạch (`summary.json`)** | **20** | **`9,582,500`** |

---

## Bài 2: Tính thanh toán v1 (`solve_problem_2.py`)

Viết lại từ `starter.py` theo đúng yêu cầu:
- Validate `subtotal`, `shipping` là số nguyên trong `[0, 1,000,000,000]` (dùng `type(v) is int` để loại `bool`, `float`, `str`, `None`). Trường dư bỏ qua; đơn lỗi trả `{"id": ..., "error": "INVALID_INPUT"}` và vẫn chạy tiếp các đơn khác.
- `subtotal > 500,000`: giảm `min((subtotal * 8) // 100, 90,000)` (chia nguyên để làm tròn xuống chính xác).
- `subtotal >= 1,050,000`: miễn phí ship (`shipping = 0`).
- `voucher_discount = 0`; `total = subtotal - automatic_discount - voucher_discount + shipping`.

---

## Bài 3: Tính thanh toán v2 (`solve_problem_3.py`)

Thay đổi so với v1:
- Thêm trường `eligible` bắt buộc là số nguyên trong `[0, subtotal]`, sai thì trả `INVALID_INPUT`.
- Điều kiện và mức giảm tự động tính theo `eligible` thay vì `subtotal`.
- Điều kiện freeship (`subtotal >= 1,050,000`), `voucher_discount = 0` và công thức `total` vẫn dùng `subtotal` đầy đủ.
- Đã kiểm tra khi `eligible == subtotal` thì v2 trả kết quả giống hệt v1.

---

## Kết quả chạy thực tế

- **Bài 1** (`python3 clean_orders.py`): tạo `clean.csv` (20 dòng), `excluded.csv` (30 dòng), `summary.json` (`valid_orders = 20`, `revenue_vnd = 9,582,500`).
- **Bài 2 & Bài 3** (`sample_v1.json` và `sample_v2.json`): cả hai cùng trả về:
```json
[
  {"id": "S1", "automatic_discount": 0, "voucher_discount": 0, "shipping": 30000, "total": 30000},
  {"id": "S2", "automatic_discount": 0, "voucher_discount": 0, "shipping": 30000, "total": 30001},
  {"id": "S3", "automatic_discount": 0, "voucher_discount": 0, "shipping": 30000, "total": 529999}
]
```

---

## Giả định, kiểm tra và sử dụng AI

- **Giả định**: Ở Bài 1, mọi `order_id` đã đọc qua đều được lưu vào tập `seen` (kể cả khi dòng đầu bị lỗi khác như `O012` dòng 12) để lần lặp sau ưu tiên báo `DUPLICATE`. Ở Bài 2 & 3, giả định JSON đầu vào là mảng các object có trường `id`.
- **Cách kiểm tra**: Đối chiếu thủ công số liệu Bài 1 với `report.txt`; kiểm tra Bài 2 & Bài 3 trên `sample_v1.json`, `sample_v2.json`, các mốc biên (`0`, `500,000`, `500,001`, làm tròn xuống, `1,049,999`, `1,050,000`, `1,125,000`, `1,000,000,000`), input lỗi, đọc từ file/`stdin`, và so sánh v2 với v1 khi `eligible == subtotal`.
- **Sử dụng AI**: Dùng AI hỗ trợ phân tích đề, kiểm tra edge case, viết code và tổng hợp báo cáo; toàn bộ kết quả đều đã chạy thực tế và tự kiểm tra lại.
