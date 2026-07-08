"""SellerSprite MCP data source normalization.

This module is the only place that knows about SellerSprite MCP payloads.
It converts asin detail, review, and market concentration responses into the
current VOC schemas used by src.io/cleaner/classifier/aggregator/report.

MCP tool names for the host/Codex layer:
- asin_detail_mcp_sellersprite
- review_mcp_sellersprite
- market_product_concentration_mcp_sellersprite
"""

from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
from typing import Any, Callable, Iterable


TOOL_ASIN_DETAIL = "asin_detail_mcp_sellersprite"
TOOL_REVIEW = "review_mcp_sellersprite"
TOOL_MARKET_CONCENTRATION = "market_product_concentration_mcp_sellersprite"

SUPPORTED_MARKETS = {"US"}


class SellerSpriteDataError(ValueError):
    """Raised when SellerSprite data cannot be normalized safely."""


@dataclass(frozen=True)
class SellerSpriteRequest:
    market: str
    asin: str | None = None
    category: str | None = None
    review_limit: int | None = None
    top_asin_limit: int = 10


class SellerSpriteMCPDataSource:
    """Fetch SellerSprite data through an injected MCP caller.

    The runtime that has MCP access should pass a callback with this shape:

    callable(tool_name: str, arguments: dict[str, Any]) -> Any

    Keeping the caller injected prevents any core VOC module from depending on
    MCP APIs and keeps the data source testable with saved payloads.
    """

    def __init__(self, call_tool: Callable[[str, dict[str, Any]], Any]):
        self.call_tool = call_tool

    def fetch_asin(self, market: str, asin: str, review_limit: int | None = None) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
        request = SellerSpriteRequest(market=market, asin=asin, review_limit=review_limit)
        validate_request(request)
        detail_payload = self.call_tool(TOOL_ASIN_DETAIL, {"market": market, "asin": asin})
        review_args: dict[str, Any] = {"market": market, "asin": asin}
        if review_limit:
            review_args["limit"] = review_limit
        review_payload = self.call_tool(TOOL_REVIEW, review_args)
        metadata = [normalize_asin_detail(detail_payload, fallback_asin=asin, market=market)]
        reviews = normalize_reviews(review_payload, fallback_asin=asin)
        return reviews, metadata

    def fetch_category(self, market: str, category: str, review_limit: int | None = None, top_asin_limit: int = 10) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
        request = SellerSpriteRequest(market=market, category=category, review_limit=review_limit, top_asin_limit=top_asin_limit)
        validate_request(request)
        concentration_payload = self.call_tool(
            TOOL_MARKET_CONCENTRATION,
            {"market": market, "category": category, "limit": top_asin_limit},
        )
        asin_rows = normalize_market_concentration(concentration_payload, top_asin_limit=top_asin_limit)
        all_reviews: list[dict[str, Any]] = []
        metadata: list[dict[str, Any]] = []
        seen_meta: set[str] = set()
        for row in asin_rows:
            asin = row["asin"]
            detail_payload = self.call_tool(TOOL_ASIN_DETAIL, {"market": market, "asin": asin})
            meta = normalize_asin_detail(detail_payload, fallback_asin=asin, market=market)
            meta["form_factor"] = meta.get("form_factor") or category
            if asin not in seen_meta:
                metadata.append(meta)
                seen_meta.add(asin)
            review_args: dict[str, Any] = {"market": market, "asin": asin}
            if review_limit:
                review_args["limit"] = review_limit
            review_payload = self.call_tool(TOOL_REVIEW, review_args)
            all_reviews.extend(normalize_reviews(review_payload, fallback_asin=asin))
        return all_reviews, metadata


def validate_request(request: SellerSpriteRequest) -> None:
    market = request.market.upper().strip()
    if market not in SUPPORTED_MARKETS:
        raise SellerSpriteDataError(f"Phase 1/2 only supports US market, got: {request.market}")
    if bool(request.asin) == bool(request.category):
        raise SellerSpriteDataError("Provide exactly one of asin or category.")


