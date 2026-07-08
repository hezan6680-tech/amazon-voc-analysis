from collections import Counter
import re
from statistics import median
from typing import Any, Callable


USE_CASE_KEYWORDS = {
    "Daily home use": ["home", "daily", "every day", "everyday"],
    "Small apartment / odor-sensitive home": ["apartment", "small space", "odor", "smell", "room", "bedroom"],
    "Large-cat / multi-cat household": ["large cat", "big cat", "maine coon", "multi cat", "multiple cats"],
    "Senior cat / kitten access": ["senior cat", "older cat", "kitten", "low entry", "easy entry"],
    "Dog-proof household": ["dog proof", "dog", "dogs", "keeps dog out"],
    "Travel": ["travel", "hotel", "car", "trip", "portable", "collapsible"],
    "Furniture / visible living space": ["furniture", "cabinet", "living room", "decor", "side table"],
    "Work / office calls": ["call", "calls", "meeting", "meetings", "zoom", "office"],
    "Running / workout": ["running", "run", "runner", "gym", "workout", "exercise"],
    "Outdoor / commuting": ["cycling", "bike", "walking", "traffic", "commute", "travel"],
}

ALTERNATIVE_KEYWORDS = {
    "Plastic basic product": ["plastic", "cheap plastic", "basic", "regular"],
    "Premium material alternative": ["stainless", "metal", "premium", "expensive"],
    "Enclosed or top-entry alternative": ["top entry", "covered", "enclosed", "lid"],
    "Furniture-style alternative": ["furniture", "cabinet", "side table"],
    "Travel or portable alternative": ["travel", "portable", "collapsible"],
    "Name-brand alternative": ["airpods", "apple", "bose", "shokz", "brand name", "name brand"],
}

PRICE_KEYWORDS = {
    "value": ["value", "worth", "for the money", "great deal", "affordable", "cheap", "cheaper", "budget"],
    "premium": ["expensive", "premium", "bose", "airpods", "overpriced", "price"],
}


def build_insights(classified: list[dict[str, Any]], aggregates: dict[str, Any], config: dict[str, Any], metadata: dict[str, dict[str, Any]]) -> dict[str, Any]:
    theme_summary = aggregates["theme_summary"]
    theme_lookup = {row["theme"]: row for row in theme_summary}
    top_positive = [row for row in theme_summary if row["positive_count"] > 0][:6]
    top_negative = sorted(
        [row for row in theme_summary if row["negative_count"] > 0],
        key=lambda row: (row["priority_score"], row["negative_count"]),
        reverse=True,
    )[:6]
    return_drivers = aggregates.get("return_drivers", [])[:6]

    use_cases = build_use_case_analysis(classified)
    purchase = build_purchase_drivers(classified, theme_summary, use_cases)
    satisfaction = build_satisfaction_analysis(classified, theme_summary)
    dissatisfaction = build_dissatisfaction_analysis(classified, theme_summary, return_drivers)
    opportunities = build_opportunity_areas(classified, theme_summary)
    competitive = build_competitive_analysis(classified, theme_summary)
    personas = build_personas(classified, use_cases)
    price_strategy = build_price_strategy(classified, metadata, config.get("category_name", "Product"))
    roadmap = build_product_roadmap(theme_summary, return_drivers)
    product_definition = build_product_definition(config.get("category_name", "Product"), purchase, satisfaction, dissatisfaction, opportunities, price_strategy, theme_summary)
    listing = build_listing_recommendations(config.get("category_name", "Product"), purchase, satisfaction, dissatisfaction, opportunities, use_cases)
    aplus = build_aplus_recommendations(satisfaction, dissatisfaction, opportunities, competitive)
    confidence = build_confidence_assessment(classified, aggregates)

    return {
        "category_name": config.get("category_name", "Product"),
        "executive_summary": build_executive_summary(product_definition, purchase, satisfaction, dissatisfaction, opportunities),
        "confidence": confidence,
        "purchase_drivers": purchase,
        "satisfaction": satisfaction,
        "dissatisfaction": dissatisfaction,
        "opportunity_areas": opportunities,
        "competitive": competitive,
        "personas": personas,
        "use_cases": use_cases,
        "price_strategy": price_strategy,
        "product_definition": product_definition,
        "listing": listing,
        "aplus": aplus,
        "product_roadmap": roadmap,
        "test_checklist": build_test_checklist(roadmap, return_drivers),
        "target_user": product_definition["target_user"],
        "positioning": product_definition["positioning"],
        "recommended_price_band": price_strategy["recommended_band"],
        "core_selling_points": product_definition["core_selling_points"],
        "must_have": [fmt_theme(row) for row in theme_summary if row.get("kano_type") == "must-have" and row["mention_count"] > 0][:6],
        "performance": [fmt_theme(row) for row in theme_summary if row.get("kano_type") == "performance" and row["mention_count"] > 0][:6],
        "delighter": [fmt_theme(row) for row in theme_summary if row.get("kano_type") == "delighter" and row["mention_count"] > 0][:6],
        "risk_features": [fmt_theme(row) for row in top_negative[:5]],
        "product_opportunities": [
            {
                "theme": row["theme"],
                "opportunity": f"{row['label']} is a product decision area, not just a VOC theme: {pct(row['mention_rate'])} mention rate, priority {row['priority_score']}.",
                "recommendation": first_action(row),
                "evidence": evidence_line(evidence_for_theme(classified, row["theme"], limit=1)),
            }
            for row in theme_summary[:8]
        ],
        "return_drivers": return_drivers,
        "why_buy": [row["finding"] for row in purchase["primary"] + purchase["secondary"]],
        "why_satisfied": [row["finding"] for row in satisfaction["expected"] + satisfaction["delight"]],
        "why_dissatisfied": [row["finding"] for row in dissatisfaction["major"] + dissatisfaction["return_drivers"]],
        "final_conclusion": final_conclusion(product_definition, dissatisfaction),
    }


