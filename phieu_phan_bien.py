"""Phiếu phản biện tự động cho hàm "k mặt hàng bán chạy nhất" do trợ lý AI viết trên KiotViet."""
import random


def best_brute(sales, k):
    """Có sẵn. Bản đối chứng: k số lượng bán cao nhất, từ cao xuống thấp; k lớn hơn số mặt hàng thì trả tất cả."""
    return sorted(sales, reverse=True)[:k]


def ai_best_a(sales, k):
    """Có sẵn. Mã do trợ lý AI viết, bản A."""
    sales.sort(reverse=True)
    return sales[:k]


def ai_best_b(sales, k):
    """Có sẵn. Mã do trợ lý AI viết, bản B."""
    rest = list(sales)
    result = []
    for _ in range(k):
        best = max(rest)
        result.append(best)
        rest.remove(best)
    return result


def ai_best_c(sales, k):
    """Có sẵn. Mã do trợ lý AI viết, bản C."""
    return sorted(sales)[-k:]


def ai_best_d(sales, k):
    """Có sẵn. Mã do trợ lý AI viết, bản D."""
    return sorted(sales, reverse=True)[:k]


def make_cases(seed, count):
    """Có sẵn. count bộ (sales, k): 0 đến 6 số từ 0 đến 9; k từ 0 đến số mặt hàng cộng 1."""
    rng = random.Random(seed)
    cases = []
    for _ in range(count):
        sales = [rng.randint(0, 9) for _ in range(rng.randint(0, 6))]
        cases.append((sales, rng.randint(0, len(sales) + 1)))
    return cases


TABLE = [(([], 0), []), (([7], 1), [7]), (([5, 5, 5], 2), [5, 5]), (([3, 9, 4], 2), [9, 4]), (([3, 9], 5), [9, 3]), (([3, 9], 0), [])]


def table_step(func, table):
    """Bước 2: list số thứ tự (từ 1) các dòng không đạt; hàm báo lỗi cũng là không đạt."""
    failed_rows = []
    for row_number, (args, expected) in enumerate(table, start=1):
        sales, k = args
        # Tạo bản sao để hàm được kiểm tra không làm hỏng dữ liệu trong bảng.
        sales_copy = list(sales)
        try:
            actual = func(sales_copy, k)
            if actual != expected:
                failed_rows.append(row_number)
        except Exception:
            failed_rows.append(row_number)
    return failed_rows


def compare_step(func, brute, cases):
    """Bước 3: đếm bộ làm func khác brute; lỗi cũng tính là khác; mỗi hàm nhận bản sao."""
    wrong = 0
    for sales, k in cases:
        # Hai hàm nhận hai bản sao độc lập, không làm thay đổi dữ liệu gốc.
        try:
            actual = func(list(sales), k)
        except Exception:
            wrong += 1
            continue
        try:
            expected = brute(list(sales), k)
        except Exception:
            wrong += 1
            continue
        if actual != expected:
            wrong += 1
    return wrong


def side_effect_step(func, table):
    """Trả số thứ tự các dòng mà func làm thay đổi danh sách sales, kể cả khi func báo lỗi."""
    changed_rows = []
    for row_number, (args, _expected) in enumerate(table, start=1):
        sales, k = args
        # Giữ dữ liệu gốc để so sánh; chỉ truyền bản sao cho hàm đang phản biện.
        sales_copy = list(sales)
        before = list(sales_copy)
        try:
            func(sales_copy, k)
        except Exception:
            pass
        if sales_copy != before:
            changed_rows.append(row_number)
    return changed_rows


def decide(failed_rows, wrong, total, changed_rows):
    """Quyết định giữ, sửa hoặc loại bỏ dựa trên ba bước kiểm tra."""
    if not failed_rows and wrong == 0 and not changed_rows:
        return "giữ"
    if wrong > total / 2:
        return "loại bỏ"
    return "sửa"


def review(name, func, brute, table, cases):
    """Năm dòng của phiếu phản biện một hàm."""
    failed_rows = table_step(func, table)
    wrong = compare_step(func, brute, cases)
    changed_rows = side_effect_step(func, table)
    total = len(cases)

    if failed_rows:
        passed_text = f"B2 test biên: {len(table) - len(failed_rows)}/{len(table)} dòng đạt, không đạt: dòng " + ", ".join(map(str, failed_rows))
    else:
        passed_text = f"B2 test biên: {len(table)}/{len(table)} dòng đạt"

    if changed_rows:
        side_effect_text = "tác dụng phụ: sửa dữ liệu ở dòng " + ", ".join(map(str, changed_rows))
    else:
        side_effect_text = "tác dụng phụ: không"

    decision = decide(failed_rows, wrong, total, changed_rows)
    return [
        name,
        "  " + passed_text,
        f"  B3 đối chiếu: sai {wrong}/{total} bộ",
        "  " + side_effect_text,
        "  quyết định: " + decision,
    ]


if __name__ == "__main__":
    cases = make_cases(23, 200)
    for name, func in [("ai_best_a", ai_best_a), ("ai_best_b", ai_best_b), ("ai_best_c", ai_best_c), ("ai_best_d", ai_best_d)]:
        for line in review(name, func, best_brute, TABLE, cases):
            print(line)
