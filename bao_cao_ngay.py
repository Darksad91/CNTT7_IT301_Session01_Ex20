"""Báo cáo cuối ngày của sàn Shopee. Hàm daily_report là bản đang chạy; bạn viết daily_report_fast."""


def daily_report(orders):
    """Có sẵn: bản đang chạy. orders là list dict {"code", "buyer", "amount"}. Không sửa hàm này."""
    total = 0
    for o in orders:
        total += o["amount"]

    buyers = []
    for o in orders:
        if o["buyer"] not in buyers:
            buyers.append(o["buyer"])

    best_buyer, best_spent = None, -1
    for b in buyers:
        spent = 0
        for o in orders:
            if o["buyer"] == b:
                spent += o["amount"]
        if spent > best_spent:
            best_buyer, best_spent = b, spent

    big = []
    for o in orders:
        average = sum(x["amount"] for x in orders) / len(orders)
        if o["amount"] > 2 * average:
            big.append(o["code"])

    orders.sort(key=lambda o: o["amount"], reverse=True)
    return {"total": total, "buyers": len(buyers), "best_buyer": best_buyer,
            "big_orders": big, "largest": orders[0]["code"]}


def _aggregate_buyers(orders):
    """Gom chi tiêu theo khách bằng sort + duyệt 1 lượt; giữ chỉ số lần xuất hiện đầu tiên."""
    # Lưu (buyer, idx, amount) để sau khi sort theo buyer vẫn biết vị trí đầu tiên trong orders
    records = [(o["buyer"], idx, o["amount"]) for idx, o in enumerate(orders)]
    records.sort(key=lambda item: (item[0], item[1]))

    totals = []  # Mỗi phần tử: (spent, first_idx, buyer)
    cur_buyer = records[0][0]
    first_idx = records[0][1]
    cur_spent = records[0][2]

    for buyer, idx, amount in records[1:]:
        if buyer == cur_buyer:
            cur_spent += amount
            if idx < first_idx:
                first_idx = idx
        else:
            totals.append((cur_spent, first_idx, cur_buyer))
            cur_buyer = buyer
            first_idx = idx
            cur_spent = amount

    totals.append((cur_spent, first_idx, cur_buyer))
    return totals


def daily_report_fast(orders):
    """Bản bạn viết: cùng kết quả với daily_report, chạy 200.000 đơn trong 3 giây, không sửa orders (xem đề, mục 2)."""
    # Bẫy 4: ngày chưa có đơn thì trả về giá trị mặc định ngay
    if not orders:
        return {
            "total": 0,
            "buyers": 0,
            "best_buyer": None,
            "big_orders": [],
            "largest": None,
        }

    # Duyệt 1 lượt: tính tổng doanh thu và tìm đơn cao nhất (dùng > để giữ đơn đứng trước - Bẫy 2)
    total = 0
    max_amount = -1
    largest_code = None
    for o in orders:
        amt = o["amount"]
        total += amt
        if amt > max_amount:
            max_amount = amt
            largest_code = o["code"]

    # Gom khách và tìm khách chi cao nhất; nếu bằng tiền thì lấy khách xuất hiện trước (Bẫy 1)
    buyer_totals = _aggregate_buyers(orders)
    best_spent = -1
    best_first_idx = len(orders) + 1
    best_buyer = None
    for spent, first_idx, buyer in buyer_totals:
        if spent > best_spent or (spent == best_spent and first_idx < best_first_idx):
            best_spent = spent
            best_first_idx = first_idx
            best_buyer = buyer

    # Tính ngưỡng 1 lần trước vòng lọc để tránh O(n^2)
    threshold = 2 * total / len(orders)
    big = [o["code"] for o in orders if o["amount"] > threshold]

    # Không gọi orders.sort() để giữ nguyên thứ tự list đầu vào (Bẫy 3)
    return {
        "total": total,
        "buyers": len(buyer_totals),
        "best_buyer": best_buyer,
        "big_orders": big,
        "largest": largest_code,
    }


if __name__ == "__main__":
    def sample():
        return [
            {"code": "DH01", "buyer": "an", "amount": 300000},
            {"code": "DH02", "buyer": "binh", "amount": 1500000},
            {"code": "DH03", "buyer": "an", "amount": 200000},
            {"code": "DH04", "buyer": "chi", "amount": 250000},
            {"code": "DH05", "buyer": "binh", "amount": 100000},
            {"code": "DH06", "buyer": "dung", "amount": 1600000},
            {"code": "DH07", "buyer": "an", "amount": 150000},
        ]
    orders = sample()
    print("Bản đang chạy:", daily_report(orders))
    print("Thứ tự đơn sau khi chạy:", [o["code"] for o in orders])
    orders = sample()
    print("Bản của bạn:  ", daily_report_fast(orders))
    print("Thứ tự đơn sau khi chạy:", [o["code"] for o in orders])
    print("Ngày chưa có đơn:", daily_report_fast([]))