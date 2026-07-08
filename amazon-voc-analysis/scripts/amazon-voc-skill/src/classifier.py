import re
from typing import Any


NEGATION_HINTS = {"not", "no", "never", "without", "doesn't", "dont", "don't", "can't", "cannot", "won't"}


def classify_reviews(reviews: list[dict[str, Any]], config: dict[str, Any]) -> list[dict[str, Any]]:
    themes = config.get("themes", [])
    return_keywords = [k.lower() for k in config.get("return_keywords", [])]
    purchase_keywords = [k.lower() for k in config.get("purchase_keywords", [])]

    classified = []
    for review in reviews:
        row = dict(review)
        text = row.get("text", "")
        text_l = text.lower()
        theme_hits = []
        positive_count = 0
        negative_count = 0
        severity_values = []
        kano_values = []

        for theme in themes:
            pos_hits = find_keywords(text_l, theme.get("positive_keywords", []))
            neg_hits = find_keywords(text_l, theme.get("negative_keywords", []), polarity="negative")
            if not pos_hits and not neg_hits:
                continue

            if pos_hits and neg_hits:
                sentiment = "mixed"
            elif neg_hits:
                sentiment = "negative"
            else:
                sentiment = "positive"

            if sentiment == "positive":
                positive_count += 1
            elif sentiment == "negative":
                negative_count += 1
            else:
                positive_count += 1
                negative_count += 1

            severity_values.append(int(theme.get("severity", 1)))
            kano_values.append(theme.get("kano_type", "performance"))
            theme_hits.append(
                {
                    "id": theme["id"],
                    "label": theme.get("label", theme["id"]),
                    "sentiment": sentiment,
                    "positive_hits": pos_hits,
                    "negative_hits": neg_hits,
                    "severity": int(theme.get("severity", 1)),
                    "fixability": int(theme.get("fixability", 1)),
                    "business_impact": int(theme.get("business_impact", 1)),
                    "kano_type": theme.get("kano_type", "performance"),
                    "product_actions": theme.get("product_actions", []),
                }
            )

        star = int(row.get("star", 0) or 0)
        row["themes_detail"] = theme_hits
        row["themes"] = ";".join(hit["id"] for hit in theme_hits)
        sentiment = infer_sentiment(star, positive_count, negative_count)
        row["sentiment"] = sentiment
        row["severity"] = max(severity_values) if severity_values else 0
        row["kano"] = ";".join(sorted(set(kano_values))) if kano_values else ""
        has_return_keyword = any(k in text_l for k in return_keywords)
        row["return_risk"] = (star <= 2 and negative_count > 0) or (
            has_return_keyword and (star <= 3 or sentiment == "negative" or negative_count > positive_count)
        )
        row["purchase_motives"] = ";".join(k for k in purchase_keywords if k in text_l)
        row["priority"] = 0.0
        classified.append(row)

    return classified


def find_keywords(text: str, keywords: list[str], polarity: str = "any") -> list[str]:
    hits = []
    for keyword in keywords:
        key = str(keyword).lower().strip()
        if not key:
            continue
        if " " in key or "'" in key:
            idx = text.find(key)
            if idx >= 0 and not (polarity == "negative" and is_negated_context(text, idx)):
                hits.append(keyword)
        else:
            match = re.search(rf"\b{re.escape(key)}\b", text)
            if match and not (polarity == "negative" and is_negated_context(text, match.start())):
                hits.append(keyword)
    return hits


def is_negated_context(text: str, start_idx: int) -> bool:
    window = text[max(0, start_idx - 28) : start_idx]
    return any(hint in window.split()[-5:] for hint in NEGATION_HINTS) or any(
        phrase in window for phrase in ["does not", "do not", "did not", "not a", "not an", "no longer"]
    )


def infer_sentiment(star: int, positive_count: int, negative_count: int) -> str:
    if positive_count and negative_count:
        return "mixed"
    if negative_count:
        return "negative"
    if positive_count:
        return "positive"
    if star >= 4:
        return "positive"
    if star <= 2:
        return "negative"
    return "neutral"
