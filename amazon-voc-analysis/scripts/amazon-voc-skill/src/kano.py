from collections import Counter
from typing import Any


def priority_score(mention_rate: float, severity: int, fixability: int, business_impact: int) -> float:
    return round(mention_rate * severity * fixability * business_impact, 4)


def kano_distribution(theme_summary: list[dict[str, Any]]) -> list[dict[str, Any]]:
    counter: Counter[str] = Counter()
    for row in theme_summary:
        if int(row.get("mention_count", 0)) > 0:
            counter[str(row.get("kano_type", "performance"))] += 1
    total = sum(counter.values()) or 1
    return [
        {"kano_type": key, "theme_count": value, "share": round(value / total, 4)}
        for key, value in sorted(counter.items())
    ]

