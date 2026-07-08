# SellerSprite MCP DataSource

This stage adds SellerSprite as a data source only. Do not modify:

- `src/cleaner.py`
- `src/classifier.py`
- `src/aggregator.py`
- `src/insight.py`
- `src/report.py`

## Supported MCP Tools

- `asin_detail_mcp_sellersprite`
- `review_mcp_sellersprite`
- `market_product_concentration_mcp_sellersprite`

## Phase 1: US + ASIN

Input example:

```text
US
B0DHVH5KCB
```

Flow:

1. Call `asin_detail_mcp_sellersprite` with `{ "market": "US", "asin": "<ASIN>" }`.
2. Call `review_mcp_sellersprite` with `{ "market": "US", "asin": "<ASIN>" }`.
3. Normalize both payloads through `datasources/sellersprite_mcp_source.py`.
4. Write `reviews_input.json` and `asin_metadata.json`.
5. Run the existing VOC analyzer.

For saved MCP payloads, use this layout:

```text
payload_dir/
  asin_detail.json
  reviews.json
```

Then run:

```bash
python3 scripts/run_sellersprite_voc_analysis.py \
  --market US \
  --asin B0DHVH5KCB \
  --payload-dir /path/to/payload_dir \
  --output-dir /path/to/output
```

## Phase 2: US + Category

Input example:

```text
US
Open Ear Headphones
```

Flow:

1. Call `market_product_concentration_mcp_sellersprite` with `{ "market": "US", "category": "Open Ear Headphones" }`.
2. Normalize top ASINs from the concentration payload.
3. For each top ASIN, call:
   - `asin_detail_mcp_sellersprite`
   - `review_mcp_sellersprite`
4. Normalize and merge reviews.
5. Run the existing VOC analyzer to create a category VOC report.

For saved MCP payloads, use this layout:

```text
payload_dir/
  market_product_concentration.json
  asin_details/
    B000000001.json
    B000000002.json
  reviews/
    B000000001.json
    B000000002.json
```

Then run:

```bash
python3 scripts/run_sellersprite_voc_analysis.py \
  --market US \
  --category "Open Ear Headphones" \
  --payload-dir /path/to/payload_dir \
  --top-asin-limit 10 \
  --output-dir /path/to/output
```

## Normalized Review Schema

Every SellerSprite review row is converted to the current review schema:

- `asin`
- `brand`
- `title`
- `content`
- `star`
- `date`
- `verified`
- `image`
- `video`

## Normalized Metadata Schema

Every SellerSprite ASIN detail row is converted to:

- `asin`
- `brand`
- `product_name`
- `price`
- `form_factor`
- `seller`
- `rank`
- `market`

## Final Outputs

The output structure is unchanged:

- `voc_report.md`
- `classified_reviews.csv`
- `theme_summary.csv`
- `brand_theme_matrix.csv`
- `star_distribution.csv`
- `brand_distribution.csv`
- `form_factor_distribution.csv`
- `kano_distribution.csv`
- `theme_mentions.svg`
- `star_distribution.svg`
