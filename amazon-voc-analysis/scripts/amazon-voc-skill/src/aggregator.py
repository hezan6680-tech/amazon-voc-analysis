from collections import Counter, defaultdict
from typing import Any

from .kano import kano_distribution, priority_score


def aggregate(classified: list[dict[str, Any]], config: dict[str, Any]) -> dict[str, Any]:
    total = len(classified)
    theme_lookup = {theme["id"]: theme for theme in config.get("themes", [])}
    theme_counts: dict[str, dict[str, Any]] = {}

    for theme_id, theme in theme_lookup.items():
        theme_counts[theme_id] = {
            "theme": theme_id,
            "label": theme.get("label", theme_id),
            "mention_count": 0,
            "positive_count": 0,
            "negative_count": 0,
            "mixed_count": 0,
            "avg_star_sum": 0,
            "severity": int(theme.get("severity", 1)),
            "fixability": int(theme.get("fixability", 1)),
            "business_impact": int(theme.get("business_impact", 1)),
            "kano_type": theme.get("kano_type", "performance"),
            "product_actions": theme.get("product_actions", []),
        }

    brand_theme: dict[str, Counter[str]] = defaultdict(Counter)
    form_theme: dict[str, Counter[str]] = defaultdict(Counter)
    star_distribution = Counter()
    brand_distribution = Counter()
    form_factor_distribution = Counter()
    sentiment_distribution = Counter()
    return_drivers = Counter()

    for review in classified:
        star = int(review.get("star", 0) or 0)
        brand = review.get("brand") or "Unknown"
        form_factor = review.get("form_factor") or "unknown"
        star_distribution[str(star)] += 1
        brand_distribution[brand] += 1
        form_factor_distribution[form_factor] += 1
        sentiment_distribution[review.get("sentiment", "neutral")] += 1

        seen_themes = set()
        for hit in review.get("themes_detail", []):
            theme_id = hit["id"]
            if theme_id in seen_themes:
                continue
            seen_themes.add(theme_id)
            stats = theme_counts[theme_id]
            stats["mention_count"] += 1
            stats["avg_star_sum"] += star
            sentiment = hit.get("sentiment", "neutral")
            if sentiment == "positive":
                stats["positive_count"] += 1
            elif sentiment == "negative":
                stats["negative_count"] += 1
            elif sentiment == "mixed":
                stats["mixed_count"] += 1
                stats["positive_count"] += 1
                stats["negative_count"] += 1
            brand_theme[brand][theme_id] += 1
            form_theme[form_factor][theme_id] += 1
            if review.get("return_risk") and sentiment in {"negative", "mixed"}:
                return_drivers[theme_id] += 1

    theme_summary = []
    theme_priority = {}
    for theme_id, stats in theme_counts.items():
        mention_count = stats["mention_count"]
        mention_rate = mention_count / total if total else 0
        score = priority_score(
            mention_rate,
            stats["severity"],
            stats["fixability"],
            stats["business_impact"],
        )
        row = {
            "theme": theme_id,
            "label": stats["label"],
            "mention_count": mention_count,
            "mention_rate": round(mention_rate, 4),
            "positive_count": stats["positive_count"],
            "positive_mention_rate": round(stats["positive_count"] / total, 4) if total else 0,
            "negative_count": stats["negative_count"],
            "negative_mention_rate": round(stats["negative_count"] / total, 4) if total else 0,
            "mixed_count": stats["mixed_count"],
            "avg_star": round(stats["avg_star_sum"] / mention_count, 2) if mention_count else "",
            "severity": stats["severity"],
            "fixability": stats["fixability"],
            "business_impact": stats["business_impact"],
            "kano_type": stats["kano_type"],
            "priority_score": score,
            "return_driver_count": return_drivers[theme_id],
            "product_actions": " | ".join(stats["product_actions"]),
        }
        theme_summary.append(row)
        theme_priority[theme_id] = score

    theme_summary.sort(key=lambda row: (row["priority_score"], row["mention_count"]), reverse=True)

    for review in classified:
        scores = [theme_priority.get(hit["id"], 0) for hit in review.get("themes_detail", [])]
        review["priority"] = round(max(scores), 4) if scores else 0

    return {
        "total_reviews": total,
        "theme_summary": theme_summary,
        "star_distribution": distribution_rows(star_distribution, total, "star"),
        "brand_distribution": distribution_rows(brand_distribution, total, "brand"),
        "form_factor_distribution": distribution_rows(form_factor_distribution, total, "form_factor"),
        "sentiment_distribution": distribution_rows(sentiment_distribution, total, "sentiment"),
        "kano_distribution": kano_distribution(theme_summary),
        "brand_theme_matrix": matrix_rows(brand_theme, theme_lookup, brand_distribution),
        "form_factor_theme_matrix": matrix_rows(form_theme, theme_lookup, form_factor_distribution),
        "return_drivers": [
            {
                "theme": theme_id,
                "label": theme_lookup.get(theme_id, {}).get("label", theme_id),
                "return_driver_count": count,
            }
            for theme_id, count in return_drivers.most_common()
        ],
    }


def distribution_rows(counter: Counter[str], total: int, key_name: str) -> list[dict[str, Any]]:
    return [
        {key_name: key, "count": count, "share": round(count / total, 4) if total else 0}
        for key, count in sorted(counter.items(), key=lambda item: str(item[0]))
    ]


def matrix_rows(group_theme: dict[str, Counter[str]], theme_lookup: dict[str, dict[str, Any]], group_counts: Counter[str]) -> list[dict[str, Any]]:
    rows = []
    theme_ids = list(theme_lookup.keys())
    for group, counts in sorted(group_theme.items()):
        total = group_counts[group] or 1
        row: dict[str, Any] = {"group": group, "review_count": group_counts[group]}
        for theme_id in theme_ids:
            count = counts[theme_id]
            row[f"{theme_id}_count"] = count
            row[f"{theme_id}_rate"] = round(count / total, 4)
        rows.append(row)
    return rows

