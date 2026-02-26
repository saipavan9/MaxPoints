"""Seed credit card data with reward structures for Indian cards."""
from sqlalchemy.orm import Session
from app.models.models import Card, RewardRule


CARDS_DATA = [
    {
        "id": "hdfc_regalia",
        "name": "HDFC Regalia",
        "issuer": "HDFC",
        "card_type": "points",
        "color": "#1a3a5c",
        "annual_fee": 2500,
        "points_per_unit": 4,
        "base_denominator": 150,
        "point_value": 0.50,
        "excluded_categories": ["Fuel", "Rent", "Utilities", "Wallet Load", "Insurance", "EMI"],
        "rules": [
            {"category": "Dining", "multiplier": 2.0, "label": "2x on Dining"},
            {"category": "Travel", "multiplier": 2.0, "label": "2x on Travel"},
        ],
    },
    {
        "id": "hdfc_infinia",
        "name": "HDFC Infinia",
        "issuer": "HDFC",
        "card_type": "points",
        "color": "#0d0d0d",
        "annual_fee": 12500,
        "points_per_unit": 5,
        "base_denominator": 150,
        "point_value": 1.00,
        "excluded_categories": ["Fuel", "Rent", "Utilities", "Wallet Load", "Insurance"],
        "rules": [
            {"category": "Dining", "multiplier": 2.0, "label": "2x on Dining"},
            {"category": "Travel", "multiplier": 2.0, "label": "2x on Travel"},
            {"category": "Shopping", "multiplier": 1.5, "label": "1.5x on Shopping"},
        ],
    },
    {
        "id": "hdfc_millennia",
        "name": "HDFC Millennia",
        "issuer": "HDFC",
        "card_type": "cashback",
        "color": "#2d5f8a",
        "annual_fee": 1000,
        "base_cashback_rate": 0.01,
        "excluded_categories": ["Rent", "Wallet Load", "EMI"],
        "rules": [
            {"category": "Shopping", "cashback_rate": 0.025, "label": "2.5% on Amazon/Flipkart/Myntra"},
            {"category": "Dining", "cashback_rate": 0.025, "label": "2.5% on Swiggy/Zomato"},
            {"category": "Travel", "cashback_rate": 0.025, "label": "2.5% on SmartBuy"},
        ],
    },
    {
        "id": "amex_mrcc",
        "name": "Amex MRCC",
        "issuer": "Amex",
        "card_type": "points",
        "color": "#006fcf",
        "annual_fee": 3500,
        "points_per_unit": 1,
        "base_denominator": 50,
        "point_value": 0.50,
        "excluded_categories": ["Fuel", "Rent", "Utilities", "Wallet Load", "Insurance", "EMI"],
        "rules": [
            {"category": "Dining", "multiplier": 5.0, "label": "5x on Dining"},
            {"category": "Grocery", "multiplier": 5.0, "label": "5x on Grocery"},
            {"category": "International", "multiplier": 3.0, "label": "3x on International"},
        ],
    },
    {
        "id": "amex_plat_travel",
        "name": "Amex Platinum Travel",
        "issuer": "Amex",
        "card_type": "points",
        "color": "#8b7355",
        "annual_fee": 5000,
        "points_per_unit": 1,
        "base_denominator": 50,
        "point_value": 0.50,
        "excluded_categories": ["Fuel", "Rent", "Utilities", "Wallet Load", "Insurance", "EMI"],
        "rules": [
            {"category": "Travel", "multiplier": 5.0, "label": "5x on Travel"},
            {"category": "International", "multiplier": 5.0, "label": "5x on International"},
            {"category": "Dining", "multiplier": 2.0, "label": "2x on Dining"},
        ],
    },
    {
        "id": "axis_ace",
        "name": "Axis ACE",
        "issuer": "Axis",
        "card_type": "cashback",
        "color": "#97144d",
        "annual_fee": 499,
        "base_cashback_rate": 0.02,
        "excluded_categories": ["Rent", "Wallet Load", "Insurance", "EMI"],
        "rules": [
            {"category": "Utilities", "cashback_rate": 0.05, "label": "5% on Bill Pay via Google Pay"},
            {"category": "Grocery", "cashback_rate": 0.05, "label": "5% on Grocery (via apps)"},
            {"category": "Dining", "cashback_rate": 0.05, "label": "5% via Swiggy/Zomato"},
        ],
    },
    {
        "id": "axis_magnus",
        "name": "Axis Magnus",
        "issuer": "Axis",
        "card_type": "points",
        "color": "#4a1a5e",
        "annual_fee": 12500,
        "points_per_unit": 12,
        "base_denominator": 200,
        "point_value": 0.50,
        "excluded_categories": ["Fuel", "Rent", "Utilities", "Wallet Load", "Insurance", "EMI"],
        "rules": [
            {"category": "Travel", "multiplier": 2.0, "label": "2x on Travel (via Edge)"},
            {"category": "Dining", "multiplier": 1.5, "label": "1.5x on Dining"},
        ],
    },
    {
        "id": "sbi_simply_click",
        "name": "SBI SimplyCLICK",
        "issuer": "SBI",
        "card_type": "points",
        "color": "#1f4e79",
        "annual_fee": 499,
        "points_per_unit": 10,
        "base_denominator": 100,
        "point_value": 0.25,
        "excluded_categories": ["Fuel", "Rent", "Utilities", "Wallet Load"],
        "rules": [
            {"category": "Shopping", "multiplier": 10.0, "label": "10x on Amazon/Cleartrip"},
            {"category": "Online", "multiplier": 5.0, "label": "5x on Online spends"},
        ],
    },
    {
        "id": "icici_amazon_pay",
        "name": "ICICI Amazon Pay",
        "issuer": "ICICI",
        "card_type": "cashback",
        "color": "#ff9900",
        "annual_fee": 0,
        "base_cashback_rate": 0.01,
        "excluded_categories": ["Rent", "Wallet Load", "EMI"],
        "rules": [
            {"category": "Shopping", "cashback_rate": 0.05, "label": "5% on Amazon (Prime)"},
            {"category": "Dining", "cashback_rate": 0.02, "label": "2% on Dining/Travel"},
            {"category": "Travel", "cashback_rate": 0.02, "label": "2% on Dining/Travel"},
        ],
    },
    {
        "id": "au_lit",
        "name": "AU LIT",
        "issuer": "AU",
        "card_type": "cashback",
        "color": "#e63946",
        "annual_fee": 0,
        "base_cashback_rate": 0.015,
        "excluded_categories": ["Rent", "Wallet Load", "EMI", "Insurance"],
        "rules": [
            {"category": "Dining", "cashback_rate": 0.03, "label": "3% on Dining"},
            {"category": "Entertainment", "cashback_rate": 0.03, "label": "3% on Entertainment"},
            {"category": "Grocery", "cashback_rate": 0.03, "label": "3% on Grocery"},
        ],
    },
]


def seed_cards_and_rules(db: Session):
    """Insert card data only if not already present."""
    existing = db.query(Card).count()
    if existing > 0:
        return

    for card_data in CARDS_DATA:
        rules_data = card_data.pop("rules", [])
        card = Card(**card_data)
        db.add(card)
        db.flush()

        for rule in rules_data:
            db.add(RewardRule(card_id=card.id, **rule))

    db.commit()