def build_purchase_drivers(classified: list[dict[str, Any]], theme_summary: list[dict[str, Any]], use_cases: list[dict[str, Any]]) -> dict[str, list[dict[str, str]]]:
    candidates = []
    rows = sorted(
        [row for row in theme_summary if row["positive_count"] > 0],
        key=lambda row: (row["positive_count"], row["mention_count"], row["priority_score"]),
        reverse=True,
    )
    for row in rows[:8]:
        theme_id = row["theme"]
        if row["positive_count"] == 0:
            continue
        evidence = evidence_for_theme(classified, theme_id, sentiment="positive", limit=2)
        candidates.append(
            {
                "driver": row["label"],
                "finding": purchase_finding(theme_id, row),
                "insight": purchase_insight(theme_id),
                "recommendation": purchase_recommendation(theme_id),
                "evidence": evidence_line(evidence),
            }
        )
    primary = candidates[:3]
    secondary = candidates[3:6]
    if not primary and use_cases:
        case = use_cases[0]
        primary.append(
            {
                "driver": case["use_case"],
                "finding": f"Purchase intent clusters around {case['use_case']} usage.",
                "insight": "The review language is more scenario-led than spec-led; users buy when the product promises fewer daily-use compromises.",
                "recommendation": "Anchor the first image and title in the highest-intent scenario before listing technical features.",
                "evidence": case["evidence"],
            }
        )
    return {"primary": primary, "secondary": secondary}


def build_satisfaction_analysis(classified: list[dict[str, Any]], theme_summary: list[dict[str, Any]]) -> dict[str, list[dict[str, str]]]:
    expected = []
    delight = []
    for row in theme_summary:
        if row["positive_count"] <= 0:
            continue
        item = {
            "factor": row["label"],
            "finding": f"{row['label']} creates satisfaction when the product delivers the promised baseline experience.",
            "insight": satisfaction_insight(row["theme"], row.get("kano_type", "")),
            "recommendation": satisfaction_recommendation(row["theme"], row.get("kano_type", "")),
            "evidence": evidence_line(evidence_for_theme(classified, row["theme"], sentiment="positive", limit=2)),
        }
        if row.get("kano_type") == "delighter" or row["theme"] in {"value_price"}:
            delight.append(item)
        else:
            expected.append(item)
    return {"expected": expected[:5], "delight": delight[:5]}


def build_dissatisfaction_analysis(classified: list[dict[str, Any]], theme_summary: list[dict[str, Any]], return_drivers: list[dict[str, Any]]) -> dict[str, list[dict[str, str]]]:
    minor = []
    major = []
    for row in theme_summary:
        if row["negative_count"] <= 0:
            continue
        item = {
            "problem": row["label"],
            "finding": f"{row['label']} appears in negative or mixed reviews and can weaken rating momentum.",
            "insight": dissatisfaction_insight(row),
            "recommendation": first_action(row),
            "evidence": evidence_line(evidence_for_theme(classified, row["theme"], sentiment="negative", limit=2) or evidence_for_theme(classified, row["theme"], limit=2)),
        }
        if int(row.get("severity", 0)) >= 4 or row["theme"] in {r.get("theme") for r in return_drivers}:
            major.append(item)
        else:
            minor.append(item)

    return_items = []
    for row in return_drivers:
        theme_id = row["theme"]
        summary = theme_row(theme_summary, theme_id) or row
        return_items.append(
            {
                "problem": row["label"],
                "finding": f"{row['label']} is a return-risk driver, with {row.get('return_driver_count', 0)} return-risk mentions.",
                "insight": "Return language means the issue has moved beyond irritation into purchase regret, warranty burden, or public rating damage.",
                "recommendation": first_action(summary) if "product_actions" in summary else "Create a launch gate that reproduces and prevents this failure before scaling.",
                "evidence": evidence_line(evidence_for_return_theme(classified, theme_id, limit=2)),
            }
        )
    return {"minor": minor[:5], "major": major[:6], "return_drivers": return_items[:5]}


