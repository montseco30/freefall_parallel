import csv
import math
from collections import defaultdict


def load_timings(csv_path="results/timings.csv"):
    grouped = defaultdict(list)
    with open(csv_path, "r") as f:
        reader = csv.DictReader(f)
        for row in reader:
            cores = int(row["cores"])
            grouped[cores].append({
                "setup": float(row["setup_time"]),
                "compute": float(row["compute_time"]),
                "io": float(row["io_time"]),
                "total": float(row["total_time"]),
            })
    return grouped


def mean_and_std(values):
    n = len(values)
    mean_val = sum(values) / n
    if n < 2:
        return mean_val, 0.0
    variance = sum((x - mean_val) ** 2 for x in values) / (n - 1)
    return mean_val, math.sqrt(variance)


def analyze():
    grouped = load_timings("results/timings.csv")
    core_counts = sorted(grouped.keys())

    t1_totals = [r["total"] for r in grouped[1]]
    t1_computes = [r["compute"] for r in grouped[1]]
    t1_setups = [r["setup"] for r in grouped[1]]
    t1_ios = [r["io"] for r in grouped[1]]

    t1_mean, _ = mean_and_std(t1_totals)
    t1_compute_mean, _ = mean_and_std(t1_computes)
    t1_setup_mean, _ = mean_and_std(t1_setups)
    t1_io_mean, _ = mean_and_std(t1_ios)

    P = t1_compute_mean / t1_mean
    s_max = 1.0 / (1.0 - P)

    print(f"1-Core Mean Total Time:           {t1_mean:.4f} s")
    print(f"1-Core Mean Compute Time:         {t1_compute_mean:.4f} s")
    print(f"1-Core Mean Setup + I/O Time:     {t1_setup_mean + t1_io_mean:.4f} s")
    print(f"Estimated Parallel Fraction (P):  {P:.5f} ({P*100:.2f}%)")
    print(f"Serial Fraction (1 - P):          {1 - P:.5f} ({(1-P)*100:.2f}%)")
    print(f"Theoretical Max Speedup (p->inf): {s_max:.2f}x\n")

    header = (
        f"{'Cores':>6} | {'Mean (s)':>10} | {'Std Dev (s)':>11} | "
        f"{'Speedup':>9} | {'Efficiency':>10} | {'Amdahl Pred':>11}"
    )
    print(header)
    print("-" * len(header))

    for p in core_counts:
        totals = [r["total"] for r in grouped[p]]
        mean_t, std_t = mean_and_std(totals)
        s_meas = t1_mean / mean_t
        eff = s_meas / p
        s_amdahl = 1.0 / ((1.0 - P) + (P / p))

        print(
            f"{p:>6d} | {mean_t:>10.4f} | {std_t:>11.4f} | "
            f"{s_meas:>8.2f}x | {eff*100:>9.1f}% | {s_amdahl:>10.2f}x"
        )


if __name__ == "__main__":
    analyze()