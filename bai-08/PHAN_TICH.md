# Phân tích và thiết kế: gợi ý combo GrabFood

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| **1. Xem thực đơn** | Không cần nhập thêm | Danh sách 7 món mẫu theo định dạng `<mã> \| <tên> \| <giá>` (ví dụ `CT01 \| Cơm tấm sườn \| 55.000đ`) | — |
| **2. Gợi ý combo sát ngân sách** | `budget_text` (`str` số nguyên trong `[10.000, 2.000.000]`) | `Combo <tổng> (<k> món): <tên món 1>, <tên món 2>, ...` | **Bẫy 1 (không món nào vừa ngân sách)**: `Không có món nào vừa ngân sách.`<br>**Bẫy 3 (nhiều combo cùng tổng)**: ưu tiên ít món hơn, vẫn bằng thì ưu tiên món đứng trước theo thứ tự chỉ số thực đơn.<br>**Bẫy 5 (ngân sách ngoài `10.000–2.000.000` hoặc không phải số nguyên)**: `Lỗi: Ngân sách phải là số nguyên từ 10.000 đến 2.000.000` |
| **3. Đếm số combo trong ngân sách** | `sub_choice` (`str`: `"1"` hoặc `"2"`), sau đó `budget_text` (`str`) | `Có <số combo> combo trong <ngân sách>.` | **Bẫy 1 & Bẫy 2**: ngân sách nhỏ hơn món rẻ nhất trả `0`; tập rỗng không tính (ví dụ 5.000đ có đúng 1 combo là Trà đá).<br>**Bẫy 4**: 40 món, 200.000đ giải pháp 2 chạy trong < 1 giây (`1.44 ms`) và không làm đổi list giá gốc.<br>**Bẫy 5**: menu phụ sai → `Lựa chọn không hợp lệ.` (không hỏi ngân sách); ngân sách sai → `Lỗi: Ngân sách phải là số nguyên từ 10.000 đến 2.000.000`. |
| **4. Đo so sánh hai giải pháp** | Không cần nhập thêm (đo `n = 16, 18, 20`, ngân sách `150.000đ`) | Bảng `số món \| giải pháp 1 (ms) \| giải pháp 2 (ms)` gồm 3 dòng kết quả đo bằng `timeit` | — |
| **5. Thoát** | `choice = "5"` (`str`) | `Chúc ngon miệng!` và kết thúc chương trình | — |
| **Menu chính sai** | `choice` ngoài `"1"`..`"5"` (`str`) | — | **Bẫy 5**: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` (quay lại menu chính, không dừng chương trình). |

## 2. Luồng chương trình

```text
Khởi tạo:
    menu ← make_menu()   // 7 món cơm tấm mẫu

Lặp vô hạn (while True):
    1. Gọi show_menu() để in menu chính 1..5.
    2. Đọc choice ← input("Chọn chức năng (1-5): ").strip()
       (Nếu gặp EOF thì thoát vòng lặp).
    3. Trong khối try:
        - Nếu choice == "1":
            Với từng item trong menu:
                In "<item[0]> | <item[1]> | <money(item[2])>"

        - Nếu choice == "2":
            budget ← parse_budget(input("Ngân sách (đồng): "))
            chosen ← best_combo(menu, budget)
            Nếu chosen rỗng:
                In "Không có món nào vừa ngân sách."
            Ngược lại:
                total_price ← tổng giá các món trong chosen
                In "Combo <money(total_price)> (<len(chosen)> món): <tên các món cách nhau bởi ', '>"

        - Nếu choice == "3":
            In "1. Giải pháp 1  2. Giải pháp 2"
            sub_choice ← input("Chọn giải pháp: ").strip()
            Nếu sub_choice không thuộc {"1", "2"}:
                In "Lựa chọn không hợp lệ."
            Ngược lại:
                budget ← parse_budget(input("Ngân sách (đồng): "))
                prices ← danh sách giá của menu
                Nếu sub_choice == "1": combo_count ← count_combos_v1(prices, budget)
                Ngược lại: combo_count ← count_combos_v2(prices, budget)
                In "Có <combo_count> combo trong <money(budget)>."

        - Nếu choice == "4":
            In "số món | giải pháp 1 (ms) | giải pháp 2 (ms)"
            Với mỗi (size, v1_ms, v2_ms) trong benchmark((16, 18, 20)):
                In "<size> | <v1_ms:.1f> | <v2_ms:.2f>"

        - Nếu choice == "5":
            In "Chúc ngon miệng!"
            Thoát vòng lặp (break)

        - Ngược lại:
            In "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."

    4. Khối except ValueError as error:
        In "Lỗi: <error>" và tiếp tục vòng lặp.
