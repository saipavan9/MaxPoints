"""Calculate reward points and find optimal card for each transaction."""
import math
from sqlalchemy.orm import Session
from app.models.models import Card, RewardRule, Transaction


def calculate_points(card: Card, amount: float, category: str) -> dict:
    """Calculate points/cashback earned on a transaction for a given card."""
    # Check exclusions
    excluded = card.excluded_categories or []
    if category in excluded:
        return {"points": 0, "value": 0, "excluded": True, "is_cashback": card.card_type == "cashback"}

    # Get accelerated rule for this category
    rule = None
    for r in card.reward_rules:
        if r.category == category and r.is_active:
            rule = r
            break

    if card.card_type == "cashback":
        rate = rule.cashback_rate if rule else card.base_cashback_rate
        cashback = amount * rate
        return {
            "points": round(cashback, 2),
            "value": round(cashback, 2),
            "is_cashback": True,
            "rate": rate,
            "excluded": False,
        }
    else:
        multiplier = rule.multiplier if rule else 1.0
        base_points = math.floor(amount / card.base_denominator) * card.points_per_unit
        total_points = math.floor(base_points * multiplier)
        value = total_points * card.point_value
        return {
            "points": total_points,
            "value": round(value, 2),
            "multiplier": multiplier,
            "is_cashback": False,
            "excluded": False,
        }


def analyze_transactions(
    db: Session,
    transactions: list[dict],
    card_id: str,
    portfolio_card_ids: list[str],
) -> dict:
    """
    Analyze transactions: calculate points earned and find optimal card.
    Returns full analysis with per-transaction and category breakdowns.
    """
    # Load cards with rules
    card = db.query(Card).filter(Card.id == card_id).first()
    if not card:
        raise ValueError(f"Card {card_id} not found")

    portfolio_cards = db.query(Card).filter(Card.id.in_(portfolio_card_ids)).all()
    if not portfolio_cards:
        portfolio_cards = [card]

    analyzed = []
    categories = {}

    for txn in transactions:
        amount = txn["amount"]
        category = txn["category"]

        # Points earned on current card
        earned = calculate_points(card, amount, category)

        # Find best card in portfolio
        best_card = card
        best_value = earned["value"]
        for pc in portfolio_cards:
            pc_result = calculate_points(pc, amount, category)
            if pc_result["value"] > best_value:
                best_value = pc_result["value"]
                best_card = pc

        missed_value = round(best_value - earned["value"], 2)
        should_switch = best_card.id != card_id and missed_value > 0

        analyzed.append({
            **txn,
            "earned": earned,
            "best_card_id": best_card.id,
            "best_card_name": best_card.name,
            "best_card_value": round(best_value, 2),
            "missed_value": missed_value,
            "should_switch": should_switch,
        })

        # Category aggregation
        if category not in categories:
            categories[category] = {
                "spend": 0, "earned": 0, "missed": 0,
                "count": 0, "best_cards": {},
            }
        categories[category]["spend"] += amount
        categories[category]["earned"] += earned["value"]
        categories[category]["missed"] += missed_value
        categories[category]["count"] += 1

        if should_switch:
            bc_name = best_card.name
            categories[category]["best_cards"][bc_name] = (
                categories[category]["best_cards"].get(bc_name, 0) + missed_value
            )

    total_spend = sum(t["amount"] for t in analyzed)
    total_earned = sum(t["earned"]["value"] for t in analyzed)
    total_missed = sum(t["missed_value"] for t in analyzed)
    total_optimal = total_earned + total_missed
    efficiency = round((total_earned / total_optimal * 100) if total_optimal > 0 else 100, 1)

    # Card comparison
    card_comparison = []
    for pc in portfolio_cards:
        pc_total = sum(calculate_points(pc, t["amount"], t["category"])["value"] for t in transactions)
        card_comparison.append({
            "card_id": pc.id,
            "card_name": pc.name,
            "card_color": pc.color,
            "total_value": round(pc_total, 2),
            "is_current": pc.id == card_id,
        })
    card_comparison.sort(key=lambda x: x["total_value"], reverse=True)

    # Recommendations
    recommendations = []
    for cat, data in sorted(categories.items(), key=lambda x: x[1]["missed"], reverse=True):
        if data["missed"] <= 0:
            continue
        top_card = max(data["best_cards"].items(), key=lambda x: x[1]) if data["best_cards"] else None
        if top_card:
            recommendations.append({
                "category": cat,
                "current_earned": round(data["earned"], 2),
                "missed": round(data["missed"], 2),
                "spend": round(data["spend"], 2),
                "count": data["count"],
                "switch_to": top_card[0],
                "extra_value": round(top_card[1], 2),
            })

    return {
        "summary": {
            "total_spend": round(total_spend, 2),
            "total_earned": round(total_earned, 2),
            "total_missed": round(total_missed, 2),
            "total_optimal": round(total_optimal, 2),
            "efficiency_pct": efficiency,
            "transaction_count": len(analyzed),
        },
        "transactions": analyzed,
        "categories": categories,
        "card_comparison": card_comparison,
        "recommendations": recommendations,
    }
