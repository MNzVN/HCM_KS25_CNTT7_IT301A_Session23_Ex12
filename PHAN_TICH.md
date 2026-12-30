# Phân tích và thiết kế: phiếu phản biện tự động

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `table_step` | `func` (hàm nhận `sales`, `k`); `table` (list các cặp `((sales, k), expected)`) | List số thứ tự các dòng không đạt; `[]` nếu tất cả đạt | Nếu hàm được kiểm tra báo lỗi ở dòng nào, ghi số dòng đó là không đạt; luôn truyền `list(sales)` để không phá bảng |
| `compare_step` | `func`, `brute` (hai hàm); `cases` (list các cặp `(sales, k)`) | Số nguyên đếm số bộ mà kết quả `func` khác `brute` | Lỗi khi gọi hàm được tính là một bộ sai; mỗi lần gọi nhận bản sao độc lập |
| `side_effect_step` | `func`; `table` như trên | List số thứ tự các dòng mà list `sales` bị thay đổi | Nếu hàm thay đổi list rồi mới báo lỗi, vẫn so sánh sau `try/except` và ghi nhận tác dụng phụ |
| `decide` | `failed_rows` (list), `wrong` (int), `total` (int), `changed_rows` (list) | Chuỗi `giữ`, `sửa` hoặc `loại bỏ` | `giữ` chỉ khi cả ba kiểm tra sạch; `loại bỏ` khi `wrong > total / 2`; đúng một nửa vẫn là `sửa` |
| `review` | `name` (str), `func`, `brute`, `table`, `cases` | List gồm đúng 5 dòng: tên, kết quả B2, kết quả B3, tác dụng phụ, quyết định | Từng lỗi được ghi trong báo cáo, không làm dừng toàn bộ phiếu; số dòng không đạt và số bộ sai được liệt kê/đếm |

## 2. Bước 1: đọc hiểu bốn bản AI

| Bản | Từng dòng làm gì | Dự đoán vấp ở bước nào | Kết quả phiếu |
|---|---|---|---|
| A | `sales.sort(reverse=True)` sắp xếp giảm dần trực tiếp list đầu vào; `return sales[:k]` trả tối đa k phần tử đầu | B2 và B3 có kết quả đúng, nhưng B4/kiểm tra tác dụng phụ phát hiện đã sửa list đầu vào | B2 đạt 6/6, B3 sai 0/200, tác dụng phụ dòng 4, 5, 6 → sửa |
| B | `rest = list(sales)` tạo bản sao; lặp k lần, lấy `max(rest)`, thêm vào kết quả rồi xóa một lần xuất hiện của giá trị lớn nhất | Khi `k > len(sales)`, `rest` rỗng nhưng vòng lặp vẫn gọi `max(rest)` nên phát sinh `ValueError`; B2 dòng 5 và các bộ tương ứng ở B3 sai | B2 đạt 5/6, B3 sai 54/200, không có tác dụng phụ → sửa |
| C | `sorted(sales)` tạo list tăng dần mới; `[-k:]` lấy k phần tử cuối nhưng giữ thứ tự tăng dần | Với k dương, kết quả không giảm dần; với k = 0, `-0` bằng `0`, nên `[0:]` lấy toàn bộ list thay vì list rỗng. B2 bắt ở dòng 4, 5, 6 | B2 đạt 3/6, B3 sai 128/200, không có tác dụng phụ → loại bỏ |
| D | `sorted(sales, reverse=True)` tạo list mới giảm dần; `[:k]` lấy tối đa k phần tử đầu | Không vấp trong các kiểm tra: đúng thứ tự, xử lý k lớn hơn độ dài, k = 0 và không sửa list gốc | B2 đạt 6/6, B3 sai 0/200, không có tác dụng phụ → giữ |

## 3. Bản C: dòng 3 của bảng và lát cắt `[-0:]`

Ở dòng 3, `sales = [5, 5, 5]`, `k = 2`. Sau `sorted(sales)`, list vẫn là `[5, 5, 5]`. Lát cắt `[-2:]` lấy hai phần tử cuối, kết quả `[5, 5]`. Kết quả này trùng `expected`, nên dòng 3 đạt dù list được trả về theo thứ tự tăng dần: các phần tử bằng nhau nên không thể nhìn ra khác biệt thứ tự.

Khi `k = 0`, biểu thức `-k` là `-0`, mà `-0` có giá trị bằng `0`. Vì vậy `sorted(sales)[-0:]` tương đương `sorted(sales)[0:]`, tức lấy từ đầu đến hết list. Ví dụ `[3, 9][-0:]` trả `[3, 9]`, không phải `[]`. Đây là lý do bản C trượt dòng 6.

