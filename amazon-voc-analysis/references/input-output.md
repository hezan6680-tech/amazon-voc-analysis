# Amazon VOC Analysis Input and Output

## Supported Inputs

Use this skill when the user provides Amazon review data as pasted text, CSV, Excel, JSON, or normalized MCP payloads. If the user pastes review text directly, first convert it into the normalized review schema below.

Review fields:

| field | required | notes |
|---|---:|---|
| asin | yes | Product ASIN |
| brand | recommended | Brand name; metadata can fill missing values |
| title | optional | Review title |
| content | yes | Review body |
| star | yes | 1-5 rating |
| date | optional | Review date |
| verified | optional | Boolean or truthy string |
| image | optional | Boolean, URL, or flag |
| video | optional | Boolean, URL, or flag |

Metadata fields:

| field | required | notes |
|---|---:|---|
| asin | yes | Product ASIN |
| brand | recommended | Brand name |
| product_name | recommended | Product name |
| price | optional | Numeric price |
| form_factor | recommended | e.g. ear-hook, clip-on, bone-conduction |
| seller | optional | Seller name |
| rank | optional | Category rank |

## Generated Outputs

The bundled analyzer creates:

- `voc_report.md`: consulting-style Markdown VOC report
- `classified_reviews.csv`: review-level multi-label classification
- `theme_summary.csv`: theme mention, sentiment, KANO, and priority summary
- `brand_theme_matrix.csv`: brand-by-theme matrix
- `star_distribution.csv`
- `brand_distribution.csv`
- `form_factor_distribution.csv`
- `kano_distribution.csv`
- `theme_mentions.svg`
- `star_distribution.svg`

## Required Review-Level CSV Columns

`classified_reviews.csv` must include:

- review_id
- asin
- brand
- star
- themes
- sentiment
- severity
- kano
- priority

## Business Questions The Report Must Answer

- Why do users buy?
- Why are users satisfied?
- Why do users leave negative reviews?
- Which issues cause returns?
- Which unmet needs are repeatedly visible?
- Which problems must be fixed first?
- Which features are Must-Have, Performance, or Delighter?
- Which users and use cases matter most?
- Which alternative products do users compare against?
- What Good/Better/Best price strategy is implied by review language?
- How should the new product be defined?
- How should the Listing be written?
- How should the A+ page be designed?
- What should product, R&D, brand, and Amazon operations do next?
- What product tests should be run before launch or Listing scale-up?

Every major conclusion should include Finding, Insight, Recommendation, review evidence, and So What. If the output only explains statistics, it does not meet the consulting-report standard.
