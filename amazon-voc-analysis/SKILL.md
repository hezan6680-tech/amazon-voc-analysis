---
name: amazon-voc-analysis
description: Analyze Amazon VOC/reviews into a Chinese Word consulting report. Use when the user gives VOC text, review text, Excel/CSV/JSON review exports, ASIN/category review payloads, or asks for Amazon VOC, customer review mining, purchase drivers, satisfaction drivers, complaint/return drivers, KANO, priority scoring, brand/form-factor comparison, product opportunities, target user, positioning, recommended price band, Listing direction, A+ direction, or product test checklists. Default deliverable is one Chinese .docx full VOC report; intermediate CSV/Markdown files are internal unless explicitly requested.
---

# Amazon VOC Analysis

## Overview

Use this skill to turn Amazon reviews/VOC into one Chinese Word consulting report with quantified tables, category interpretation, product opportunities, positioning, Listing/A+ direction, and test checklists. The internal pipeline may create Markdown, CSV, JSON, and charts, but the default user-facing deliverable is a single `.docx`.

The skill supports direct pasted review text, Excel/CSV/JSON exports, and normalized MCP payload files. SellerSprite MCP is supported as a data source layer only. SellerSprite data must be normalized into the current review and metadata schema before entering the VOC pipeline. Do not modify Cleaner, Classifier, Aggregator, Insight Engine, or Report when only adding/adjusting data sources.

## Default Delivery Contract

When the user says they will "直接给 VOC/review", assume they want the full case-level Chinese Word report and do not ask for extra format confirmation.

Default output:

- One Chinese Word file (`.docx`) named like `美国 <Category> VOC 量化分析.docx`.
- The final response should link only to the `.docx` unless the user explicitly asks for CSV/Markdown/intermediate files.
- Keep CSV, JSON, Markdown, charts, and classifier outputs as internal working artifacts.
- Do not send multiple attachments by default.

The Word report must feel like the user's Cat Litter Boxes benchmark: a complete consulting report, not a tool dump. Use Chinese section titles and Chinese business interpretation. Keep English product/category terms only when they are Amazon listing keywords or source review phrases.

## Quick Workflow

1. Locate or create the user's review CSV/JSON and optional ASIN metadata JSON. If the user pasted raw VOC/reviews, convert them into the normalized review schema first.
2. Choose a category config from `scripts/amazon-voc-skill/configs/`. Use `open_ear_headphones.yaml` for open-ear headphones, `cat_litter_boxes.yaml` for cat litter boxes, otherwise start from `default_themes.yaml` or create a category config.
3. Create an output directory inside the current workspace.
4. Run the bundled analyzer:

```bash
python3 /path/to/amazon-voc-analysis/scripts/run_voc_analysis.py \
  --reviews /path/to/reviews.json \
  --metadata /path/to/asin_metadata.json \
  --config /path/to/amazon-voc-analysis/scripts/amazon-voc-skill/configs/open_ear_headphones.yaml \
  --output-dir /path/to/output
```

5. Verify that the internal output directory contains `voc_report.md`, `classified_reviews.csv`, `theme_summary.csv`, and `brand_theme_matrix.csv`.
6. Build a Chinese `.docx` full report from the internal outputs. The Word report is the final deliverable.
7. Review the Word report for consulting usefulness. It must answer why users buy, why they are satisfied, why they are dissatisfied, what causes returns, what unmet needs exist, what to prioritize, how to define the product, how to write Listing, how to design A+, what tests to run, and what business action follows each finding.

Smoke test with bundled sample data:

```bash
python3 /path/to/amazon-voc-analysis/scripts/run_voc_analysis.py \
  --reviews /path/to/amazon-voc-analysis/assets/sample_data/sample_reviews.json \
  --metadata /path/to/amazon-voc-analysis/assets/sample_data/sample_asin_metadata.json \
  --config /path/to/amazon-voc-analysis/scripts/amazon-voc-skill/configs/open_ear_headphones.yaml \
  --output-dir /path/to/workspace/voc_outputs
```

## Report Standard

Generate a consulting-style decision report, not an academic paper, raw table dump, or repeated theme ranking. The goal is to behave like a category VOC consultant. Each major section must include:

- Finding
- Insight
- Recommendation
- Evidence from review text or review summary
- So What: business implication or action

The report must not simply repeat that a theme has a high mention rate. It must explain the user job, the category-specific tradeoff, and the commercial action.

Minimum case-level report structure:

1. Executive Summary: 500 Chinese characters or fewer for leadership.
2. 样本、方法与置信度: sample size, product/brand/form-factor coverage, rating distribution, limitations.
3. 市场与价格带上下文: if metadata exists, describe price bands, product forms, and category maturity.
4. VOC 总览 with So What: quantified theme mention rate, positive/negative share, KANO, priority.
5. 购买动机分析: Primary Purchase Drivers and Secondary Purchase Drivers.
6. 正向 VOC / 满意点分析: Expected Satisfaction and Delight Factors.
7. 负向 VOC / 差评与退货分析: Minor Complaints, Major Frustrations, Fatal Review Points, Return Drivers.
8. 星级分层 VOC: 5-star, 4-star, 3-star, and 1-2-star psychology.
9. 产品形态差异 VOC: compare form factors when `form_factor` or product names allow it.
10. 品牌层 VOC 差异: compare brands/ASINs when metadata exists.
11. KANO 模型分析: Must-have, Performance, Delighter.
12. VOC 转产品定义: target user, recommended price band, positioning, core selling points, Must-Have/Performance/Delighter, features not worth prioritizing.
13. Product Opportunities: ranked opportunity directions with evidence, difficulty, risk, and recommendation.
14. Listing Direction: title, bullets, main image, proof claims, expectation management.
15. A+ Direction: modules that explain category tradeoffs, proof, comparison, risk reducers, and use scenes.
16. VOC 驱动测试清单: size/fit, leakage/spill, structure/durability, cleaning/odor, reliability, packaging, or category-specific gates.
17. 产品开发结论: what users truly want, largest product contradiction, development priority, final recommended positioning.

Each of the major analytical sections must be content-rich enough to stand alone:

- Include a quantitative table or ranked list where the data supports it.
- Include "用户心理" or "用户真实需求" interpretation.
- Include "产品启示" or "商业判断".
- Include concrete next actions for product, Listing, A+, pricing, or testing.
- Include representative review evidence when available.

Do not accept a report that only lists dimensions. The structure can be correct while the content is still too thin. Expand the analysis until it resembles the Cat Litter Boxes benchmark depth.

If reducing the number of sections improves decision quality, prefer fewer stronger sections over a long templated report. If the conclusion would still apply after deleting the product/category name, it is not deep enough.

Read `references/voc-consulting-framework.md` before revising the report structure, adding a new category config, manually writing a report from pasted review text, or producing the final Word deliverable.

## Classification Rules

Use multi-label classification. One review can and often should hit multiple themes, for example `comfort`, `bluetooth_connection`, and `calls_microphone`.

Do not force one review into a single theme.

Priority score:

```text
Priority Score = Mention Rate * Severity * Fixability * Business Impact
```

Priority levels:

- P0: Must fix before launch or it can create low-star reviews, returns, warranty burden, or trust loss.
- P1: Improves satisfaction, conversion, or rating ceiling once P0 is controlled.
- P2: Differentiates the product, supports imagery/A+, variants, or future roadmap.

## Bundled Resources

- `scripts/run_voc_analysis.py`: wrapper script that runs the analyzer from any working directory.
- `scripts/amazon-voc-skill/`: bundled standard-library Python analyzer.
- `scripts/amazon-voc-skill/configs/`: category theme dictionaries.
- `scripts/amazon-voc-skill/templates/voc_report.md.j2`: report template.
- `assets/sample_data/`: sample reviews and ASIN metadata for smoke tests.
- `references/input-output.md`: input fields, output files, and business questions.
- `references/category-config.md`: theme dictionary rules and open-ear default themes.
- `references/voc-consulting-framework.md`: complete consulting-report standard distilled from the Cat Litter Boxes VOC benchmark document.

Read `references/input-output.md` when validating schemas or explaining deliverables. Read `references/category-config.md` when adding a new category or adjusting VOC themes.

## SellerSprite MCP DataSource

This stage only connects these MCP sources:

- `review_mcp_sellersprite`
- `asin_detail_mcp_sellersprite`
- `market_product_concentration_mcp_sellersprite`

Supported inputs:

- Phase 1: `US + ASIN`
- Phase 2: `US + Category`

Phase 1 flow:

```text
asin_detail_mcp_sellersprite
↓
review_mcp_sellersprite
↓
SellerSprite DataSource normalization
↓
VOC Analysis
↓
VOC Report
```

Phase 2 flow:

```text
market_product_concentration_mcp_sellersprite
↓
Top ASIN
↓
asin_detail_mcp_sellersprite + review_mcp_sellersprite for each ASIN
↓
SellerSprite DataSource normalization and review merge
↓
Category VOC Analysis
↓
Category VOC Report
```

When MCP tools are available to the host, call them in the order above and pass the raw payloads through `scripts/amazon-voc-skill/datasources/sellersprite_mcp_source.py`.

For saved MCP payloads or offline validation, run:

```bash
python3 /path/to/amazon-voc-analysis/scripts/run_sellersprite_voc_analysis.py \
  --market US \
  --asin B0DHVH5KCB \
  --payload-dir /path/to/sellersprite_payloads \
  --output-dir /path/to/output
```

Category example:

```bash
python3 /path/to/amazon-voc-analysis/scripts/run_sellersprite_voc_analysis.py \
  --market US \
  --category "Open Ear Headphones" \
  --payload-dir /path/to/sellersprite_payloads \
  --top-asin-limit 10 \
  --output-dir /path/to/output
```

Read `references/sellersprite-mcp.md` before changing SellerSprite integration behavior.