## 4. Giải thuật `side_effect_step` và lưu đồ

**Mục tiêu:** kiểm tra riêng tác dụng phụ, không dựa vào kết quả trả về. Mỗi dòng của bảng được kiểm tra độc lập.

1. Tạo list rỗng `changed_rows` để lưu số dòng bị thay đổi.
2. Duyệt từng dòng của `table`, đánh số từ 1; lấy `sales` và `k`.
3. Tạo `sales_copy = list(sales)` để không đưa list nằm trong `TABLE` vào hàm.
4. Tạo `before = list(sales_copy)` làm ảnh chụp trạng thái trước khi gọi.
5. Gọi `func(sales_copy, k)` trong `try`. Nếu hàm báo lỗi, bỏ qua lỗi để vẫn kiểm tra trạng thái list.
6. So sánh `sales_copy` với `before`. Nếu khác nhau, thêm số dòng vào `changed_rows`.
7. Duyệt hết bảng thì trả `changed_rows`.

```mermaid
flowchart TD
    A([Bắt đầu]) --> B[changed_rows = []]
    B --> C[Duyệt từng dòng, đánh số từ 1]
    C --> D[Lấy sales và k]
    D --> E[Tạo sales_copy và before]
    E --> F[Gọi func sales_copy, k]
    F --> G{Có báo lỗi?}
    G -- Có --> H[Bỏ qua lỗi]
    G -- Không --> I[Tiếp tục]
    H --> J{sales_copy khác before?}
    I --> J
    J -- Có --> K[Thêm số dòng vào changed_rows]
    J -- Không --> L[Không thêm]
    K --> M{Còn dòng?}
    L --> M
    M -- Có --> C
    M -- Không --> N[Trả changed_rows]
    N --> O([Kết thúc])
```

**Vì sao phải dùng bản sao?** Bản A gọi `sort()` làm thay đổi list tại chỗ. Nếu đưa thẳng `sales` trong `TABLE` vào hàm, chính bảng kiểm thử sẽ bị xếp lại và làm sai dữ liệu cho các bước sau. Do đó `table_step`, `compare_step` và `side_effect_step` đều truyền bản sao. Riêng `side_effect_step` vẫn phát hiện được thay đổi vì so sánh `sales_copy` trước và sau lời gọi.

## 5. Nhật ký giữ – sửa – loại bỏ

| Bản | Phần mã | Quyết định | Bằng chứng | Dòng sửa đề xuất |
|---|---|---|---|---|
| A | `sales.sort(reverse=True)` rồi `return sales[:k]` | sửa | B2 đạt 6/6; B3 sai 0/200; tác dụng phụ làm đổi dữ liệu ở dòng 4, 5, 6 | Dùng `return sorted(sales, reverse=True)[:k]` để tạo list mới, không sửa list gốc |
| B | Sao chép list rồi lặp k lần dùng `max` và `remove` | sửa | B2 không đạt dòng 5; B3 sai 54/200; không có tác dụng phụ | Giới hạn số vòng lặp còn `min(k, len(rest))`, hoặc dùng bản D |
| C | `return sorted(sales)[-k:]` | loại bỏ | B2 không đạt dòng 4, 5, 6; B3 sai 128/200, lớn hơn một nửa 200; không có tác dụng phụ | Nếu viết lại, dùng `sorted(sales, reverse=True)[:k]`; bản hiện tại không nên giữ |
| D | `return sorted(sales, reverse=True)[:k]` | giữ | B2 đạt 6/6; B3 sai 0/200; không có tác dụng phụ | Không cần sửa |

## 6. Kết quả chạy thử

Với `make_cases(23, 200)`, phiếu phải cho kết quả:

```text
ai_best_a
  B2 test biên: 6/6 dòng đạt
  B3 đối chiếu: sai 0/200 bộ
  tác dụng phụ: sửa dữ liệu ở dòng 4, 5, 6
  quyết định: sửa
ai_best_b
  B2 test biên: 5/6 dòng đạt, không đạt: dòng 5
  B3 đối chiếu: sai 54/200 bộ
  tác dụng phụ: không
  quyết định: sửa
ai_best_c
  B2 test biên: 3/6 dòng đạt, không đạt: dòng 4, 5, 6
  B3 đối chiếu: sai 128/200 bộ
  tác dụng phụ: không
  quyết định: loại bỏ
ai_best_d
  B2 test biên: 6/6 dòng đạt
  B3 đối chiếu: sai 0/200 bộ
  tác dụng phụ: không
  quyết định: giữ
```