def build_opportunity_areas(classified: list[dict[str, Any]], theme_summary: list[dict[str, Any]]) -> list[dict[str, str]]:
    areas = []
    for row in theme_summary:
        if row["mention_count"] <= 0:
            continue
        negative_bias = row["negative_count"] >= row["positive_count"]
        opportunity_type = "risk-reduction" if negative_bias or row.get("kano_type") == "must-have" else "differentiation"
        evidence = evidence_for_theme(classified, row["theme"], sentiment="negative" if negative_bias else "positive", limit=2) or evidence_for_theme(classified, row["theme"], limit=2)
        if not evidence:
            continue
        recommendation = first_action(row)
        areas.append(
            {
                "area": row["label"],
                "finding": f"{row['label']} has {pct(row['mention_rate'])} mention rate, {row['negative_count']} negative mentions, and priority score {row['priority_score']}.",
                "insight": f"This is a {opportunity_type} opportunity: users are describing a concrete job-to-be-done or failure mode, not just a feature preference.",
                "recommendation": recommendation,
                "priority": round(float(row.get("priority_score", 0)), 2),
                "evidence": evidence_line(evidence),
            }
        )
    return sorted(areas, key=lambda row: row["priority"], reverse=True)[:6]


def build_competitive_analysis(classified: list[dict[str, Any]], theme_summary: list[dict[str, Any]]) -> dict[str, Any]:
    switching = []
    for alternative, keywords in ALTERNATIVE_KEYWORDS.items():
        evidence = evidence_for_keywords(classified, keywords, limit=3)
        if not evidence:
            continue
        themes = Counter()
        for review in reviews_for_keywords(classified, keywords):
            for theme in str(review.get("themes", "")).split(";"):
                if theme:
                    themes[theme] += 1
        top_theme_ids = [theme for theme, _ in themes.most_common(3)]
        top_labels = [theme_label(theme_summary, theme_id) for theme_id in top_theme_ids]
        switching.append(
            {
                "alternative": alternative,
                "finding": f"Users compare the product against {alternative}, especially around {', '.join(top_labels) or 'comfort and value'}.",
                "insight": competitive_insight(alternative),
                "recommendation": competitive_recommendation(alternative),
                "evidence": evidence_line(evidence),
            }
        )
    if not switching:
        switching.append(
            {
                "alternative": "Existing product habit or adjacent product form",
                "finding": "No single competitor dominates the review language, but users still frame the category around tradeoffs, risk, and value.",
                "insight": "The real substitute is often the user's current workaround, not only a named brand.",
                "recommendation": "Position against the specific friction users mention in reviews.",
                "evidence": evidence_line([make_evidence(row) for row in classified[:2]]),
            }
        )
    return {
        "switching": switching[:5],
        "current_vs_alternative": build_current_vs_alternative(switching),
    }


def build_personas(classified: list[dict[str, Any]], use_cases: list[dict[str, Any]]) -> dict[str, list[dict[str, str]]]:
    personas = []
    for case in use_cases[:4]:
        evidence = evidence_for_keywords(classified, USE_CASE_KEYWORDS.get(case["use_case"], []), limit=2)
        if not evidence and case.get("evidence"):
            evidence_text = case["evidence"]
        else:
            evidence_text = evidence_line(evidence)
        if not evidence_text:
            continue
        personas.append(
            {
                "persona": f"{case['use_case']} users",
                "age_range": "Not explicit in reviews; infer only from use context.",
                "use_scene": case["use_case"],
                "purchase_motivation": f"Reduce friction in {case['use_case']} while avoiding the top complaint themes.",
                "pain_point": "The product must solve the use-scene problem without creating a new cleaning, fit, reliability, usability, or expectation gap.",
                "evidence": evidence_text,
            }
        )
    if not personas:
        personas.append(
            {
                "persona": "Core category buyers",
                "age_range": "Not explicit in reviews.",
                "use_scene": "Primary use scene must be inferred from review language and product metadata.",
                "purchase_motivation": "They buy to reduce repeated daily friction, not to collect isolated features.",
                "pain_point": "Low-star reviews reveal which part of the core promise cannot fail.",
                "evidence": evidence_line([make_evidence(row) for row in classified[:2]]),
            }
        )
    return {"primary": personas[:1], "secondary": personas[1:4]}


