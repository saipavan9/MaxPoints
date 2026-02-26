"""API routes for MaxPoints."""
from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.core.database import get_db
from app.models.models import Card, Transaction, Statement, Deal, ChatMessage
from app.parsers.statement_parser import parse_csv_statement, parse_pdf_statement
from app.services.points_calculator import analyze_transactions
from app.services.chat_service import get_chat_response

router = APIRouter()


# ─── Pydantic Schemas ────────────────────────────────────────

class CardOut(BaseModel):
    id: str
    name: str
    issuer: str
    card_type: str
    color: str
    annual_fee: float
    is_in_portfolio: bool
    points_per_unit: int | None = None
    base_denominator: float | None = None
    point_value: float | None = None
    base_cashback_rate: float | None = None
    excluded_categories: list[str] = []
    reward_rules: list[dict] = []

    class Config:
        from_attributes = True


class PortfolioUpdate(BaseModel):
    card_ids: list[str]


class ChatRequest(BaseModel):
    message: str


class DealCreate(BaseModel):
    card_id: str | None = None
    title: str
    description: str = ""
    merchant: str = ""
    category: str = ""
    discount_type: str = ""
    discount_value: float = 0
    min_spend: float = 0
    max_discount: float = 0


class TransactionUpdate(BaseModel):
    category: str


# ─── Cards ────────────────────────────────────────────────────

@router.get("/cards", response_model=list[CardOut])
def list_cards(db: Session = Depends(get_db)):
    """List all available credit cards with reward rules."""
    cards = db.query(Card).all()
    result = []
    for card in cards:
        rules = [
            {
                "category": r.category,
                "multiplier": r.multiplier,
                "cashback_rate": r.cashback_rate,
                "label": r.label,
            }
            for r in card.reward_rules if r.is_active
        ]
        card_dict = {
            "id": card.id,
            "name": card.name,
            "issuer": card.issuer,
            "card_type": card.card_type,
            "color": card.color,
            "annual_fee": card.annual_fee,
            "is_in_portfolio": card.is_in_portfolio,
            "points_per_unit": card.points_per_unit,
            "base_denominator": card.base_denominator,
            "point_value": card.point_value,
            "base_cashback_rate": card.base_cashback_rate,
            "excluded_categories": card.excluded_categories or [],
            "reward_rules": rules,
        }
        result.append(CardOut(**card_dict))
    return result


@router.put("/cards/portfolio")
def update_portfolio(payload: PortfolioUpdate, db: Session = Depends(get_db)):
    """Update which cards are in the user's portfolio."""
    # Reset all
    db.query(Card).update({Card.is_in_portfolio: False})
    # Set selected
    db.query(Card).filter(Card.id.in_(payload.card_ids)).update(
        {Card.is_in_portfolio: True}, synchronize_session="fetch"
    )
    db.commit()
    return {"status": "ok", "portfolio": payload.card_ids}


# ─── Statement Upload & Analysis ─────────────────────────────

@router.post("/statements/upload")
async def upload_statement(
    file: UploadFile = File(...),
    card_id: str = Form(...),
    portfolio_card_ids: str = Form(""),
    db: Session = Depends(get_db),
):
    """Upload and analyze a credit card statement."""
    content = await file.read()
    filename = file.filename or "statement"

    # Parse based on file type
    if filename.lower().endswith(".pdf"):
        transactions = parse_pdf_statement(content)
    else:
        text = content.decode("utf-8", errors="ignore")
        transactions = parse_csv_statement(text)

    if not transactions:
        raise HTTPException(status_code=400, detail="Could not parse any transactions from the file.")

    # Parse portfolio
    portfolio = [cid.strip() for cid in portfolio_card_ids.split(",") if cid.strip()]
    if card_id not in portfolio:
        portfolio.append(card_id)

    # Analyze
    analysis = analyze_transactions(db, transactions, card_id, portfolio)

    # Save statement and transactions
    stmt = Statement(
        filename=filename,
        card_id=card_id,
        transaction_count=len(transactions),
        total_spend=analysis["summary"]["total_spend"],
        total_points_earned=analysis["summary"]["total_earned"],
        total_missed=analysis["summary"]["total_missed"],
    )
    db.add(stmt)
    db.flush()

    for txn_data in analysis["transactions"]:
        txn = Transaction(
            card_id=card_id,
            statement_id=stmt.id,
            date=txn_data["date"],
            description=txn_data["description"],
            amount=txn_data["amount"],
            category=txn_data["category"],
            points_earned=txn_data["earned"]["points"],
            points_value=txn_data["earned"]["value"],
            best_card_id=txn_data["best_card_id"],
            best_card_value=txn_data["best_card_value"],
            missed_value=txn_data["missed_value"],
        )
        db.add(txn)

    db.commit()

    return {
        "statement_id": stmt.id,
        "filename": filename,
        "analysis": analysis,
    }


