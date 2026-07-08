# VOC Consulting Framework

Use this reference when writing or validating an Amazon VOC report from review data. It is distilled from the Cat Litter Boxes benchmark document, but the structure is category-neutral.

## User-Facing Deliverable

Default user-facing output is one Chinese Word document. Intermediate Markdown, CSV, JSON, and SVG outputs are internal unless explicitly requested.

The final `.docx` should be named:

```text
美国 <Category> VOC 量化分析.docx
```

The report should be written in Chinese. Keep English only for:

- Amazon title/listing keyword drafts.
- ASINs, brand names, product form terms, or source review phrases.
- Standard terms that improve Amazon execution, such as Listing, A+, Good/Better/Best.

## Benchmark Depth Standard

The Cat Litter Boxes benchmark is the quality bar. A compliant report must feel like a human consultant expanded the statistics into category strategy. It is not enough to create section headings.

For every major section, include:

- A quantified table or ranked list where data exists.
- A short market/category judgment.
- A user psychology interpretation.
- A product implication.
- A concrete action for product, Listing, A+, price, or testing.

When source data is thin, explicitly say what is inferred from reviews and what would require metadata. Still provide the best category-specific hypothesis instead of leaving a shallow placeholder.

## Core Standard

A good VOC report is not a theme-count dump. It should translate review language into business decisions:

- What users truly want to buy.
- Which product failures create low-star reviews, returns, or trust loss.
- Which features are baseline expectations, which improve satisfaction, and which create differentiation.
- Which product form, price band, and positioning deserve priority.
- How Listing, A+, and testing should change because of the VOC.

Every major conclusion should include:

- Finding: the quantified or repeated customer signal.
- Insight: what that signal means about the user job, category contradiction, or purchase psychology.
- Recommendation: the product, brand, Listing, A+, pricing, or testing action.
- Evidence: quote, review pattern, theme table, star layer, brand/form comparison, or metadata.
- So What: why this matters commercially.

## Required Analytical Lenses

### Sample And Method

Report sample size, star distribution, brand/ASIN coverage, product forms, metadata completeness, and confidence level. Mention that review themes are multi-label and not mutually exclusive.

Required output:

- Sample size.
- Star distribution table.
- Product/brand/form coverage table when possible.
- Confidence judgment.
- Data limitation and how it affects conclusions.

### Market And Price Context

When metadata exists, describe:

- Main product forms under the category.
- Price bands and which product forms sit in each band.
- Whether the category is mature, upgrade-led, commodity-led, or innovation-led.
- What premium pricing must prove.

Do not infer exact market size from review data unless external data was provided.

If marketplace metadata is not provided, infer only soft market context from review language:

- Whether users compare against premium brands or low-price substitutes.
- Whether reviews mention price sensitivity, upgrade justification, or "worth it".
- Which product forms appear from review text.

Always label these as review-derived inferences.

### VOC Overview

Quantify top themes with:

- Mention rate.
- Positive mention rate.
- Negative mention rate.
- Average star if available.
- KANO type.
- Priority score.
- So What.

High mention rate alone is not enough. Explain whether the theme is a purchase driver, satisfaction driver, complaint driver, return driver, or opportunity.

Required table columns:

- VOC theme.
- Mention rate.
- Positive count or positive rate.
- Negative count or negative rate.
- Average star if available.
- KANO.
- Priority.
- So What.

### Positive VOC

Separate:

- Purchase Drivers: why users bought or switched.
- Satisfaction Drivers: why users felt the product worked.
- Delight Factors: what exceeded expectations and can support differentiation.

Required interpretation:

- What the user thinks they are really buying.
- Which claims can be used in title, images, bullets, and A+.
- Which positive themes are merely baseline and which can differentiate.

### Negative VOC

Separate:

- Minor Complaints: irritating but not fatal.
- Major Frustrations: harms rating and repeat purchase.
- Fatal Review Points: produces strong rejection language.
- Return Drivers: creates refund, replacement, warranty, or public low-star risk.

Required interpretation:

- Separate mild dissatisfaction from launch-blocking risk.
- Identify fatal review points: words such as garbage, returned, unusable, broken, scam, malware, not worth it, does not fit, or stopped working.
- Explain what product or expectation-management failure caused the complaint.

### Star-Layer VOC

Analyze star layers separately:

- 5-star: what to amplify in Listing and product positioning.
- 4-star: what is good but needs refinement.
- 3-star: where expectation and actual experience diverge.
- 1-2-star: what must not fail before launch.

The star-layer insight should include the customer psychology, not only top themes.

Required table:

- 5-star: top themes, user psychology, what to amplify.
- 4-star: top themes, user psychology, what to improve.
- 3-star: top themes, user psychology, expectation gap.
- 1-2-star: top themes, user psychology, launch blockers.

### Product Form And Brand Difference

When data supports it, compare:

- Product form factor: what each form is loved for, complained about, and best suited for.
- Brand/ASIN: what each competitor owns, where it disappoints, and how a new product can attack.

If metadata is missing, state the limitation and avoid overclaiming.

Required output:

- Product-form table: form, sample size, top VOC, advantage, risk, product implication.
- Brand/ASIN table: brand or ASIN, sample size, top VOC, apparent strength, apparent weakness, attack angle.
- If true brand names are missing, use ASIN as a proxy and say so.

### KANO

Classify themes into:

- Must-have: failure directly creates complaints, low-star reviews, returns, or trust loss.
- Performance: better execution increases satisfaction and conversion.
- Delighter: not required by every user, but memorable and useful for differentiation.

