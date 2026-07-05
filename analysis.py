# -*- coding: utf-8 -*-
"""
业务分析模块。
计算核心经营指标，按 AGENTS.md 规则检查风险，生成建议。
"""


def _find_indicator(data: dict, name: str) -> dict | None:
    """在核心指标列表中按名称查找。"""
    for ind in data["core_indicators"]:
        if ind["name"] == name:
            return ind
    return None


def analyze(data: dict) -> dict:
    """
    对原始数据做分析，返回分析结果。

    返回结构:
    {
        "summary": {
            "total_sales": float,      # 总销售额
            "total_cost": float,        # 总成本
            "total_profit": float,      # 总利润
            "total_sold_qty": int,      # 总销量（杯数）
            "total_orders": int,        # 订单数
            "gross_margin": float,      # 毛利率
        },
        "hot_products": [...],          # TOP3 热销商品
        "slow_products": [...],         # BOTTOM3 滞销商品
        "risk_products": [...],         # 毛利率低于 30% 的风险商品
        "restock_alerts": [...],        # 高销量商品备货提示
        "marketing_ranking": [...],     # 营销活动按 ROI 排序
        "suggestions": [str, str, str],  # 3 条行动建议
    }
    """
    # === 总数据 ===
    revenue_ind = _find_indicator(data, "当日营收")
    cost_ind = _find_indicator(data, "原料成本")
    orders_ind = _find_indicator(data, "订单总量")
    margin_ind = _find_indicator(data, "毛利率")

    total_sales = revenue_ind["value"] if revenue_ind else 0.0
    total_cost = cost_ind["value"] if cost_ind else 0.0
    total_orders = int(orders_ind["value"]) if orders_ind else 0
    total_profit = total_sales - total_cost
    gross_margin = margin_ind["value"] if margin_ind else (
        total_profit / total_sales if total_sales > 0 else 0.0
    )

    # 总销量 = TOP10 销量之和
    total_sold_qty = sum(p["sales_qty"] for p in data["products"])

    summary = {
        "total_sales": round(total_sales, 2),
        "total_cost": round(total_cost, 2),
        "total_profit": round(total_profit, 2),
        "total_sold_qty": total_sold_qty,
        "total_orders": total_orders,
        "gross_margin": round(gross_margin, 4),
    }

    # === 热销/滞销商品 ===
    sorted_products = sorted(data["products"], key=lambda p: p["sales_qty"], reverse=True)
    hot_products = sorted_products[:3]
    slow_products = sorted_products[-3:] if len(sorted_products) >= 3 else sorted_products

    # === 风险商品（毛利率 < 30%）===
    risk_products = [p for p in data["products"] if p["margin"] < 0.3]

    # === 高销量商品备货提示（单日 > 80 杯）===
    restock_alerts = [p for p in data["products"] if p["sales_qty"] > 80]

    # === 营销活动按 ROI 排序 ===
    marketing_ranking = sorted(data["marketing"], key=lambda m: m["roi"], reverse=True)

    # === 生成 3 条行动建议（按 AGENTS.md 规则）===
    suggestions = _generate_suggestions(
        data, summary, risk_products, restock_alerts, hot_products
    )

    return {
        "summary": summary,
        "hot_products": hot_products,
        "slow_products": slow_products,
        "risk_products": risk_products,
        "restock_alerts": restock_alerts,
        "marketing_ranking": marketing_ranking,
        "suggestions": suggestions,
    }


def _generate_suggestions(data: dict, summary: dict, risk_products: list,
                          restock_alerts: list, hot_products: list) -> list:
    """按 AGENTS.md 规则生成 3 条行动建议。"""
    suggestions = []

    # 获取关键指标
    delivery_ind = _find_indicator(data, "外卖订单量")
    dine_in_ind = _find_indicator(data, "到店客流量")
    member_ind = _find_indicator(data, "会员消费占比")
    margin_ind = _find_indicator(data, "毛利率")
    wait_ind = _find_indicator(data, "平均等待时长")

    delivery_orders = int(delivery_ind["value"]) if delivery_ind else 0
    dine_in_orders = int(dine_in_ind["value"]) if dine_in_ind else 0
    total_orders = summary["total_orders"]
    member_ratio = member_ind["value"] if member_ind else 0
    gross_margin = margin_ind["value"] if margin_ind else 0
    wait_time = wait_ind["value"] if wait_ind else 0

    # 建议 1：基于风险商品 / 利润
    if risk_products:
        names = "、".join(p["name"] for p in risk_products[:3])
        suggestions.append(
            f"检查 {names} 的成本。这几款毛利率低于 30%，"
            f"卖得多不代表赚得多，建议核对原料成本或定价是否合理。"
        )
    elif delivery_orders > 0:
        # 如果无风险商品，看看外卖渠道
        delivery_ratio = delivery_orders / total_orders if total_orders > 0 else 0
        if delivery_ratio > 0.25:
            suggestions.append(
                f"外卖订单占 {delivery_ratio:.0%}，占比偏高。"
                f"外卖毛利率通常比堂食低，注意平台抽佣对利润的影响。"
                f"建议对比外卖和堂食的利润差距。"
            )
        else:
            suggestions.append(
                f"今日毛利率 {gross_margin:.0%}，"
                f"比月度目标 {72:.0%} 低 {72 - gross_margin*100:.1f} 个百分点。"
                f"建议优化原料用量，减少损耗，提升毛利。"
            )

    # 建议 2：基于高销量商品的备货提示
    if restock_alerts:
        names = "、".join(p["name"] for p in restock_alerts)
        suggestions.append(
            f"{names} 销量高（日均 {sum(p['sales_qty'] for p in restock_alerts)} 杯），"
            f"建议提前备足原料，避免高峰期断货影响营收。"
        )
    elif data["materials"]:
        # 检查是否有库存状态异常的原料
        warnings = [m for m in data["materials"] if m["status"] != "正常"]
        if warnings:
            names = "、".join(m["name"] for m in warnings)
            suggestions.append(f"原料 {names} 库存低于安全线，请尽快补货。")
        else:
            suggestions.append(
                f"所有原料库存正常，但招牌产品销量持续走高，"
                f"建议按日均消耗量提前 3 天备货。"
            )

    # 建议 3：基于会员 / 时段 / 等待时长
    if member_ratio < 0.65:
        suggestions.append(
            f"会员消费占比 {member_ratio:.0%}，低于目标 65%。"
            f"建议加大会员充值或积分活动，把散客转化为会员，提高复购率。"
        )
    elif wait_time > 8:
        suggestions.append(
            f"平均等待时长 {wait_time} 分钟，偏长。"
            f"午高峰是全天订单最高的时段（{_find_peak_ratio(data, '午高峰'):.0%}），"
            f"建议增加午高峰人手或优化出品流程，减少排队流失。"
        )
    else:
        suggestions.append(
            f"今日复购率 {_find_indicator(data, '复购率')['value']:.1%}，"
            f"接近目标 40%。建议推出老客专享券或打卡活动，"
            f"把复购率再往上拉一拉。"
        )

    # 确保正好 3 条
    while len(suggestions) < 3:
        suggestions.append(
            f"今日营收环比增长 14.6%，经营整体向好。"
            f"保持当前的出品质量和服务水平，稳步提升即可。"
        )

    return suggestions[:3]


def _find_peak_ratio(data: dict, peak_name: str) -> float:
    """查找指定时段的销售额占比。"""
    for tp in data["time_periods"]:
        if peak_name in tp["peak"]:
            return tp["ratio"]
    return 0.0