```

## 3. Hai giải pháp đếm combo

### Giải pháp 1 (cây lời gọi với 3 món)

**Ý tưởng:** Duyệt vét cạn toàn bộ tập con bằng đệ quy nhị phân. Tại mỗi món thứ `index`, luôn chia làm 2 nhánh: **không chọn** (`total` giữ nguyên) và **chọn** (`total + prices[index]`). Khi `index == n`, nếu `total <= budget` thì tính 1 cách, ngược lại 0. Cuối cùng trừ `1` để loại tập rỗng.

**Mã giả:**

```text
Hàm count_all(index, total):
    Nếu index == n:
        Trả về 1 nếu total <= budget, ngược lại 0
    Trả về count_all(index + 1, total) + count_all(index + 1, total + prices[index])

Kết quả = count_all(0, 0) - 1   (khi budget >= 0 và n > 0)
```

**Cây lời gọi với 3 món** `prices = [15, 25, 55]` (nghìn đồng), `budget = 40`:

```text
                         (i=0, total=0)
                      /                  \
             bỏ 15  /                      \  chọn 15
             (i=1, 0)                      (i=1, 15)
            /        \                    /         \
       bỏ 25          chọn 25        bỏ 25           chọn 25
     (i=2, 0)        (i=2, 25)      (i=2, 15)       (i=2, 40)
     /      \        /      \       /      \        /       \
  bỏ 55   chọn 55  bỏ 55  chọn 55 bỏ 55  chọn 55  bỏ 55   chọn 55
(3, 0)   (3, 55)  (3, 25) (3, 80) (3, 15) (3, 70) (3, 40) (3, 95)
  ✓(∅)      ✗       ✓       ✗       ✓       ✗       ✓       ✗
```

- Số lá (số tập món được xét) với 3 món là $2^3 = 8$; có 4 lá thỏa `total <= 40`, trừ 1 tập rỗng còn **3 combo** (`{25}`, `{15}`, `{15, 25}`).
- **Với $n$ món:** Giải pháp 1 luôn xét đúng **$2^n$ tập món** (tổng cộng $2^{n+1} - 1$ lời gọi đệ quy), độ phức tạp thời gian **$O(2^n)$**. Với $n = 40$, $2^{40} = 1.099.511.627.776$ tập món nên không thể chạy xong trong thực tế.

### Giải pháp 2 (nhánh được bỏ qua, vì sao vẫn đúng)

**Ý tưởng:** Vẫn dùng đệ quy theo chỉ số `index` và ngân sách còn lại `remaining`, nhưng kết hợp 3 kỹ thuật trên **bản sao đã sắp xếp tăng dần** `sorted_prices = sorted(prices)` (không làm đổi `prices` gốc):
1. Tính sẵn tổng hậu tố `suffix_sum[i]` = tổng giá từ món `i` đến cuối.
2. Cắt tỉa nhánh vượt ngân sách và nhánh dư ngân sách.
3. Ghi nhớ kết quả bài toán con theo trạng thái `(index, remaining)` trong bảng `memo`.

**Mã giả:**

```text
sorted_prices ← sorted(prices)
Tính suffix_sum[i] = tổng sorted_prices[i..n-1]
memo ← {}

Hàm count_fast(index, remaining):
    Nếu index == n: trả về 1
    Nếu suffix_sum[index] <= remaining: trả về 2^(n - index)   // đủ mua hết phần còn lại
    Nếu sorted_prices[index] > remaining: trả về 1              // không món nào còn lại mua được
    Nếu (index, remaining) có trong memo: trả về memo[(index, remaining)]

    result ← count_fast(index + 1, remaining)
           + count_fast(index + 1, remaining - sorted_prices[index])
    memo[(index, remaining)] ← result
    Trả về result