Use KANO to decide development priority, not just to label a table.

Required output:

- Must-have table: failure consequence and launch gate.
- Performance table: what improves satisfaction and conversion.
- Delighter table: what creates differentiation after P0 is controlled.

### Product Definition

The report must convert VOC into:

- Recommended target user.
- Recommended product direction.
- Recommended price band.
- Recommended positioning.
- Core selling points.
- Must-Have features.
- Performance features.
- Delighter features.
- Features not worth prioritizing yet.

This section must be explicit enough for a product manager to brief R&D:

- Recommended product direction.
- Recommended target user.
- Core use cases.
- Recommended price band.
- Positioning sentence.
- Core selling points.
- Must-Have / Performance / Delighter features.
- Do-not-prioritize features.
- Development priority.

For each opportunity direction, score or explain:

- User pain strength.
- Market gap.
- Implementation difficulty.
- Review-risk reduction.
- Price premium potential.
- Recommendation level.

### Listing Direction

Listing guidance should include:

- Title direction.
- Five-bullet structure.
- Main image direction.
- Proof language.
- Expectation management.

Write Listing recommendations from the user's purchase job and objections, not from generic features.

Required output:

- Title direction or title draft.
- Five-bullet structure.
- Main image direction.
- Secondary image modules.
- Proof language.
- Expectation management language.
- Claims to avoid.

### A+ Direction

A+ should explain:

- Category tradeoff.
- Product proof.
- Who it is for and not for.
- Use scenarios.
- Comparison or switching logic.
- Risk reducer modules.

Required output:

- A+ module list.
- Why each module exists.
- Which VOC objection or purchase driver each module answers.
- What visual proof should be shown.

### Test Checklist

Translate P0 and P1 VOC into tests. Typical test families:

- Size, fit, or user/product compatibility.
- Leakage, spill, mess, or containment.
- Structure, durability, and moving parts.
- Cleaning, odor, stain, hygiene, or maintenance.
- Setup, assembly, instructions, or first-use friction.
- Reliability, charging, connectivity, or failure recovery.
- Packaging and shipping damage.
- Consumables, refill cost, or accessory compatibility.

Only include tests relevant to the category and review evidence.

Required output:

- Test item.
- Test scenario.
- Acceptance criterion or failure signal.
- Related VOC theme.
- Priority.

## Required Final Sections

A benchmark-level report should normally include these sections unless the category truly makes one irrelevant:

1. 样本与方法说明
2. 样本覆盖的产品形态
3. 市场基础判断 / 价格带结构
4. VOC 总览：用户最在意什么
5. 正向 VOC：用户为什么满意
6. 用户购买动机
7. 负向 VOC：用户为什么差评
8. 致命差评点 / 退货风险
9. 星级分层 VOC
10. 产品形态差异 VOC
11. 品牌 / ASIN 层 VOC 差异
12. KANO 模型分析
13. VOC 转产品定义
14. 产品机会点排序
15. VOC 对 Listing 的指导
16. VOC 对 A+ 页面的指导
17. VOC 驱动测试清单
18. 产品开发结论

## Word Report Requirements

The final Word document should be polished but practical:

- Chinese title.
- Clear numbered sections.
- Quantitative tables with concise Chinese labels.
- Short paragraphs, not walls of text.
- Bullets for implications and actions.
- No raw classifier dumps.
- No English-heavy report body unless it is a Listing draft.
- Do not include all raw reviews; include representative excerpts only where useful.
- The final user response should link only to the Word file.

If visual render QA fails because LibreOffice or dependencies are missing, still deliver the `.docx` after structural checks and mention the render limitation briefly.

## Minimum Acceptance Checklist

Before finalizing, verify:

- The Word report has all benchmark-level sections or a clear reason for any omission.
- It includes at least one VOC overview table.
- It includes star-layer analysis.
- It includes product-form analysis when form can be inferred or provided.
- It includes brand/ASIN analysis when brand or ASIN exists.
- It includes KANO.
- It includes product opportunities with ranking.
- It includes target user, positioning, price band, Listing direction, A+ direction, and test checklist.
- It includes product development conclusion.
- The final response links only the Word document unless the user asks for more.

## Cat Litter Boxes Benchmark Pattern

For cat litter boxes, the document's core insight was:

Users are not buying "a box"; they are buying a hygiene solution that reduces odor, litter tracking, urine leakage, and cleaning burden while still being acceptable to the cat.

Typical category contradiction:

- Humans want more enclosure, higher sides, stronger odor control, and less mess.
- Cats need enough space, safe entry, low stress, and willingness to use the box.

Common themes:

- Size accuracy and large-cat fit.
- High sides, anti-splash, anti-leak.
- Litter tracking and mess control.
- Odor control and non-absorbent materials.
- Ease of cleaning.
- Structural durability and lid/hinge stability.
- Cat acceptance.
- Packaging/shipping damage.
- Consumable or refill anxiety.
- Furniture fit and home aesthetics.

The benchmark's most attractive high-ticket direction was an XL stainless-steel high-sided cat litter box, because reviews show plastic odor absorption is a long-term pain that stainless steel can credibly solve.

## Quality Bar

Before finalizing, ask:

- Does the report explain why users buy, not only what they mention?
- Does it separate satisfaction from delight?
- Does it separate complaints from return drivers?
- Does it show star-layer psychology?
- Does it produce a product direction, price band, positioning, Listing direction, A+ direction, and test checklist?
- Would the conclusion still sound true if the category name were deleted? If yes, make it more category-specific.