def build_use_case_analysis(classified: list[dict[str, Any]]) -> list[dict[str, Any]]:
    rows = []
    for use_case, keywords in USE_CASE_KEYWORDS.items():
        matches = reviews_for_keywords(classified, keywords)
        if not matches:
            continue
        positive = sum(1 for row in matches if str(row.get("sentiment")) == "positive" or int(row.get("star", 0) or 0) >= 4)
        negative = sum(1 for row in matches if str(row.get("sentiment")) == "negative" or int(row.get("star", 0) or 0) <= 2)
        rows.append(
            {
                "use_case": use_case,
                "mentions": len(matches),
                "satisfaction_signal": "High" if positive >= max(1, negative * 2) else "Mixed" if positive >= negative else "Risky",
                "problem_signal": "High" if negative >= 2 else "Medium" if negative == 1 else "Low",
                "marketing_role": use_case_marketing_role(use_case, positive, negative),
                "evidence": evidence_line([make_evidence(row) for row in matches[:2]]),
            }
        )
    rows.sort(key=lambda row: (row["mentions"], row["satisfaction_signal"] == "High"), reverse=True)
    return rows[:8]


def build_price_strategy(classified: list[dict[str, Any]], metadata: dict[str, dict[str, Any]], category_name: str) -> dict[str, Any]:
    prices = [float(row["price"]) for row in metadata.values() if str(row.get("price", "")).strip()]
    value_evidence = evidence_for_keywords(classified, PRICE_KEYWORDS["value"], limit=2)
    premium_evidence = evidence_for_keywords(classified, PRICE_KEYWORDS["premium"], limit=2)
    if prices:
        mid = median(prices)
        good = f"${max(0, round(mid * 0.65))}-${round(mid * 0.85)}"
        better = f"${round(mid * 0.85)}-${round(mid * 1.15)}"
        best = f"${round(mid * 1.15)}-${round(mid * 1.45)}"
    elif "Open-Ear" in category_name or "Headphones" in category_name:
        good, better, best = "$19-$29", "$30-$59", "$60-$99+"
    elif "Litter" in category_name or "Cat" in category_name:
        good, better, best = "$15-$40", "$40-$60", "$60-$90+"
    else:
        good, better, best = "$20-$40", "$40-$80", "$80+"
    return {
        "current_price_perception": infer_price_perception(value_evidence, premium_evidence),
        "price_acceptance": "Users accept a higher price when the product visibly solves the category's repeated pain points. Premium pricing raises expectations for material quality, reliability, proof, and lower post-purchase friction.",
        "recommended_band": better,
        "tiers": [
            {"tier": "Good", "price": good, "role": "Entry/value SKU; win on the main job with honest expectations.", "evidence": evidence_line(value_evidence)},
            {"tier": "Better", "price": better, "role": "Mainstream hero SKU; add proof for the highest-priority pain points.", "evidence": evidence_line(value_evidence + premium_evidence)},
            {"tier": "Best", "price": best, "role": "Premium-proof SKU; justify with material, durability, design, warranty, or superior risk reduction.", "evidence": evidence_line(premium_evidence)},
        ],
    }


def build_product_roadmap(theme_summary: list[dict[str, Any]], return_drivers: list[dict[str, Any]]) -> dict[str, list[dict[str, str]]]:
    return_theme_ids = {row["theme"] for row in return_drivers}
    p0 = []
    p1 = []
    p2 = []
    for row in theme_summary:
        if row["mention_count"] <= 0:
            continue
        item = {
            "theme": row["label"],
            "why": roadmap_why(row, return_theme_ids),
            "action": first_action(row),
        }
        if row["theme"] in return_theme_ids or (row["negative_count"] > 0 and int(row.get("severity", 0)) >= 5):
            p0.append(item)
        elif row.get("kano_type") == "delighter":
            p2.append(item)
        elif row.get("kano_type") == "performance" or row["positive_count"] >= row["negative_count"]:
            p1.append(item)
    return {"P0": p0[:5], "P1": p1[:5], "P2": p2[:5]}


def build_product_definition(category_name: str, purchase: dict[str, list[dict[str, str]]], satisfaction: dict[str, list[dict[str, str]]], dissatisfaction: dict[str, list[dict[str, str]]], opportunities: list[dict[str, str]], price_strategy: dict[str, Any], theme_summary: list[dict[str, Any]]) -> dict[str, Any]:
    primary_driver = first_item(purchase.get("primary", []), "driver", "the primary customer job")
    top_expected = first_item(satisfaction.get("expected", []), "factor", "baseline product performance")
    top_risk = first_item(dissatisfaction.get("major", []), "problem", "core promise failure")
    target_user = infer_target_user_from_purchase(primary_driver, opportunities)
    positioning = f"{category_name} for users who want {primary_driver} and {top_expected} without accepting {top_risk}."
    must_have = [fmt_theme(row) for row in theme_summary if row.get("kano_type") == "must-have" and row["mention_count"] > 0][:5]
    performance = [fmt_theme(row) for row in theme_summary if row.get("kano_type") == "performance" and row["mention_count"] > 0][:5]
    delighter = [fmt_theme(row) for row in theme_summary if row.get("kano_type") == "delighter" and row["mention_count"] > 0][:5]
    core_selling_points = unique_keep_order([primary_driver, top_expected, f"reduced risk of {top_risk}", "review-backed proof and expectation clarity"])
    return {
        "target_user": target_user,
        "positioning": positioning,
        "recommended_price_band": price_strategy["recommended_band"],
        "core_selling_points": core_selling_points,
        "must_have_features": must_have,
        "performance_features": performance,
        "delighter_features": delighter,
        "avoid_investment": build_avoid_investment(theme_summary),
        "launch_gate": top_risk,
    }


