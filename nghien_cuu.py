"""Đo hiệu năng daily_report với 3.000 đơn bằng cProfile."""
import cProfile
import pstats
import random
from bao_cao_ngay import daily_report


def make_orders(n=3000, seed=42):
    rng = random.Random(seed)
    return [
        {
            "code": f"DH{i}",
            "buyer": f"khach_{rng.randint(1, 500)}",
            "amount": rng.randint(1, 2000) * 1000,
        }
        for i in range(n)
    ]


def main():
    orders = make_orders(3000)
    profiler = cProfile.Profile()
    profiler.enable()
    daily_report(orders)
    profiler.disable()

    stats = pstats.Stats(profiler).sort_stats("cumtime")
    stats.print_stats(5)


if __name__ == "__main__":
    main()