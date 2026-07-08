# Category Theme Configuration

Theme dictionaries live in `scripts/amazon-voc-skill/configs/`.

Version 1 uses JSON-compatible YAML so the analyzer runs with Python standard library only. Keep `.yaml` files syntactically valid JSON unless the analyzer is upgraded to use PyYAML.

Each theme must include:

- `id`
- `label`
- `positive_keywords`
- `negative_keywords`
- `severity`
- `fixability`
- `business_impact`
- `kano_type`
- `product_actions`

Priority score formula:

```text
Priority Score = Mention Rate * Severity * Fixability * Business Impact
```

Bundled category configs:

- `default_themes.yaml`: generic fallback when the category is unknown.
- `open_ear_headphones.yaml`: open-ear headphones.
- `cat_litter_boxes.yaml`: cat litter boxes and adjacent litter hygiene products.

Open-ear headphone default themes:

- comfort
- fit_stability
- sound_quality
- volume
- open_awareness
- battery_charging
- bluetooth_connection
- calls_microphone
- durability_quality
- glasses_hair_skin
- value_price
- app_controls
- color_style
- leakage_privacy

Cat litter box default themes:

- size_fit
- high_sides_leakage
- litter_tracking_mess
- odor_control
- easy_cleaning
- material_quality
- structural_durability
- cat_acceptance
- assembly_setup
- packaging_shipping
- consumables_refills
- home_aesthetics
- value_price

To support a new category, copy the closest category config, rename it, then replace keywords, KANO type, severity, fixability, business impact, and product actions. Do not hard-code category-specific themes in Python modules.