def build_listing_recommendations(category_name: str, purchase: dict[str, list[dict[str, str]]], satisfaction: dict[str, list[dict[str, str]]], dissatisfaction: dict[str, list[dict[str, str]]], opportunities: list[dict[str, str]], use_cases: list[dict[str, Any]]) -> dict[str, Any]:
    primary = first_item(purchase.get("primary", []), "driver", "Primary customer job")
    scenario = use_cases[0]["use_case"] if use_cases else "daily use"
    risk = first_item(dissatisfaction.get("major", []), "problem", "the biggest review-risk driver")
    opportunity = opportunities[0]["area"] if opportunities else "the clearest unmet need"
    return {
        "title_direction": f"{category_name} for {scenario}, {primary}, Tested to Reduce {risk}",
        "bullet_directions": [
            f"Lead with the purchase job: {primary} for {scenario}.",
            f"Prove the most important opportunity with test or use-scene language: {opportunity}.",
            "Translate specifications into user outcomes; avoid generic feature stacking.",
            f"Address the biggest objection directly: {risk}.",
            "Use repeated customer phrases from reviews in bullets and image callouts.",
        ],
        "main_image_direction": f"Show the product solving the top use case ({scenario}) with the critical size/form/proof signal visible.",
        "aplus_module_direction": [
            "Scenario grid: show the top use cases and who the product is for.",
            f"Proof module: show how {opportunity} is solved.",
            "Expectation setting: explain the main category tradeoff honestly.",
            f"Risk reducer: show validation or warranty language for {risk}.",
        ],
    }


def build_aplus_recommendations(satisfaction: dict[str, list[dict[str, str]]], dissatisfaction: dict[str, list[dict[str, str]]], opportunities: list[dict[str, str]], competitive: dict[str, Any]) -> list[str]:
    modules = [
        "Hero: product-in-use visual that immediately shows the main use scenario and product form.",
        "Why switch: compare the current product direction against the alternatives users complain about.",
        "Fit/compatibility guide: show who it is for, who it may not suit, and what dimensions or conditions matter.",
        "Category truth module: explain the main tradeoff honestly so expectations match the product.",
    ]
    if satisfaction.get("delight"):
        modules.append(f"Delight proof: visualize {satisfaction['delight'][0]['factor']} with a review-backed claim.")
    if dissatisfaction.get("major"):
        modules.append(f"Objection module: show how {dissatisfaction['major'][0]['problem']} was tested or improved.")
    if opportunities:
        modules.append(f"Opportunity module: make {opportunities[0]['area']} a differentiating proof point.")
    if competitive.get("switching"):
        modules.append(f"Competitive module: explain why users switch from {competitive['switching'][0]['alternative']}.")
    return modules


def build_test_checklist(roadmap: dict[str, list[dict[str, str]]], return_drivers: list[dict[str, Any]]) -> list[str]:
    checks = []
    for item in roadmap.get("P0", [])[:6]:
        checks.append(f"{item['theme']}: {item['action']}")
    for row in return_drivers[:3]:
        checks.append(f"Return-risk validation: reproduce and prevent {row['label']} failures before launch.")
    return list(dict.fromkeys(checks))


def build_confidence_assessment(classified: list[dict[str, Any]], aggregates: dict[str, Any]) -> dict[str, str]:
    total = len(classified)
    top_star_share = max([float(row.get("share", 0) or 0) for row in aggregates.get("star_distribution", [])] + [0])
    empty_theme = sum(1 for row in classified if not row.get("themes"))
    if total >= 300 and top_star_share < 0.65:
        confidence = "High"
    elif total >= 80:
        confidence = "Medium"
    else:
        confidence = "Low"
    concentration = "concentrated" if top_star_share >= 0.7 else "balanced"
    return {
        "level": confidence,
        "sample_size": str(total),
        "review_concentration": f"Star distribution is {concentration}; largest star bucket share is {round(top_star_share * 100, 1)}%.",
        "theme_coverage": f"{total - empty_theme} of {total} reviews matched at least one configured VOC theme.",
        "reason": confidence_reason(confidence, total, top_star_share, empty_theme),
    }


