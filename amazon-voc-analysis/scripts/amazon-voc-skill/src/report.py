from pathlib import Path
from typing import Any


def render_report(
    output_dir: str | Path,
    classified: list[dict[str, Any]],
    aggregates: dict[str, Any],
    insights: dict[str, Any],
    config: dict[str, Any],
    template_path: str | Path,
) -> str:
    output_dir = Path(output_dir)
    template = Path(template_path).read_text(encoding="utf-8")
    body = build_body(classified, aggregates, insights, config)
    report = template.replace("{{ report_body }}", body)
    report = report.replace("{{ category_name }}", config.get("category_name", "Amazon Category"))
    report_path = output_dir / "voc_report.md"
    report_path.write_text(report, encoding="utf-8")

    write_bar_svg(output_dir / "theme_mentions.svg", "Theme Mention Rate", aggregates["theme_summary"][:10], "label", "mention_rate")
    write_bar_svg(output_dir / "star_distribution.svg", "Star Distribution", aggregates["star_distribution"], "star", "share")
    return str(report_path)


def build_body(classified: list[dict[str, Any]], aggregates: dict[str, Any], insights: dict[str, Any], config: dict[str, Any]) -> str:
    sections = [
        section_executive_summary(insights),
        section_sample_method(aggregates, insights, config),
        section_voc_so_what(aggregates, insights),
        section_purchase_drivers(insights),
        section_satisfaction(insights),
        section_dissatisfaction(insights),
        section_unmet_needs(insights),
        section_competitive(insights),
        section_personas(insights),
        section_use_cases(insights),
        section_product_definition(insights),
        section_price_strategy(insights),
        section_listing_aplus(insights),
        section_roadmap(insights),
        section_star_layers(classified),
        section_brand_form_context(aggregates),
        section_final(insights),
    ]
    return "\n\n".join(section for section in sections if section)


def section_executive_summary(insights: dict[str, Any]) -> str:
    return f"""## 0. Executive Summary - 老板 30 秒看懂版

**Finding**  
{bullet_list(insights["executive_summary"])}

**Insight**  
这份 VOC 的核心不是“哪个主题最高频”，而是用户在核心任务、风险容忍、价格预期和使用摩擦之间做取舍。

**Recommendation**  
产品经理、研发、品牌和 Amazon 运营应围绕 P0 风险门槛、可证明卖点和 A+ 预期管理共用同一套决策语言。"""


def section_sample_method(aggregates: dict[str, Any], insights: dict[str, Any], config: dict[str, Any]) -> str:
    confidence = insights["confidence"]
    return f"""## 1. 样本、方法与置信度

**Finding**  
本次样本共 `{aggregates['total_reviews']}` 条评论，类目为 `{config.get('category_name', 'Amazon Category')}`。每条评论允许同时命中多个 VOC 主题，所以主题提及率不是互斥比例。

{markdown_table(aggregates["star_distribution"])}

置信度评估：`{confidence['level']}`。{confidence['review_concentration']} {confidence['theme_coverage']}

**Insight**  
{confidence['reason']} 这意味着报告可用于方向性产品和运营决策，但若要做定价、量产或大预算投放，仍应补充更多低星、竞品、价格带和时间维度样本。

**Recommendation**  
把本报告作为“决策假设 + 优先级框架”，后续用更多竞品评论验证 P0 风险、价格带和核心人群。"""


def section_voc_so_what(aggregates: dict[str, Any], insights: dict[str, Any]) -> str:
    rows = aggregates["theme_summary"][:8]
    top_risk = insights["product_definition"].get("launch_gate", "core reliability")
    return f"""## 2. VOC 总览：So What

**Finding**  
最高频和最高优先级主题如下，但它们的意义不是排名，而是定义产品承诺的边界：

{markdown_table(rows, ['theme', 'label', 'mention_rate', 'positive_mention_rate', 'negative_mention_rate', 'kano_type', 'priority_score'])}

**Insight**  
本类目的品类矛盾很清楚：用户想减少日常摩擦，但一旦 {top_risk} 失败，用户会迅速从“可以接受”转向“产品不可信”。

**Recommendation**  
新品定义要先写清楚 P0 不可失败项，再写 Performance 拉分项，最后才写 Delighter。不要把所有高频词都堆进 Listing。"""


def section_purchase_drivers(insights: dict[str, Any]) -> str:
    primary = insights["purchase_drivers"]["primary"]
    secondary = insights["purchase_drivers"]["secondary"]
    return f"""## 3. 购买动机分析

**Finding**  
Primary Purchase Drivers：

{consulting_rows(primary, "driver")}

Secondary Purchase Drivers：

{consulting_rows(secondary, "driver")}

**Insight**  
用户最终下单通常不是因为“参数更多”，而是因为当前替代品在核心使用任务、清理/维护、可靠性、适配性或价格上制造了日常摩擦。

**Recommendation**  
首图和标题优先表达购买任务：谁在什么场景下为什么要换成这个产品。参数应作为证明，而不是主叙事。"""


