"""Nghiệp vụ gợi ý combo trong ngân sách cho quán Cơm Tấm Phúc Lộc Thọ trên GrabFood.

Thực đơn là list các món [mã món, tên món, giá (đồng)]. Một combo là một tập các món khác nhau (mỗi món nhiều nhất một phần),
không rỗng, tổng giá không vượt ngân sách. Các hàm liệt kê, đếm combo viết bằng ĐỆ QUY.
"""
import timeit

SAMPLE_MENU = [
    ["CT01", "Cơm tấm sườn", 55000], ["CT02", "Cơm tấm sườn bì chả", 69000], ["CT03", "Canh khổ qua", 25000],
    ["CT04", "Trà đá", 5000], ["CT05", "Chả trứng thêm", 15000], ["CT06", "Nước sâm", 18000], ["CT07", "Sườn thêm", 30000],
]


def make_menu():
    """Có sẵn. Trả về bản sao thực đơn mẫu."""
    return [m[:] for m in SAMPLE_MENU]


def make_big_prices(n):
    """Có sẵn. Giá n món giả lập (đồng)."""
    return [5000 + (k * 7919) % 60 * 1000 for k in range(n)]


def money(amount):
    """Có sẵn. 99000 -> "99.000đ"."""
    return f"{amount:,}".replace(",", ".") + "đ"


def parse_budget(text):
    """Có sẵn. Ngân sách là số nguyên từ 10.000 đến 2.000.000; sai báo ValueError."""
    text = text.strip()
    if not text.isdigit() or not 10000 <= int(text) <= 2000000:
        raise ValueError("Ngân sách phải là số nguyên từ 10.000 đến 2.000.000")
    return int(text)


def count_combos_v1(prices, budget):
    """Giải pháp 1. Số combo (tập món không rỗng) có tổng giá <= budget; prices là list giá. Không làm đổi prices."""
    if budget < 0 or not prices:
        return 0

    total_items = len(prices)

    def _count_all(index, current_total):
        # Xét hết mọi món: kiểm tra tổng tập món hiện tại có vừa ngân sách không
        if index == total_items:
            return 1 if current_total <= budget else 0
        # Rẽ 2 nhánh không cắt tỉa: bỏ qua hoặc chọn món thứ index
        skip_ways = _count_all(index + 1, current_total)
        take_ways = _count_all(index + 1, current_total + prices[index])
        return skip_ways + take_ways

    # Trừ 1 để loại bỏ tập rỗng (tổng = 0 <= budget)
    return _count_all(0, 0) - 1


def count_combos_v2(prices, budget):
    """Giải pháp 2: cùng kết quả với giải pháp 1, cách làm khác, nhanh hơn rõ rệt khi ngân sách nhỏ so với thực đơn;
    40 món, ngân sách 200.000đ trong 1 giây. Không làm đổi prices."""
    if budget < 0 or not prices:
        return 0

    # Sắp xếp tăng dần trên bản sao để không làm đổi list prices gốc
    sorted_prices = sorted(prices)
    total_items = len(sorted_prices)

    # Tổng hậu tố: suffix_sum[i] là tổng giá từ món i đến hết thực đơn
    suffix_sum = [0] * (total_items + 1)
    for idx in range(total_items - 1, -1, -1):
        suffix_sum[idx] = suffix_sum[idx + 1] + sorted_prices[idx]

    memo = {}

    def _count_fast(index, remaining):
        if index == total_items:
            return 1
        # Nhánh đủ ngân sách mua hết mọi món còn lại: mọi tập con đều hợp lệ
        if suffix_sum[index] <= remaining:
            return 1 << (total_items - index)
        # Cắt nhánh: vì đã sắp tăng dần, món hiện tại vượt ngân sách thì các món sau cũng vượt
        if sorted_prices[index] > remaining:
            return 1

        state = (index, remaining)
        if state in memo:
            return memo[state]

        skip_ways = _count_fast(index + 1, remaining)
        take_ways = _count_fast(index + 1, remaining - sorted_prices[index])
        result = skip_ways + take_ways
        memo[state] = result
        return result

    # Trừ 1 để loại bỏ tập rỗng
    return _count_fast(0, budget) - 1


def best_combo(menu, budget):
    """Combo có tổng giá lớn nhất không vượt budget; nhiều combo cùng tổng thì chọn combo ít món hơn,
    vẫn bằng thì chọn combo có món đứng trước trong thực đơn (so lần lượt chỉ số món). Trả về list món theo thứ tự thực đơn,
    hoặc [] nếu không món nào vừa ngân sách. Đệ quy."""
    if budget <= 0 or not menu:
        return []

    total_items = len(menu)
    suffix_sum = [0] * (total_items + 1)
    for idx in range(total_items - 1, -1, -1):
        suffix_sum[idx] = suffix_sum[idx + 1] + menu[idx][2]

    best_state = [0, ()]  # [tổng giá cao nhất, tuple chỉ số các món được chọn]

    def _search(index, current_total, current_indices):
        if current_indices:
            best_total, best_indices = best_state
            is_better = (
                not best_indices
                or current_total > best_total
                or (current_total == best_total and len(current_indices) < len(best_indices))
                or (
                    current_total == best_total
                    and len(current_indices) == len(best_indices)
                    and current_indices < best_indices
                )
            )
            if is_better:
                best_state[0] = current_total
                best_state[1] = current_indices

        if index == total_items:
            return
        # Cắt nhánh: ngay cả khi cộng hết các món còn lại vẫn không thể đạt best_total
        if current_total + suffix_sum[index] < best_state[0]:
            return

        item_price = menu[index][2]
        if current_total + item_price <= budget:
            _search(index + 1, current_total + item_price, current_indices + (index,))
        _search(index + 1, current_total, current_indices)

    _search(0, 0, ())
    return [menu[idx][:] for idx in best_state[1]]


def benchmark(sizes, budget=150000, number=1):
    """Với từng n trong sizes, trên make_big_prices(n): đo bằng timeit một lần mỗi giải pháp (ms).
    Trả về list bộ (n, ms giải pháp 1, ms giải pháp 2)."""
    results = []
    for size in sizes:
        sample_prices = make_big_prices(size)
        v1_seconds = timeit.timeit(lambda: count_combos_v1(sample_prices, budget), number=number)
        v2_seconds = timeit.timeit(lambda: count_combos_v2(sample_prices, budget), number=number)
        v1_ms = (v1_seconds / number) * 1000
        v2_ms = (v2_seconds / number) * 1000
        results.append((size, v1_ms, v2_ms))
    return results
