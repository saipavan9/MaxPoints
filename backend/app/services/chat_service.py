"""Chat service using Claude API for credit card advisory."""
from sqlalchemy.orm import Session
from app.models.models import Card, RewardRule, ChatMessage, Transaction, Deal
from app.core.config import get_settings

settings = get_settings()

SYSTEM_PROMPT = """You are MaxPoints, a credit card rewards advisor for Indian credit card users.

You have deep knowledge of Indian credit card reward structures (HDFC, Amex, Axis, SBI, ICICI, etc.) and help users:
1. Choose the best card for specific spend categories
2. Maximize reward points across their card portfolio
3. Understand ongoing deals and offers
4. Calculate point valuations and redemption options
5. Plan spending to hit milestone rewards

Be concise, practical, and specific. Use ₹ for amounts. When recommending cards, explain WHY — what multiplier, what reward rate, what the actual ₹ value difference is.

If you don't know a specific card's latest reward structure, say so rather than guessing.

USER'S CARD PORTFOLIO:
{portfolio_context}

USER'S SPEND PATTERNS:
{spend_context}

ACTIVE DEALS:
{deals_context}
"""


async def get_chat_response(db: Session, user_message: str) -> str:
    """Get a response from Claude for the card advisor chatbot."""
    try:
        import anthropic
    except ImportError:
        return _fallback_response(db, user_message)

    if not settings.anthropic_api_key:
        return _fallback_response(db, user_message)

    # Build context
    portfolio_context = _build_portfolio_context(db)
    spend_context = _build_spend_context(db)
    deals_context = _build_deals_context(db)

    system = SYSTEM_PROMPT.format(
        portfolio_context=portfolio_context,
        spend_context=spend_context,
        deals_context=deals_context,
    )

    # Get recent chat history
    recent_messages = (
        db.query(ChatMessage)
        .order_by(ChatMessage.created_at.desc())
        .limit(20)
        .all()
    )
    recent_messages.reverse()

    messages = [{"role": m.role, "content": m.content} for m in recent_messages]
    messages.append({"role": "user", "content": user_message})

    # Save user message
    db.add(ChatMessage(role="user", content=user_message))
    db.commit()

    try:
        client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1024,
            system=system,
            messages=messages,
        )
        reply = response.content[0].text

        # Save assistant response
        db.add(ChatMessage(role="assistant", content=reply))
        db.commit()

        return reply
    except Exception as e:
        return _fallback_response(db, user_message)


def _build_portfolio_context(db: Session) -> str:
    """Build context string for user's card portfolio."""
    cards = db.query(Card).filter(Card.is_in_portfolio == True).all()
    if not cards:
        cards = db.query(Card).limit(5).all()
        return "User hasn't selected portfolio cards yet. Available cards:\n" + "\n".join(
            f"- {c.name} ({c.issuer}): {'Cashback' if c.card_type == 'cashback' else 'Points'} card"
            for c in cards
        )

    lines = []
    for card in cards:
        rules = db.query(RewardRule).filter(RewardRule.card_id == card.id, RewardRule.is_active == True).all()
        rule_str = ", ".join(r.label for r in rules) if rules else "No accelerated categories"
        excluded = ", ".join(card.excluded_categories) if card.excluded_categories else "None"
        lines.append(
            f"- {card.name}: {rule_str}. Excluded: {excluded}. "
            f"{'Base cashback: ' + str(card.base_cashback_rate * 100) + '%' if card.card_type == 'cashback' else f'{card.points_per_unit} pts per ₹{card.base_denominator}, 1 pt = ₹{card.point_value}'}"
        )
    return "\n".join(lines)


