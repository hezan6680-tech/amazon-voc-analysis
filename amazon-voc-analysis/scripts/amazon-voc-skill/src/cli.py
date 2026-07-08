import argparse
from pathlib import Path

from .aggregator import aggregate
from .classifier import classify_reviews
from .cleaner import clean_reviews
from .insight import build_insights
from .io import load_config, read_metadata, read_reviews, write_csv
from .report import render_report


def main() -> None:
    parser = argparse.ArgumentParser(description="Amazon VOC Analysis Skill")
    parser.add_argument("--reviews", required=True, help="Review CSV/JSON path")
    parser.add_argument("--metadata", default=None, help="ASIN metadata JSON path")
    parser.add_argument("--config", default="configs/default_themes.yaml", help="Theme config path")
    parser.add_argument("--output-dir", default="outputs", help="Output directory")
    parser.add_argument("--template", default="templates/voc_report.md.j2", help="Markdown report template")
    args = parser.parse_args()

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    config = load_config(args.config)
    metadata = read_metadata(args.metadata)
    reviews = read_reviews(args.reviews)
    cleaned = clean_reviews(reviews, metadata)
    classified = classify_reviews(cleaned, config)
    aggregates = aggregate(classified, config)
    insights = build_insights(classified, aggregates, config, metadata)

    write_outputs(output_dir, classified, aggregates)
    report_path = render_report(output_dir, classified, aggregates, insights, config, args.template)

    print(f"Generated VOC report: {report_path}")
    print(f"Generated classified reviews: {output_dir / 'classified_reviews.csv'}")
    print(f"Generated theme summary: {output_dir / 'theme_summary.csv'}")
    print(f"Generated brand-theme matrix: {output_dir / 'brand_theme_matrix.csv'}")


def write_outputs(output_dir: Path, classified: list[dict], aggregates: dict) -> None:
    classified_rows = []
    for row in classified:
        classified_rows.append(
            {
                "review_id": row.get("review_id", ""),
                "asin": row.get("asin", ""),
                "brand": row.get("brand", ""),
                "star": row.get("star", ""),
                "themes": row.get("themes", ""),
                "sentiment": row.get("sentiment", ""),
                "severity": row.get("severity", ""),
                "kano": row.get("kano", ""),
                "priority": row.get("priority", ""),
                "return_risk": row.get("return_risk", ""),
                "form_factor": row.get("form_factor", ""),
                "text": row.get("text", ""),
            }
        )
    write_csv(output_dir / "classified_reviews.csv", classified_rows)
    write_csv(output_dir / "theme_summary.csv", aggregates["theme_summary"])
    write_csv(output_dir / "brand_theme_matrix.csv", aggregates["brand_theme_matrix"])
    write_csv(output_dir / "star_distribution.csv", aggregates["star_distribution"])
    write_csv(output_dir / "brand_distribution.csv", aggregates["brand_distribution"])
    write_csv(output_dir / "form_factor_distribution.csv", aggregates["form_factor_distribution"])
    write_csv(output_dir / "kano_distribution.csv", aggregates["kano_distribution"])


if __name__ == "__main__":
    main()

