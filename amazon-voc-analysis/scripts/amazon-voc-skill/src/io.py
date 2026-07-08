import csv
import json
from pathlib import Path
from typing import Any


REVIEW_FIELDS = [
    "asin",
    "brand",
    "title",
    "content",
    "star",
    "date",
    "verified",
    "image",
    "video",
]


def load_config(path: str | Path) -> dict[str, Any]:
    """Load JSON-compatible YAML using stdlib JSON.

    The config files use .yaml for category dictionaries, but version 1 keeps
    them JSON-compatible so the skill runs without third-party dependencies.
    """
    path = Path(path)
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def read_reviews(path: str | Path) -> list[dict[str, Any]]:
    path = Path(path)
    suffix = path.suffix.lower()
    if suffix == ".csv":
        return read_reviews_csv(path)
    if suffix in {".json", ".jsonl"}:
        return read_reviews_json(path)
    raise ValueError(f"Unsupported review input type: {path.suffix}")


def read_reviews_csv(path: Path) -> list[dict[str, Any]]:
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    return [normalize_review(row) for row in rows]


def read_reviews_json(path: Path) -> list[dict[str, Any]]:
    with path.open("r", encoding="utf-8") as f:
        if path.suffix.lower() == ".jsonl":
            raw = [json.loads(line) for line in f if line.strip()]
        else:
            raw = json.load(f)
    if isinstance(raw, dict):
        raw = raw.get("reviews", [])
    if not isinstance(raw, list):
        raise ValueError("JSON reviews must be a list or an object with a reviews key.")
    return [normalize_review(row) for row in raw]


def read_metadata(path: str | Path | None) -> dict[str, dict[str, Any]]:
    if not path:
        return {}
    path = Path(path)
    with path.open("r", encoding="utf-8") as f:
        raw = json.load(f)
    if isinstance(raw, dict):
        raw = raw.get("metadata", raw.get("asins", raw))
    if isinstance(raw, dict):
        rows = list(raw.values())
    elif isinstance(raw, list):
        rows = raw
    else:
        raise ValueError("Metadata must be a list, an ASIN-keyed object, or an object with metadata/asins.")
    out: dict[str, dict[str, Any]] = {}
    for row in rows:
        asin = str(row.get("asin", "")).strip()
        if asin:
            out[asin] = dict(row)
    return out


def normalize_review(row: dict[str, Any]) -> dict[str, Any]:
    normalized = {field: row.get(field, "") for field in REVIEW_FIELDS}
    normalized["asin"] = str(normalized.get("asin", "")).strip()
    normalized["brand"] = str(normalized.get("brand", "")).strip()
    normalized["title"] = str(normalized.get("title", "") or "").strip()
    normalized["content"] = str(normalized.get("content", "") or "").strip()
    normalized["star"] = parse_star(normalized.get("star", ""))
    normalized["date"] = str(normalized.get("date", "") or "").strip()
    normalized["verified"] = parse_bool(normalized.get("verified", False))
    normalized["image"] = parse_bool(normalized.get("image", False))
    normalized["video"] = parse_bool(normalized.get("video", False))
    return normalized


def parse_star(value: Any) -> int:
    try:
        star = int(float(str(value).strip()))
    except (TypeError, ValueError):
        star = 0
    return max(0, min(5, star))


def parse_bool(value: Any) -> bool:
    if isinstance(value, bool):
        return value
    return str(value).strip().lower() in {"1", "true", "yes", "y", "verified"}


def write_csv(path: str | Path, rows: list[dict[str, Any]], fieldnames: list[str] | None = None) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if fieldnames is None:
        fieldnames = list(rows[0].keys()) if rows else []
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow({name: row.get(name, "") for name in fieldnames})

