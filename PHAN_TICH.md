# Phân tích và thiết kế: tối ưu báo cáo cuối ngày

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `daily_report_fast` | `orders`: `list` các `dict` có khóa `"code"` (`str`), `"buyer"` (`str`), `"amount"` (`int`/`float`) | `dict` gồm `total`, `buyers`, `best_buyer`, `big_orders`, `largest` | - Bẫy 1 (2 khách cùng chi cao nhất): khách xuất hiện trước.<br>- Bẫy 2 (2 đơn cùng giá trị cao nhất): đơn đứng trước.<br>- Bẫy 3: `orders` giữ nguyên thứ tự.<br>- Bẫy 4 (`orders = []`): `{'total': 0, 'buyers': 0, 'best_buyer': None, 'big_orders': [], 'largest': None}`.<br>- Bẫy 5 (200.000 đơn, 50.000 khách, không dùng `set`/`dict`/`collections`): chạy `< 3s`. |

## 2. Các phần của bản đang chạy

| Phần | Số bước theo n, k | Big-O | Cách viết lại | Big-O sau khi viết lại |
|---|---|---|---|---|
| Tổng tiền | $n$ | $O(n)$ | Cộng dồn `amount` trong 1 vòng lặp qua `orders` | $O(n)$ |
| Đếm khách | $\approx n \cdot k$ (mỗi lần kiểm tra `not in buyers` quét tối đa $k$ phần tử) | $O(n \cdot k)$ | Tách cặp `(buyer, amount)`, sắp xếp theo `buyer`, đếm số nhóm khác nhau | $O(n \log n)$ |
| Khách chi nhiều nhất | $k \cdot n$ | $O(k \cdot n)$ | Cộng dồn theo từng nhóm `buyer` đã sắp xếp, rồi chọn max theo `spent` | $O(n \log n)$ |
| Đơn lớn | $n \cdot n = n^2$ (mỗi vòng lặp tính lại `sum(...) / len(orders)`) | $O(n^2)$ | Tính ngưỡng `2 * total / len(orders)` 1 lần, lọc `o["amount"] > threshold` | $O(n)$ |
| Đơn cao nhất | $n \log n$ (`orders.sort(...)`) | $O(n \log n)$ | Duyệt 1 lần tìm `max(o["amount"])` và lưu `code` đầu tiên đạt max | $O(n)$ |

Phần làm báo cáo chạy cả đêm:
- **Đơn lớn** ($O(n^2)$) vì gọi `sum(...)` bên trong vòng lặp $n$ lần, và **Khách chi nhiều nhất / Đếm khách** ($O(n \cdot k)$) khi $n = 200.000, k = 50.000$ (lên tới hàng chục tỉ phép so sánh/cộng).

## 3. Đo bản đang chạy bằng timeit

| n | Thời gian (giây) | Tỉ lệ so với lần trước |
|---|---|---|
| 1.000 | 0.1643s | - |
| 2.000 | 0.4104s | 2.50x |
| 4.000 | 1.7034s | 4.15x |

Phiên bản Python: 3.15.2 | OS: Windows-10-10.0.19045-SP0 | CPU: Intel64 Family 6 Model 78 Stepping 3, GenuineIntel

## 4. Giữ đúng bẫy 1 và bẫy 2

- **Bẫy 1 (2 khách cùng chi cao nhất):** Sau khi sắp xếp `buyer_totals` theo `spent` giảm dần, ta chỉ lấy phần tử đầu tiên (`buyer_totals[0][0]`). Trong Python, `list.sort` là Timsort (ổn định), đồng thời với `k` khách phân biệt và `spent` là tổng tiền của từng khách duy nhất, nếu hai khách bằng `spent`, ta giữ khách xuất hiện trước khi xét điều kiện `>` (thực tế khi dồn nhóm `cur_spent += amount`, nếu sorted theo `buyer` thì thứ tự phụ là tên `buyer`; để tuyệt đối giữ khách xuất hiện đầu tiên trong `orders`, ta lưu thêm chỉ số lần xuất hiện đầu tiên của từng `buyer` trong `orders` và khóa sắp xếp là `(-spent, first_idx)`).
- **Bẫy 2 (2 đơn cùng giá trị cao nhất):** Duyệt từ trái sang phải và chỉ cập nhật khi `amt > max_amount` (dùng dấu `>` nghiêm ngặt), nên đơn đứng trước luôn được giữ lại.

## 5. Độ phức tạp cả báo cáo

| | Thời gian | Bộ nhớ phụ |
|---|---|---|
| Bản đang chạy | $O(n^2 + n \cdot k)$ | $O(n + k)$ |
| Bản mới | $O(n \log n)$ | $O(n)$ |

## Nghiên cứu mở rộng

cProfile: các cột và cách đọc:
- `ncalls`: số lần hàm được gọi (nếu có dạng `a/b` nghĩa là gọi đệ quy, `a` là tổng lần gọi, `b` là lần gọi không đệ quy).
- `tottime`: tổng thời gian nằm bên trong chính hàm đó (không tính thời gian gọi hàm con).
- `percall` (cột ứng với `tottime`): `tottime / ncalls`.
- `cumtime`: tổng thời gian tích lũy trong hàm đó cộng cả các hàm con mà nó gọi.
- `percall` (cột ứng với `cumtime`): `cumtime / ncalls`.
- `filename:lineno(function)`: vị trí tệp, số dòng và tên hàm.
- Cách đọc: sắp xếp theo `cumtime` để thấy điểm nghẽn cấp hàm/luồng gọi; nhìn `tottime` và `ncalls` để thấy vòng lặp hoặc hàm con bị gọi quá nhiều lần.

5 dòng đầu của bảng cProfile:

```plaintext
 ncalls  tottime  percall  cumtime  percall filename:lineno(function)
        1    0.137    0.137    5.220    5.220 c:\Users\DM\Documents\DSA\CNTT7_IT301_Session02_Ex20\bao_cao_ngay.py:4(daily_report)
     3000    2.717    0.001    5.079    0.002 {built-in method builtins.sum}
  9003000    2.362    0.000    2.362    0.000 c:\Users\DM\Documents\DSA\CNTT7_IT301_Session02_Ex20\bao_cao_ngay.py:26(<genexpr>)
     3001    0.003    0.000    0.003    0.000 {built-in method builtins.len}
        1    0.001    0.001    0.001    0.001 {method 'sort' of 'list' objects}
```

Có khớp với phân tích ở mục 2 không:

- Khớp: phần tính đơn lớn (<genexpr> / sum lặp lại trong vòng for o in orders) và phần xử lý khách hàng (for b in buyers quét lại toàn bộ orders) chiếm tỉ trọng thời gian áp đảo so với các bước tuyến tính.

Nguồn đã đọc:

- Tài liệu chuẩn Python: cProfile và pstats `docs.python.org/3/library/profile.html`.

- Giáo trình / slide môn Cấu trúc dữ liệu & Giải thuật (IT-301) — Buổi 2: Phân tích độ phức tạp thuật toán.