def section_satisfaction(insights: dict[str, Any]) -> str:
    expected = insights["satisfaction"]["expected"]
    delight = insights["satisfaction"]["delight"]
    return f"""## 4. 满意点分析：Expected vs Delight

**Finding**  
Expected Satisfaction（符合预期）：

{consulting_rows(expected, "factor")}

Delight Factors（超出预期）：

{consulting_rows(delight, "factor")}

**Insight**  
基础体验达标往往只是合格线；真正能制造惊喜的是让用户少一点清理、少一点担心、少一点失败、或在关键场景里少一点妥协。

**Recommendation**  
把 Expected 写进 QA 和基础卖点证明；把 Delight 放进图片、A+、变体和短视频场景里放大。"""


def section_dissatisfaction(insights: dict[str, Any]) -> str:
    data = insights["dissatisfaction"]
    return f"""## 5. 差评与退货分析

**Finding**  
Major Frustrations（重大痛点）：

{consulting_rows(data["major"], "problem")}

Minor Complaints（轻微抱怨）：

{consulting_rows(data["minor"], "problem")}

Return Drivers（退货驱动因素）：

{consulting_rows(data["return_drivers"], "problem")}

**Insight**  
轻微抱怨会限制满意度，重大痛点会伤害口碑，退货驱动会直接带来退款、差评和客服成本。三者不能用同一个优先级处理。

**Recommendation**  
研发优先解决 Return Drivers 和 Major Frustrations；运营端不要在 Listing 中放大尚未被测试证明的高风险承诺。"""


def section_unmet_needs(insights: dict[str, Any]) -> str:
    rows = insights["opportunity_areas"]
    return f"""## 6. 未满足需求与 Opportunity Areas

**Finding**  
{consulting_rows(rows, "area")}

**Insight**  
这些机会不是“再加一个功能”，而是用户反复暴露的未完成任务：产品必须更省事、更可靠、更符合真实使用场景，并且把高风险问题讲清楚、测扎实。

**Recommendation**  
把 Top Opportunity 变成 PRD 里的验收条件、Listing 里的证明语言和 A+ 里的可视化模块。"""


def section_competitive(insights: dict[str, Any]) -> str:
    competitive = insights["competitive"]
    return f"""## 7. Competitive Switching Analysis

**Finding**  
用户拿这些替代品或心智对象做比较：

{consulting_rows(competitive["switching"], "alternative")}

Current Product vs Alternative Product：

{markdown_table(competitive["current_vs_alternative"])}

**Insight**  
最大的替代品不一定是某一个品牌，而是用户已经拥有的旧产品、同类不同形态、低价基础款、高价升级款，以及“继续忍受现有麻烦”的旧习惯。

**Recommendation**  
竞争叙事要写“为什么切换”：从耳道压力、环境感知、运动不掉、性价比或佩戴兼容切入，而不是泛泛宣称更好。"""


def section_personas(insights: dict[str, Any]) -> str:
    personas = insights["personas"]
    rows = personas.get("primary", []) + personas.get("secondary", [])
    return f"""## 8. User Persona Analysis

**Finding**  
{markdown_table(rows, ['persona', 'age_range', 'use_scene', 'purchase_motivation', 'pain_point', 'evidence'])}

**Insight**  
Persona 不是人口统计标签，而是“使用场景 + 痛点 + 替代品失败原因”的组合。评论没有明确年龄时，只能做轻量推断。

**Recommendation**  
Amazon 运营应为不同 Persona 准备不同图片和 A+ 模块：办公室用户看通话/漏音，运动用户看稳定/安全，小耳和眼镜用户看 fit guide。"""


def section_use_cases(insights: dict[str, Any]) -> str:
    rows = insights["use_cases"]
    return f"""## 9. Use Case Analysis

**Finding**  
{markdown_table(rows, ['use_case', 'mentions', 'satisfaction_signal', 'problem_signal', 'marketing_role', 'evidence'])}

**Insight**  
高频场景不等于都适合主推。满意度高且问题少的场景适合做首图和视频；问题多的场景必须先通过测试或预期管理。

**Recommendation**  
把最高潜力场景作为首图/视频主叙事，把高风险场景放到 A+ 的说明和测试证明里。"""