def build_executive_summary(product_definition: dict[str, Any], purchase: dict[str, list[dict[str, str]]], satisfaction: dict[str, list[dict[str, str]]], dissatisfaction: dict[str, list[dict[str, str]]], opportunities: list[dict[str, str]]) -> list[str]:
    return [
        f"用户为什么买：核心不是堆参数，而是 {first_item(purchase.get('primary', []), 'driver', '核心使用任务')} 能减少用户反复遇到的日常摩擦。",
        f"用户为什么满意：满意来自 {first_item(satisfaction.get('expected', []), 'factor', '核心体验')} 达到预期；超预期通常来自更省事、更可靠、更好看或更低风险的具体场景。",
        f"用户为什么差评：差评集中在 {product_definition.get('launch_gate', 'comfort/reliability failure')}，这些问题会直接伤害复购、口碑和退货率。",
        f"最大机会：{opportunities[0]['area'] if opportunities else '把最高频痛点做成可证明卖点'}，用测试和视觉证据讲清楚。",
        f"新品怎么做：定位为 {product_definition['target_user']}，价格主推 {product_definition['recommended_price_band']}，先过 P0 风险门槛，再做 Delighter 差异化。",
    ]


def final_conclusion(product_definition: dict[str, Any], dissatisfaction: dict[str, list[dict[str, str]]]) -> str:
    risk = product_definition.get("launch_gate", "basic reliability")
    return f"Define the product for {product_definition['target_user']}. The brand promise should be built around the strongest purchase driver and the most credible risk reduction. The first launch gate is {risk}; if that fails, attractive style, low price, or extra features will not protect ratings, returns, or repeat purchase."


def evidence_for_theme(classified: list[dict[str, Any]], theme_id: str, sentiment: str | None = None, limit: int = 2) -> list[dict[str, str]]:
    matches = []
    for review in classified:
        for hit in review.get("themes_detail", []):
            if hit.get("id") != theme_id:
                continue
            if sentiment and hit.get("sentiment") not in {sentiment, "mixed"}:
                continue
            matches.append(make_evidence(review))
            break
    return matches[:limit]


def evidence_for_return_theme(classified: list[dict[str, Any]], theme_id: str, limit: int = 2) -> list[dict[str, str]]:
    matches = []
    for review in classified:
        if not review.get("return_risk"):
            continue
        if theme_id in str(review.get("themes", "")).split(";"):
            matches.append(make_evidence(review))
    return matches[:limit]


def evidence_for_keywords_or_themes(classified: list[dict[str, Any]], keywords: list[str], theme_ids: list[str], limit: int = 2) -> list[dict[str, str]]:
    matches = []
    for review in classified:
        text_l = str(review.get("text", "")).lower()
        if any(text_has_keyword(text_l, k) for k in keywords):
            matches.append(make_evidence(review))
    if len(matches) >= limit:
        return matches[:limit]
    for review in classified:
        evidence = make_evidence(review)
        themes = set(str(review.get("themes", "")).split(";"))
        if themes.intersection(theme_ids) and evidence not in matches:
            matches.append(evidence)
    return matches[:limit]


def evidence_for_keywords(classified: list[dict[str, Any]], keywords: list[str], limit: int = 2) -> list[dict[str, str]]:
    return [make_evidence(row) for row in reviews_for_keywords(classified, keywords)[:limit]]


def reviews_for_keywords(classified: list[dict[str, Any]], keywords: list[str]) -> list[dict[str, Any]]:
    matches = []
    for review in classified:
        text_l = str(review.get("text", "")).lower()
        if any(text_has_keyword(text_l, keyword) for keyword in keywords):
            matches.append(review)
    return matches


def make_evidence(review: dict[str, Any]) -> dict[str, str]:
    return {
        "asin": str(review.get("asin", "")),
        "star": str(review.get("star", "")),
        "quote": shorten(str(review.get("text", "")).strip(), 220),
    }


def evidence_line(items: list[dict[str, str]]) -> str:
    if not items:
        return "No direct quote matched; validate with a larger sample before using externally."
    return " | ".join(f"{item['star']}★ {item['asin']}: \"{item['quote']}\"" for item in items)


def theme_row(theme_summary: list[dict[str, Any]], theme_id: str) -> dict[str, Any] | None:
    for row in theme_summary:
        if row.get("theme") == theme_id:
            return row
    return None


def theme_label(theme_summary: list[dict[str, Any]], theme_id: str) -> str:
    row = theme_row(theme_summary, theme_id)
    return str(row.get("label", theme_id)) if row else theme_id


def first_action(row: dict[str, Any]) -> str:
    actions = str(row.get("product_actions", "")).split(" | ")
    return actions[0] if actions and actions[0] else "Create a focused validation test and reflect the proof in Listing/A+."


def first_item(items: list[dict[str, str]], key: str, fallback: str) -> str:
    return items[0].get(key, fallback) if items else fallback


def fmt_theme(row: dict[str, Any]) -> str:
    return f"{row['label']} ({pct(row['mention_rate'])} mention rate, priority {row['priority_score']})"


def pct(value: float) -> str:
    return f"{round(float(value) * 100, 1)}%"