def normalize_asin_detail(payload: Any, fallback_asin: str, market: str = "US") -> dict[str, Any]:
    row = first_product_like_dict(payload) or first_dict(payload) or {}
    asin = pick_str(row, ["asin", "ASIN", "childAsin", "parentAsin"]) or fallback_asin
    price = pick_value(row, ["price", "salePrice", "buyBoxPrice", "currentPrice"])
    return {
        "asin": str(asin).strip(),
        "brand": pick_str(row, ["brand", "brandName", "brand_name"]) or "",
        "product_name": pick_str(row, ["product_name", "productName", "title", "name"]) or str(asin).strip(),
        "price": normalize_price(price),
        "form_factor": pick_str(row, ["form_factor", "formFactor", "subcategory", "category", "categoryName"]) or "",
        "seller": pick_str(row, ["seller", "sellerName", "seller_name", "shopName"]) or "",
        "rank": pick_value(row, ["rank", "bsr", "categoryRank", "ranking"]) or "",
        "market": market.upper(),
    }


def normalize_reviews(payload: Any, fallback_asin: str | None = None) -> list[dict[str, Any]]:
    rows = best_review_list(payload)
    reviews = []
    for raw in rows:
        if not isinstance(raw, dict):
            continue
        content = pick_str(raw, ["content", "review", "reviewText", "review_text", "body", "text", "comment"])
        title = pick_str(raw, ["title", "reviewTitle", "review_title", "subject", "headline"]) or ""
        if not content and not title:
            continue
        asin = pick_str(raw, ["asin", "ASIN", "childAsin", "parentAsin"]) or fallback_asin or ""
        reviews.append(
            {
                "asin": str(asin).strip(),
                "brand": pick_str(raw, ["brand", "brandName", "brand_name"]) or "",
                "title": title,
                "content": content or "",
                "star": normalize_star(pick_value(raw, ["star", "stars", "rating", "rate", "score"])),
                "date": pick_str(raw, ["date", "reviewDate", "review_date", "createdAt", "createTime", "time"]) or "",
                "verified": normalize_bool(pick_value(raw, ["verified", "verifiedPurchase", "vp", "isVerified"])),
                "image": normalize_bool(pick_value(raw, ["image", "images", "hasImage", "imageUrls"])),
                "video": normalize_bool(pick_value(raw, ["video", "videos", "hasVideo", "videoUrls"])),
            }
        )
    if not reviews:
        raise SellerSpriteDataError("No review rows could be normalized from SellerSprite review payload.")
    return reviews


def normalize_market_concentration(payload: Any, top_asin_limit: int = 10) -> list[dict[str, Any]]:
    rows = best_product_list(payload)
    out = []
    seen: set[str] = set()
    for raw in rows:
        if not isinstance(raw, dict):
            continue
        asin = pick_str(raw, ["asin", "ASIN", "childAsin", "parentAsin"])
        if not asin or asin in seen:
            continue
        out.append(
            {
                "asin": asin,
                "brand": pick_str(raw, ["brand", "brandName", "brand_name"]) or "",
                "product_name": pick_str(raw, ["product_name", "productName", "title", "name"]) or asin,
                "price": normalize_price(pick_value(raw, ["price", "salePrice", "buyBoxPrice", "currentPrice"])),
                "rank": pick_value(raw, ["rank", "bsr", "categoryRank", "ranking"]) or "",
                "share": pick_value(raw, ["share", "marketShare", "salesShare", "revenueShare"]) or "",
            }
        )
        seen.add(asin)
        if len(out) >= top_asin_limit:
            break
    if not out:
        raise SellerSpriteDataError("No ASINs could be normalized from SellerSprite concentration payload.")
    return out


def write_schema_files(output_dir: str | Path, reviews: list[dict[str, Any]], metadata: list[dict[str, Any]]) -> tuple[Path, Path]:
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    reviews_path = output / "reviews_input.json"
    metadata_path = output / "asin_metadata.json"
    reviews_path.write_text(json.dumps(reviews, ensure_ascii=False, indent=2), encoding="utf-8")
    metadata_path.write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")
    return reviews_path, metadata_path