def _build_spend_context(db: Session) -> str:
    """Build context from recent transaction patterns."""
    from sqlalchemy import func
    results = (
        db.query(Transaction.category, func.sum(Transaction.amount), func.count(Transaction.id))
        .group_by(Transaction.category)
        .order_by(func.sum(Transaction.amount).desc())
        .limit(10)
        .all()
    )
    if not results:
        return "No spend data available yet. User hasn't uploaded statements."

    lines = [f"- {cat}: ₹{total:,.0f} ({count} transactions)" for cat, total, count in results]
    return "\n".join(lines)


def _build_deals_context(db: Session) -> str:
    """Build context from active deals."""
    deals = db.query(Deal).filter(Deal.is_active == True).limit(10).all()
    if not deals:
        return "No active deals tracked yet."

    lines = [f"- {d.title} ({d.merchant}): {d.description}" for d in deals]
    return "\n".join(lines)


def _fallback_response(db: Session, message: str) -> str:
    """Rule-based fallback when Claude API is not available."""
    msg_lower = message.lower()

    # Card recommendation queries
    if any(kw in msg_lower for kw in ["best card", "which card", "recommend", "should i use"]):
        cards = db.query(Card).filter(Card.is_in_portfolio == True).all()
        if not cards:
            cards = db.query(Card).limit(5).all()

        for cat_keyword, category in [
            ("dining", "Dining"), ("food", "Dining"), ("restaurant", "Dining"),
            ("grocery", "Grocery"), ("supermarket", "Grocery"),
            ("travel", "Travel"), ("flight", "Travel"), ("hotel", "Travel"),
            ("shopping", "Shopping"), ("amazon", "Shopping"), ("online", "Shopping"),
            ("fuel", "Fuel"), ("petrol", "Fuel"),
            ("utility", "Utilities"), ("bill", "Utilities"),
        ]:
            if cat_keyword in msg_lower:
                best = _find_best_card_for_category(cards, category)
                if best:
                    return (
                        f"For **{category}** spends, your best card is **{best['card'].name}**.\n\n"
                        f"It gives you {best['reason']}. "
                        f"On a ₹1,000 spend, you'd earn approximately ₹{best['value_per_1000']:.0f} in rewards."
                    )

        return (
            "I can help you find the best card! Tell me the spend category — "
            "for example: dining, grocery, travel, shopping, fuel, or utilities."
        )

    # Points balance / valuation
    if any(kw in msg_lower for kw in ["points", "balance", "value", "worth"]):
        return (
            "To check point valuations:\n\n"
            "• **HDFC Infinia**: 1 RP = ₹1.00 (via SmartBuy)\n"
            "• **HDFC Regalia**: 1 RP ≈ ₹0.50\n"
            "• **Amex MR**: 1 MR ≈ ₹0.30-0.50 (depends on redemption)\n"
            "• **Axis Edge**: 1 pt ≈ ₹0.50\n\n"
            "Upload your statement to see exactly how many points you've earned!"
        )

    # Default
    db.add(ChatMessage(role="user", content=message))
    reply = (
        "I'm your credit card rewards advisor! I can help with:\n\n"
        "• **Best card** for a specific spend category\n"
        "• **Points valuation** for your cards\n"
        "• **Deal tracking** and alerts\n"
        "• **Spend optimization** suggestions\n\n"
        "Try asking: \"What's the best card for dining?\" or \"How much are my HDFC points worth?\""
    )
    db.add(ChatMessage(role="assistant", content=reply))
    db.commit()
    return reply


def _find_best_card_for_category(cards: list[Card], category: str) -> dict | None:
    """Find the best card for a given category from a list."""
    from app.services.points_calculator import calculate_points

    best = None
    best_value = 0

    for card in cards:
        result = calculate_points(card, 1000, category)
        if result["value"] > best_value:
            best_value = result["value"]
            reason = (
                f"{result['rate'] * 100:.1f}% cashback" if result.get("is_cashback")
                else f"{result.get('multiplier', 1)}x points ({result['points']} pts = ₹{result['value']})"
            )
            best = {"card": card, "value_per_1000": result["value"], "reason": reason}

    return best
