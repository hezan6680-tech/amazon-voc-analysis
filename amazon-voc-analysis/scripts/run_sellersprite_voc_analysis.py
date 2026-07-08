#!/usr/bin/env python3
"""Normalize SellerSprite MCP payloads and run the existing VOC analyzer.

This wrapper intentionally keeps Cleaner, Classifier, Aggregator, Insight
Engine, and Report untouched. It only prepares reviews_input.json and
asin_metadata.json from SellerSprite MCP data, then delegates to src.cli.
"""

from pathlib import Path
import argparse
import runpy
import sys


SKILL_DIR = Path(__file__).resolve().parents[1]
ENGINE_DIR = SKILL_DIR / "scripts" / "amazon-voc-skill"
DEFAULT_CONFIG = ENGINE_DIR / "configs" / "open_ear_headphones.yaml"
DEFAULT_TEMPLATE = ENGINE_DIR / "templates" / "voc_report.md.j2"


def main() -> None:
    parser = argparse.ArgumentParser(description="SellerSprite MCP -> Amazon VOC Analysis")
    parser.add_argument("--market", required=True, help="Phase 1/2 supports US only")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--asin", help="Single ASIN VOC flow")
    group.add_argument("--category", help="Category VOC flow")
    parser.add_argument("--payload-dir", required=True, help="Directory containing saved SellerSprite MCP JSON payloads")
    parser.add_argument("--top-asin-limit", type=int, default=10, help="Category mode: number of top ASINs to normalize")
    parser.add_argument("--output-dir", required=True, help="Output directory for normalized schema and VOC report")
    parser.add_argument("--config", default=str(DEFAULT_CONFIG), help="Theme config path")
    parser.add_argument("--template", default=str(DEFAULT_TEMPLATE), help="Markdown report template")
    args = parser.parse_args()

    if not ENGINE_DIR.exists():
        raise SystemExit(f"Bundled analyzer not found: {ENGINE_DIR}")
    sys.path.insert(0, str(ENGINE_DIR))

    from datasources.sellersprite_mcp_source import normalize_from_payload_files, write_schema_files

    output_dir = Path(args.output_dir)
    reviews, metadata = normalize_from_payload_files(
        payload_dir=args.payload_dir,
        market=args.market,
        asin=args.asin,
        category=args.category,
        top_asin_limit=args.top_asin_limit,
    )
    reviews_path, metadata_path = write_schema_files(output_dir, reviews, metadata)

    sys.argv = [
        "run_voc_analysis.py",
        "--reviews",
        str(reviews_path),
        "--metadata",
        str(metadata_path),
        "--config",
        args.config,
        "--template",
        args.template,
        "--output-dir",
        str(output_dir),
    ]
    runpy.run_module("src.cli", run_name="__main__")


if __name__ == "__main__":
    main()