Kết quả = count_fast(0, budget) - 1
```

**Các nhánh được bỏ qua và vì sao vẫn đúng:**

1. **Bỏ qua toàn bộ nhánh khi `sorted_prices[index] > remaining`:** Vì danh sách giá đã được sắp tăng dần và mọi giá đều dương, nếu món tại `index` đã đắt hơn `remaining` thì mọi món đứng sau (`index + 1 .. n - 1`) cũng đều đắt hơn `remaining`. Do đó không thể chọn thêm bất kỳ món nào nữa; tập con hợp lệ duy nhất từ `index` trở đi là không chọn thêm gì → trả về đúng `1`.
2. **Bỏ qua rẽ nhánh khi `suffix_sum[index] <= remaining`:** Nếu tổng tất cả các món còn lại vẫn không vượt `remaining` thì mọi tập con của `n - index` món còn lại đều chắc chắn có tổng `<= remaining`. Số tập con là $2^{n - \text{index}}$, trả về ngay mà không cần duyệt từng tập con.
3. **Bỏ qua tính lại các nhánh trùng trạng thái `(index, remaining)` (memoization):** Nhiều tổ hợp món khác nhau ở phần trước có thể để lại cùng một số tiền `remaining` tại cùng vị trí `index` (ví dụ giá bội của 1.000đ). Vì số cách chọn phần còn lại chỉ phụ thuộc vào `(index, remaining)`, việc tra `memo` cho kết quả giống hệt tính lại từ đầu.
4. **Sắp xếp trên bản sao không làm sai kết quả:** Phép cộng tổng giá có tính giao hoán nên thứ tự món không ảnh hưởng đến số lượng tập con hợp lệ, đồng thời `prices` gốc được giữ nguyên.

## 4. So sánh

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Tốc độ (số đo) | Chậm theo hàm mũ $O(2^n)$: tăng 2 món thời gian tăng ~4 lần (`12.1 ms` → `39.7 ms` → `159.8 ms`). | Rất nhanh: hầu như không tăng ở `16–20` món (`0.10–0.11 ms`), 40 món ngân sách 200.000đ chỉ `1.44 ms`. |
| Bộ nhớ phụ | $O(n)$ cho ngăn xếp đệ quy. | $O(n + |S|)$ cho bản sao, `suffix_sum`, ngăn xếp đệ quy và bảng `memo` ($|S|$ là số trạng thái `(index, remaining)` thực sự gặp). |
| Độ sâu đệ quy | Đúng $n$ tầng (tối đa $n + 1$ khung). | Tối đa $n$ tầng (nhiều nhánh dừng sớm hơn hẳn). |
| Độ dễ đọc | Rất ngắn gọn, dễ hiểu ngay lập tức (~10 dòng). | Dài hơn một chút vì thêm sắp xếp, `suffix_sum` và `memo`, nhưng cấu trúc đệ quy vẫn rõ ràng. |
| Phù hợp thực đơn 40 món | **Không phù hợp** ($2^{40} \approx 1{,}1 \times 10^{12}$ tập món, không bao giờ chạy xong). | **Hoàn toàn phù hợp** (40 món, 200.000đ chạy xong trong `1.44 ms`, xa dưới ngưỡng 1 giây). |

Phiên bản Python, máy đo: **Python 3.14.7, Windows 11 (AMD64)**

| Số món | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---|---|---|
| 16 | 12.1 | 0.10 |
| 18 | 39.7 | 0.10 |
| 20 | 159.8 | 0.11 |

*(Đo thêm với 40 món, ngân sách 200.000đ: Giải pháp 2 ra `314597` combo trong **`1.44 ms`**.)*

Lựa chọn và lý do:

- **Chọn Giải pháp 2** cho sản phẩm thực tế.
- **Lý do:** Kết quả khớp tuyệt đối với Giải pháp 1 (đã kiểm chứng trên 100 thực đơn ngẫu nhiên), vẫn giữ thiết kế đệ quy trong sạch và không làm đổi dữ liệu đầu vào, nhưng nhanh hơn **hơn 1.400 lần** ngay ở 20 món và xử lý thực đơn chuỗi cửa hàng 40 món chỉ trong **~1,44 ms**, đáp ứng yêu cầu phản hồi tức thời trên GrabFood.