def shorten(value: str, length: int) -> str:
    value = " ".join(value.split())
    if len(value) <= length:
        return value
    return value[: length - 3].rstrip() + "..."


def text_has_keyword(text_l: str, keyword: str) -> bool:
    key = keyword.lower().strip()
    if not key:
        return False
    if " " in key or "-" in key or "'" in key:
        return key in text_l
    return re.search(rf"\b{re.escape(key)}\b", text_l) is not None


def unique_keep_order(items: list[str]) -> list[str]:
    out = []
    seen = set()
    for item in items:
        if item and item not in seen:
            out.append(item)
            seen.add(item)
    return out


def purchase_finding(theme_id: str, row: dict[str, Any]) -> str:
    finding_map = {
        "comfort": "Comfort is a primary purchase driver because users are trying to avoid in-ear pressure and long-wear fatigue.",
        "open_awareness": "Open awareness is a purchase driver when users need music without losing traffic, office, or people awareness.",
        "fit_stability": "Fit stability converts active users because the product must stay put during running, gym, or cycling.",
        "glasses_hair_skin": "Glasses and small-ear compatibility can trigger purchase when standard earbuds fail the user's body fit.",
        "value_price": "Value matters when users want most of the premium experience without paying premium-brand prices.",
        "sound_quality": "Sound quality supports purchase, but usually after comfort and open-ear use cases are accepted.",
        "battery_charging": "Battery life supports purchase by reducing daily friction and charging anxiety.",
    }
    return finding_map.get(theme_id, f"{row['label']} contributes to purchase intent because users repeatedly describe it as part of the job they need the product to solve.")


def purchase_insight(theme_id: str) -> str:
    insight_map = {
        "comfort": "The buying job is not audiophile performance first; it is escaping the physical discomfort of traditional earbuds.",
        "open_awareness": "Open-ear products win when safety and social awareness are positioned as benefits, not as missing noise cancellation.",
        "fit_stability": "For active users, a loose fit is not a small defect; it breaks the use case.",
        "glasses_hair_skin": "Fit-sensitive users are underserved and will reward brands that prove compatibility visually.",
        "value_price": "Price/value language shows users are benchmarking against premium substitutes and looking for a rational trade-down.",
        "sound_quality": "Sound is a qualifier: good enough sound validates the open-ear compromise, but overclaiming bass can backfire.",
        "battery_charging": "Battery is a friction reducer; it rarely creates the category need but can close the sale.",
    }
    return insight_map.get(theme_id, "This driver matters because it connects the product to a concrete user job, not just a feature checklist.")


def purchase_recommendation(theme_id: str) -> str:
    recommendation_map = {
        "comfort": "Lead product definition and Listing with long-wear, non-in-ear comfort proof.",
        "open_awareness": "Show outdoor, office, and parenting/work scenes where hearing surroundings is the reason to buy.",
        "fit_stability": "Use motion tests and active-scene visuals before adding secondary feature claims.",
        "glasses_hair_skin": "Add fit-guide content for small ears, glasses, hair, and sensitive ears.",
        "value_price": "Use value framing carefully: compare proof and warranty, not just low price.",
        "sound_quality": "Claim clear sound and tuned EQ, but set open-ear bass and volume expectations honestly.",
        "battery_charging": "Translate battery life into daily scenarios and charging reliability proof.",
    }
    return recommendation_map.get(theme_id, "Turn this driver into a proof-backed selling point in product definition, images, bullets, and A+.")


def satisfaction_insight(theme_id: str, kano_type: str) -> str:
    if kano_type == "must-have":
        return "This is expected satisfaction: users notice it positively, but failure quickly becomes a trust problem."
    if theme_id == "value_price":
        return "Value becomes delight when users feel they captured most of a premium alternative at a lower price."
    if kano_type == "delighter":
        return "This is a differentiator: it may not be the reason every user buys, but it makes the product more memorable."
    return "This is performance satisfaction: better execution can lift ratings and conversion, but poor execution creates objections."


def satisfaction_recommendation(theme_id: str, kano_type: str) -> str:
    if kano_type == "must-have":
        return "Convert this into a launch gate and only use it as a claim when it has test proof."
    if kano_type == "delighter":
        return "Use this in imagery, A+ modules, and variant strategy after P0 risks are controlled."
    return "Use this as a proof-backed bullet or comparison module, not a generic claim."


def dissatisfaction_insight(row: dict[str, Any]) -> str:
    if int(row.get("severity", 0)) >= 5:
        return "This is a major frustration because failure undermines the core product promise and can trigger returns."
    if row.get("kano_type") == "performance":
        return "This is a performance gap: users may tolerate it at low price, but it caps rating ceiling and premium pricing."
    return "This is a minor-to-moderate complaint unless it appears with fit failure, return language, or low-star reviews."