@router.get("/statements")
def list_statements(db: Session = Depends(get_db)):
    """List all uploaded statements."""
    stmts = db.query(Statement).order_by(Statement.upload_date.desc()).all()
    return [
        {
            "id": s.id,
            "filename": s.filename,
            "card_id": s.card_id,
            "upload_date": s.upload_date.isoformat(),
            "transaction_count": s.transaction_count,
            "total_spend": s.total_spend,
            "total_points_earned": s.total_points_earned,
            "total_missed": s.total_missed,
        }
        for s in stmts
    ]


@router.get("/statements/{statement_id}")
def get_statement_analysis(statement_id: int, db: Session = Depends(get_db)):
    """Get full analysis for a previously uploaded statement."""
    stmt = db.query(Statement).filter(Statement.id == statement_id).first()
    if not stmt:
        raise HTTPException(status_code=404, detail="Statement not found")

    txns = db.query(Transaction).filter(Transaction.statement_id == statement_id).all()

    portfolio_ids = list(set(
        [stmt.card_id] + [t.best_card_id for t in txns if t.best_card_id]
    ))
    txn_dicts = [
        {
            "date": t.date,
            "description": t.description,
            "amount": t.amount,
            "category": t.category,
        }
        for t in txns
    ]

    analysis = analyze_transactions(db, txn_dicts, stmt.card_id, portfolio_ids)
    return {"statement_id": stmt.id, "filename": stmt.filename, "analysis": analysis}


@router.patch("/transactions/{txn_id}/category")
def update_transaction_category(txn_id: int, payload: TransactionUpdate, db: Session = Depends(get_db)):
    """Update a transaction's category."""
    txn = db.query(Transaction).filter(Transaction.id == txn_id).first()
    if not txn:
        raise HTTPException(status_code=404, detail="Transaction not found")
    txn.category = payload.category
    db.commit()
    return {"status": "ok", "id": txn_id, "category": payload.category}


# ─── Chat ─────────────────────────────────────────────────────

@router.post("/chat")
async def chat(payload: ChatRequest, db: Session = Depends(get_db)):
    """Send a message to the card advisor chatbot."""
    reply = await get_chat_response(db, payload.message)
    return {"reply": reply}


@router.get("/chat/history")
def chat_history(limit: int = 50, db: Session = Depends(get_db)):
    """Get recent chat history."""
    messages = (
        db.query(ChatMessage)
        .order_by(ChatMessage.created_at.desc())
        .limit(limit)
        .all()
    )
    messages.reverse()
    return [
        {"id": m.id, "role": m.role, "content": m.content, "created_at": m.created_at.isoformat()}
        for m in messages
    ]


@router.delete("/chat/history")
def clear_chat_history(db: Session = Depends(get_db)):
    """Clear chat history."""
    db.query(ChatMessage).delete()
    db.commit()
    return {"status": "ok"}


# ─── Deals ────────────────────────────────────────────────────

@router.get("/deals")
def list_deals(db: Session = Depends(get_db)):
    """List active deals."""
    deals = db.query(Deal).filter(Deal.is_active == True).order_by(Deal.created_at.desc()).all()
    return [
        {
            "id": d.id,
            "card_id": d.card_id,
            "title": d.title,
            "description": d.description,
            "merchant": d.merchant,
            "category": d.category,
            "discount_type": d.discount_type,
            "discount_value": d.discount_value,
            "min_spend": d.min_spend,
            "max_discount": d.max_discount,
            "is_active": d.is_active,
        }
        for d in deals
    ]


@router.post("/deals")
def create_deal(payload: DealCreate, db: Session = Depends(get_db)):
    """Add a new deal."""
    deal = Deal(**payload.model_dump())
    db.add(deal)
    db.commit()
    return {"status": "ok", "id": deal.id}


@router.delete("/deals/{deal_id}")
def delete_deal(deal_id: int, db: Session = Depends(get_db)):
    """Deactivate a deal."""
    deal = db.query(Deal).filter(Deal.id == deal_id).first()
    if not deal:
        raise HTTPException(status_code=404, detail="Deal not found")
    deal.is_active = False
    db.commit()
    return {"status": "ok"}
