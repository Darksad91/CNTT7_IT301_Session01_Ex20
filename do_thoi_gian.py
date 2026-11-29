"""Đo thời gian chạy daily_report (n = 1000, 2000, 4000) và daily_report_fast (200.000 đơn)."""
import random
import timeit
from bao_cao_ngay import daily_report, daily_report_fast


def make_orders(n, num_buyers, seed=42):
    rng = random.Random(seed)
    buyers = [f"k{i}" for i in range(num_buyers)]
    return [
        {
            "code": f"DH{i}",
            "buyer": rng.choice(buyers),
            "amount": rng.randint(1, 2000) * 1000,
        }
        for i in range(n)
    ]


def main():
    sizes = [1000, 2000, 4000]
    times = {}

    print("=== Đo bản đang chạy (daily_report) bằng timeit ===")
    for n in sizes:
        base = make_orders(n, num_buyers=max(1, n // 4), seed=100 + n)
        # Copy mỗi lần chạy vì daily_report có gọi orders.sort(...)
        t = timeit.timeit(
            stmt=lambda: daily_report([d.copy() for d in base]),
            number=1,
        )
        times[n] = t

    prev_t = None
    for n in sizes:
        t = times[n]
        ratio_str = "-" if prev_t is None else f"{t / prev_t:.2f}x"
        print(f"n = {n:4d} | {t:.4f}s | Tỉ lệ so với lần trước: {ratio_str}")
        prev_t = t

    print("\n=== Đo bản mới (daily_report_fast) với 200.000 đơn, 50.000 khách ===")
    big_orders = make_orders(200000, num_buyers=50000, seed=2026)
    t_fast = timeit.timeit(
        stmt=lambda: daily_report_fast(big_orders),
        number=1,
    )
    print(f"200.000 đơn chạy hết: {t_fast:.4f}s")


if __name__ == "__main__":
    main()