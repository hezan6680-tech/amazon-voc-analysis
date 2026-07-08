import hashlib
import html
import re
from typing import Any


TAG_RE = re.compile(r"<[^>]+>")
SPACE_RE = re.compile(r"\s+")


def clean_reviews(reviews: list[dict[str, Any]], metadata: dict[str, dict[str, Any]] | None = None) -> list[dict[str, Any]]:
    metadata = metadata or {}
    cleaned: list[dict[str, Any]] = []
    seen: set[str] = set()

    for review in reviews:
        row = dict(review)
        asin = row.get("asin", "")
        meta = metadata.get(asin, {})
        row["brand"] = row.get("brand") or meta.get("brand", "")
        row["product_name"] = meta.get("product_name", "")
        row["price"] = meta.get("price", "")
        row["form_factor"] = meta.get("form_factor", "unknown")
        row["seller"] = meta.get("seller", "")
        row["rank"] = meta.get("rank", "")

        title = normalize_text(row.get("title", ""))
        content = normalize_text(row.get("content", ""))
        merged = normalize_text(f"{title}. {content}" if title else content)
        row["title"] = title
        row["content"] = content
        row["text"] = merged
        row["review_id"] = make_review_id(row)

        dedupe_key = f"{asin}|{row.get('star')}|{merged.lower()}"
        if dedupe_key in seen or not merged:
            continue
        seen.add(dedupe_key)
        cleaned.append(row)

    return cleaned


def normalize_text(value: Any) -> str:
    text = str(value or "")
    text = html.unescape(text)
    text = TAG_RE.sub(" ", text)
    text = text.replace("\u00a0", " ")
    text = SPACE_RE.sub(" ", text)
    return text.strip()


def make_review_id(row: dict[str, Any]) -> str:
    raw = "|".join(
        [
            str(row.get("asin", "")),
            str(row.get("date", "")),
            str(row.get("star", "")),
            str(row.get("title", "")),
            str(row.get("content", "")),
        ]
    )
    return hashlib.sha1(raw.encode("utf-8")).hexdigest()[:12]