def competitive_insight(alternative: str) -> str:
    if "AirPods" in alternative:
        return "Switching from in-ear/AirPods-type products is usually driven by ear pressure, blocked awareness, or fit issues."
    if "Bose" in alternative:
        return "Bose signals the premium benchmark: users expect design and trust, but price creates room for value challengers."
    if "SHOKZ" in alternative:
        return "SHOKZ/bone-conduction alternatives define safety and sport credibility; challengers must prove sound, comfort, and value."
    return "Alternative-product comparison means users are judging tradeoffs, trust, price, and proof, not only feature count."


def competitive_recommendation(alternative: str) -> str:
    if "AirPods" in alternative:
        return "Position around non-in-ear comfort and awareness; do not fight AirPods on ecosystem claims."
    if "Bose" in alternative:
        return "Offer a clear good-better-best value story and avoid premium pricing without call, leakage, and design proof."
    if "SHOKZ" in alternative:
        return "Compete with sport/safety proof and explain how this form factor improves comfort or style."
    return "Build comparison claims around the specific switch reason found in reviews, and avoid attacking alternatives on dimensions the product cannot prove."


def build_current_vs_alternative(switching: list[dict[str, str]]) -> list[dict[str, str]]:
    rows = []
    for item in switching:
        rows.append(
            {
                "alternative": item["alternative"],
                "why_users_switch": item["insight"],
                "current_advantage": "Comfort, awareness, value, or scenario fit when proven in reviews.",
                "current_shortfall": "Reliability, fit edge cases, call quality, leakage, or premium proof gaps.",
            }
        )
    return rows


def infer_scene_from_keywords(keywords: list[str]) -> str:
    if any(k in keywords for k in ["call", "meeting", "zoom"]):
        return "Office and work calls"
    if any(k in keywords for k in ["running", "gym", "workout"]):
        return "Running and workouts"
    if any(k in keywords for k in ["cycling", "traffic"]):
        return "Cycling and outdoor movement"
    return "Daily long-wear use"


def persona_pain_point(name: str) -> str:
    if "Office" in name:
        return "Needs awareness and comfort, but call quality and leakage can hurt professional use."
    if "Runners" in name:
        return "Needs secure fit and safety awareness; falling out breaks the entire use case."
    if "Cyclists" in name:
        return "Needs traffic awareness and battery life without weak outdoor volume."
    return "Needs proof that the product works with smaller ears, glasses, hair, or sensitivity."


def use_case_marketing_role(use_case: str, positive: int, negative: int) -> str:
    if positive > negative:
        return f"Use as a marketing scene for {use_case}."
    if negative > positive:
        return f"Treat {use_case} as a risk scene until tested."
    return f"Use {use_case} with expectation-setting language."


def infer_price_perception(value_evidence: list[dict[str, str]], premium_evidence: list[dict[str, str]]) -> str:
    if value_evidence and premium_evidence:
        return "Value-sensitive but premium-aware: users compare against expensive brands and reward credible trade-downs."
    if value_evidence:
        return "Value-led: users praise affordable price when comfort and sound are good enough."
    if premium_evidence:
        return "Premium-sensitive: higher price raises expectations for bass, calls, fit, and reliability."
    return "Implicit mid-market: price is not the dominant complaint, so proof and expectation-setting matter more than discounting."


def roadmap_why(row: dict[str, Any], return_theme_ids: set[str]) -> str:
    if row["theme"] in return_theme_ids:
        return "P0 because it appears in return-risk language."
    if int(row.get("severity", 0)) >= 5 and row["negative_count"] > 0:
        return "P0 because failure can create low-star reviews or warranty burden."
    if row.get("kano_type") == "performance":
        return "P1 because better execution can lift rating ceiling and conversion."
    return "P2 because it differentiates the product after core risks are controlled."


def infer_target_user_from_purchase(primary_driver: str, opportunities: list[dict[str, str]]) -> str:
    if opportunities:
        return f"category users with {opportunities[0]['area'].lower()} needs"
    return f"category users buying for {primary_driver.lower()}"


def build_avoid_investment(theme_summary: list[dict[str, Any]]) -> list[str]:
    low_signal = [row for row in theme_summary if row["mention_count"] <= 1 and row["priority_score"] < 1]
    avoid = [f"Do not overinvest in {row['label']} until stronger VOC evidence appears." for row in low_signal[:3]]
    avoid.append("Do not invest in premium claims before must-have failure risks are controlled and proved.")
    return avoid


def confidence_reason(confidence: str, total: int, top_star_share: float, empty_theme: int) -> str:
    reasons = [f"{total} reviews analyzed"]
    if top_star_share >= 0.7:
        reasons.append("ratings are concentrated in one star bucket, so negative-risk conclusions need more low-star data")
    if empty_theme:
        reasons.append(f"{empty_theme} reviews did not match configured themes")
    return f"{confidence} confidence because " + "; ".join(reasons) + "."