def normalize_from_payload_files(payload_dir: str | Path, market: str, asin: str | None = None, category: str | None = None, top_asin_limit: int = 10) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Normalize saved MCP payload files.

    Expected Phase 1 filenames:
    - asin_detail.json
    - reviews.json

    Expected Phase 2 filenames:
    - market_product_concentration.json
    - asin_details/<ASIN>.json
    - reviews/<ASIN>.json
    """
    payload = Path(payload_dir)
    request = SellerSpriteRequest(market=market, asin=asin, category=category, top_asin_limit=top_asin_limit)
    validate_request(request)
    if asin:
        detail = read_json(payload / "asin_detail.json")
        reviews_payload = read_json(payload / "reviews.json")
        return normalize_reviews(reviews_payload, fallback_asin=asin), [normalize_asin_detail(detail, fallback_asin=asin, market=market)]

    concentration = read_json(payload / "market_product_concentration.json")
    asin_rows = normalize_market_concentration(concentration, top_asin_limit=top_asin_limit)
    all_reviews: list[dict[str, Any]] = []
    metadata: list[dict[str, Any]] = []
    for row in asin_rows:
        item_asin = row["asin"]
        detail_path = payload / "asin_details" / f"{item_asin}.json"
        review_path = payload / "reviews" / f"{item_asin}.json"
        detail = read_json(detail_path) if detail_path.exists() else row
        metadata.append(normalize_asin_detail(detail, fallback_asin=item_asin, market=market))
        all_reviews.extend(normalize_reviews(read_json(review_path), fallback_asin=item_asin))
    return all_reviews, metadata


def read_json(path: str | Path) -> Any:
    path = Path(path)
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def best_review_list(payload: Any) -> list[Any]:
    candidates = list(find_lists(payload))
    scored = sorted(candidates, key=lambda rows: score_rows(rows, review_score), reverse=True)
    return scored[0] if scored else []


def best_product_list(payload: Any) -> list[Any]:
    candidates = list(find_lists(payload))
    scored = sorted(candidates, key=lambda rows: score_rows(rows, product_score), reverse=True)
    return scored[0] if scored else []


def find_lists(value: Any) -> Iterable[list[Any]]:
    if isinstance(value, list):
        yield value
        for item in value:
            yield from find_lists(item)
    elif isinstance(value, dict):
        for item in value.values():
            yield from find_lists(item)


def score_rows(rows: list[Any], scorer: Callable[[dict[str, Any]], int]) -> int:
    return sum(scorer(row) for row in rows if isinstance(row, dict))


def review_score(row: dict[str, Any]) -> int:
    score = 0
    if any(key in row for key in ["content", "review", "reviewText", "body", "comment"]):
        score += 4
    if any(key in row for key in ["star", "stars", "rating", "rate", "score"]):
        score += 2
    if any(key in row for key in ["title", "reviewTitle", "headline"]):
        score += 1
    return score


def product_score(row: dict[str, Any]) -> int:
    score = 0
    if any(key in row for key in ["asin", "ASIN", "childAsin", "parentAsin"]):
        score += 4
    if any(key in row for key in ["productName", "title", "name"]):
        score += 2
    if any(key in row for key in ["brand", "price", "rank", "bsr"]):
        score += 1
    return score


def first_product_like_dict(value: Any) -> dict[str, Any] | None:
    dicts = [row for row in find_dicts(value) if product_score(row) >= 4]
    return dicts[0] if dicts else None


def first_dict(value: Any) -> dict[str, Any] | None:
    for row in find_dicts(value):
        return row
    return None


def find_dicts(value: Any) -> Iterable[dict[str, Any]]:
    if isinstance(value, dict):
        yield value
        for item in value.values():
            yield from find_dicts(item)
    elif isinstance(value, list):
        for item in value:
            yield from find_dicts(item)


def pick_value(row: dict[str, Any], keys: list[str]) -> Any:
    for key in keys:
        if key in row and row[key] not in (None, ""):
            return row[key]
    lower = {str(k).lower(): v for k, v in row.items()}
    for key in keys:
        value = lower.get(key.lower())
        if value not in (None, ""):
            return value
    return ""


def pick_str(row: dict[str, Any], keys: list[str]) -> str:
    value = pick_value(row, keys)
    if isinstance(value, (list, dict)):
        return ""
    return str(value).strip() if value not in (None, "") else ""


def normalize_star(value: Any) -> int:
    try:
        star = int(float(str(value).strip()))
    except (TypeError, ValueError):
        star = 0
    return max(0, min(5, star))


def normalize_price(value: Any) -> str:
    if value in (None, ""):
        return ""
    if isinstance(value, (int, float)):
        return str(value)
    text = str(value).strip().replace("$", "").replace(",", "")
    return text


def normalize_bool(value: Any) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, list):
        return bool(value)
    return str(value).strip().lower() in {"1", "true", "yes", "y", "verified"}