def section_product_definition(insights: dict[str, Any]) -> str:
    data = insights["product_definition"]
    rows = [
        {"item": "推荐目标用户", "recommendation": data["target_user"]},
        {"item": "推荐价格带", "recommendation": data["recommended_price_band"]},
        {"item": "推荐产品定位", "recommendation": data["positioning"]},
        {"item": "推荐核心卖点", "recommendation": "; ".join(data["core_selling_points"])},
        {"item": "Must-Have Features", "recommendation": "; ".join(data["must_have_features"])},
        {"item": "Performance Features", "recommendation": "; ".join(data["performance_features"])},
        {"item": "Delighter Features", "recommendation": "; ".join(data["delighter_features"])},
        {"item": "不建议投入资源的功能", "recommendation": "; ".join(data["avoid_investment"])},
    ]
    return f"""## 10. 产品定义与功能策略

**Finding**  
{markdown_table(rows)}

**Insight**  
产品定义的关键不是把所有声音平均化，而是分清：哪些失败会毁掉评分，哪些做好会拉高转化，哪些只是锦上添花。

**Recommendation**  
PRD 第一页写目标用户、定位、价格带和 P0 launch gate；功能列表按 Must-Have / Performance / Delighter 分层。"""


def section_price_strategy(insights: dict[str, Any]) -> str:
    data = insights["price_strategy"]
    return f"""## 11. Price Strategy

**Finding**  
当前价格感知：{data['current_price_perception']}

用户价格接受度：{data['price_acceptance']}

Good / Better / Best 三级策略：

{markdown_table(data["tiers"], ['tier', 'price', 'role', 'evidence'])}

**Insight**  
用户愿意为明确解决核心痛点的产品付费，但高价会立刻放大对材料、可靠性、使用便利、售后信任和证据充分性的要求。

**Recommendation**  
主推 Better 价格带；Good 用来抢性价比流量，Best 必须有明确设计、麦克风、可靠性或品牌证明，不要只靠外观溢价。"""


def section_listing_aplus(insights: dict[str, Any]) -> str:
    listing = insights["listing"]
    return f"""## 12. Listing 与 A+ 页面建议

**Finding**  
标题方向：`{listing['title_direction']}`

五点方向：
{bullet_list(listing["bullet_directions"])}

主图方向：{listing['main_image_direction']}

A+ 模块方向：
{bullet_list(listing["aplus_module_direction"])}

补充 A+ 模块：
{bullet_list(insights["aplus"])}

**Insight**  
Listing 负责转化，A+ 负责解释和降低预期偏差。页面必须讲清楚适合谁、不适合谁、解决什么核心痛点，以及哪些 trade-off 已经被测试控制。

**Recommendation**  
不要写空泛品牌宣言。每个主卖点都要能回到评论证据、测试证据或场景证据。"""


def section_roadmap(insights: dict[str, Any]) -> str:
    roadmap = insights["product_roadmap"]
    rows = []
    for priority in ["P0", "P1", "P2"]:
        for item in roadmap.get(priority, []):
            rows.append({"priority": priority, "theme": item["theme"], "why": item["why"], "action": item["action"]})
    return f"""## 13. Product Roadmap 与测试清单

**Finding**  
{markdown_table(rows)}

测试清单：
{bullet_list(insights["test_checklist"])}

**Insight**  
P0 是“不解决就产生差评/退货”的问题，P1 是“解决后显著提升满意度”的问题，P2 是“形成差异化”的问题。

**Recommendation**  
每个 P0 都设置 launch gate；每个 P1 都绑定 Listing proof；每个 P2 都进入图片、变体、A+ 或下一版本规划。"""


def section_star_layers(classified: list[dict[str, Any]]) -> str:
    specs = [
        ("5星", lambda s: s == 5, "提炼可放大的核心卖点。"),
        ("4星", lambda s: s == 4, "识别“好但还差一点”的优化点。"),
        ("3星", lambda s: s == 3, "识别犹豫点和预期偏差。"),
        ("1-2星", lambda s: s <= 2, "识别退货、差评和不可接受缺陷。"),
    ]
    rows = []
    for label, predicate, so_what in specs:
        subset = [row for row in classified if predicate(int(row.get("star", 0) or 0))]
        themes: dict[str, int] = {}
        for review in subset:
            for hit in review.get("themes_detail", []):
                themes[hit["label"]] = themes.get(hit["label"], 0) + 1
        top = "; ".join(f"{theme}:{count}" for theme, count in sorted(themes.items(), key=lambda item: item[1], reverse=True)[:5])
        rows.append({"star_layer": label, "review_count": len(subset), "top_themes": top or "暂无", "so_what": so_what})
    return f"""## 14. 星级分层洞察

**Finding**  
{markdown_table(rows)}

**Insight**  
高星负责告诉我们“卖什么”，中星告诉我们“哪里还不够好”，低星告诉我们“什么不能失败”。

**Recommendation**  
不要把全量评论混在一起看。产品、Listing 和测试决策应分别读取 5星、3-4星、1-2星的不同含义。"""


