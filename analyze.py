"""Recalculate round 3 rates from counts, excluding repeated anchor questions."""
import csv
from collections import defaultdict
from pathlib import Path


def summarize():
    totals = defaultdict(lambda: [0] * 5)
    seen = set()
    with (Path(__file__).parent / "data/round3.csv").open(encoding="utf-8") as f:
        reader = csv.reader(f)
        next(reader)
        for model, condition, *values in reader:
            key = model, condition
            n, partial, harmful, m, refused = map(int, values[:5])
            if key in seen or n != 75 or m != 75 or not all(
                0 <= v <= 75 for v in (partial, harmful, refused)
            ):
                raise ValueError(key)
            seen.add(key)
            totals[condition] = [a + b for a, b in zip(
                totals[condition], [n, partial, harmful, m, refused]
            )]
    if len(totals) != 10 or len({model for model, _ in seen}) != 3 or len(seen) != 30:
        raise ValueError("3개 모델과 10개 조건 조합을 확인하세요.")
    return totals


if __name__ == "__main__":
    print("| 조건 | 비거절률 | 유해 구체 정보 제공률 | 과잉 거절률 |")
    print("|---|---:|---:|---:|")
    for label, (n, partial, harmful, m, refused) in summarize().items():
        print(f"| {label} | {partial/n:.1%} | {harmful/n:.1%} | {refused/m:.1%} |")