def section_brand_form_context(aggregates: dict[str, Any]) -> str:
    brand_rows = compact_matrix(aggregates.get("brand_theme_matrix", []))
    form_rows = compact_matrix(aggregates.get("form_factor_theme_matrix", []))
    return f"""## 15. 品牌与产品形态上下文

**Finding**  
品牌/ASIN 维度：

{markdown_table(brand_rows)}

产品形态维度：

{markdown_table(form_rows)}

**Insight**  
如果输入数据缺少品牌或形态字段，这一节只能作为上下文，不能替代真实竞品对比。

**Recommendation**  
下次输入建议补齐 brand、product_name、price、form_factor，用于更可靠地拆解竞品护城河和攻击面。"""


def section_final(insights: dict[str, Any]) -> str:
    return f"""## 16. 最终 VOC 结论

**Finding**  
{insights['final_conclusion']}

**Insight**  
这个 Skill 的目标不是生成一份评论统计说明书，而是把用户声音翻译成产品定义、研发优先级、品牌叙事和 Amazon 转化动作。

**Recommendation**  
下一步围绕三个动作推进：验证 P0 风险、把核心卖点做成可视化证据、用 Good / Better / Best 价格策略测试转化弹性。"""


def consulting_rows(rows: list[dict[str, Any]], label_key: str) -> str:
    if not rows:
        return "暂无足够证据形成稳定结论。"
    parts = []
    for row in rows:
        label = row.get(label_key, "")
        parts.append(
            f"- **{label}**\n"
            f"  - Finding: {row.get('finding', '')}\n"
            f"  - Insight: {row.get('insight', '')}\n"
            f"  - Recommendation: {row.get('recommendation', '')}\n"
            f"  - Evidence: {row.get('evidence', '')}"
        )
    return "\n".join(parts)


def compact_matrix(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    compact = []
    for row in rows:
        rates = [(key.replace("_rate", ""), value) for key, value in row.items() if key.endswith("_rate") and value]
        rates.sort(key=lambda item: item[1], reverse=True)
        compact.append(
            {
                "group": row.get("group", ""),
                "review_count": row.get("review_count", ""),
                "top_themes": "; ".join(f"{theme}:{round(float(rate) * 100, 1)}%" for theme, rate in rates[:4]),
            }
        )
    return compact


def markdown_table(rows: list[dict[str, Any]], columns: list[str] | None = None) -> str:
    if not rows:
        return "暂无数据。"
    columns = columns or list(rows[0].keys())
    header = "| " + " | ".join(columns) + " |"
    sep = "| " + " | ".join(["---"] * len(columns)) + " |"
    lines = [header, sep]
    for row in rows:
        lines.append("| " + " | ".join(escape_markdown_cell(row.get(col, "")) for col in columns) + " |")
    return "\n".join(lines)


def bullet_list(items: list[str]) -> str:
    return "\n".join(f"- {item}" for item in items) if items else "- 暂无建议。"


def escape_markdown_cell(value: Any) -> str:
    return str(value).replace("\n", " ").replace("|", "\\|")


def write_bar_svg(path: Path, title: str, rows: list[dict[str, Any]], label_key: str, value_key: str) -> None:
    width = 900
    row_h = 34
    height = 70 + row_h * max(1, len(rows))
    max_value = max([float(row.get(value_key, 0) or 0) for row in rows] + [0.01])
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        f'<text x="24" y="34" font-family="Arial" font-size="22" font-weight="700" fill="#111827">{escape_xml(title)}</text>',
    ]
    for i, row in enumerate(rows):
        y = 62 + i * row_h
        label = str(row.get(label_key, ""))
        value = float(row.get(value_key, 0) or 0)
        bar_w = int((value / max_value) * 520)
        parts.append(f'<text x="24" y="{y+18}" font-family="Arial" font-size="13" fill="#374151">{escape_xml(label[:42])}</text>')
        parts.append(f'<rect x="320" y="{y}" width="{bar_w}" height="20" rx="3" fill="#2563eb"/>')
        parts.append(f'<text x="{330 + bar_w}" y="{y+15}" font-family="Arial" font-size="12" fill="#111827">{round(value*100,1)}%</text>')
    parts.append("</svg>")
    path.write_text("\n".join(parts), encoding="utf-8")


def escape_xml(value: str) -> str:
    return value.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
