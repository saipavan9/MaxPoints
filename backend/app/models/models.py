from sqlalchemy import (
    Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text, JSON
)
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from app.core.database import Base


class Card(Base):
    """Credit card in user's portfolio."""
    __tablename__ = "cards"

    id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    issuer = Column(String, nullable=False)  # HDFC, Amex, Axis, SBI, ICICI
    card_type = Column(String, default="points")  # points | cashback
    color = Column(String, default="#1a1a2e")
    annual_fee = Column(Float, default=0)
    is_active = Column(Boolean, default=True)
    is_in_portfolio = Column(Boolean, default=False)  # user owns this card

    # Points system
    points_per_unit = Column(Integer, default=1)  # e.g., 4 RP per base_denominator
    base_denominator = Column(Float, default=100)  # e.g., per ₹150
    point_value = Column(Float, default=0.25)  # ₹ value of 1 point

    # Cashback system (if card_type == cashback)
    base_cashback_rate = Column(Float, default=0)  # e.g., 0.02 for 2%

    # Excluded categories (JSON list)
    excluded_categories = Column(JSON, default=list)

    # Relationships
    reward_rules = relationship("RewardRule", back_populates="card", cascade="all, delete-orphan")
    transactions = relationship("Transaction", back_populates="card")

    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


class RewardRule(Base):
    """Accelerated reward rules per category per card."""
    __tablename__ = "reward_rules"

    id = Column(Integer, primary_key=True, autoincrement=True)
    card_id = Column(String, ForeignKey("cards.id"), nullable=False)
    category = Column(String, nullable=False)
    multiplier = Column(Float, default=1.0)  # for points cards
    cashback_rate = Column(Float, default=0)  # for cashback cards
    label = Column(String, default="")  # e.g., "5x on Dining"
    is_active = Column(Boolean, default=True)

    card = relationship("Card", back_populates="reward_rules")


class Transaction(Base):
    """Parsed transaction from a statement."""
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    card_id = Column(String, ForeignKey("cards.id"), nullable=True)
    date = Column(String, nullable=False)
    description = Column(String, nullable=False)
    amount = Column(Float, nullable=False)
    category = Column(String, default="Other")
    is_debit = Column(Boolean, default=True)

    # Computed fields
    points_earned = Column(Float, default=0)
    points_value = Column(Float, default=0)
    best_card_id = Column(String, nullable=True)
    best_card_value = Column(Float, default=0)
    missed_value = Column(Float, default=0)

    # Metadata
    statement_id = Column(Integer, ForeignKey("statements.id"), nullable=True)
    card = relationship("Card", back_populates="transactions")
    statement = relationship("Statement", back_populates="transactions")

    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


class Statement(Base):
    """Uploaded statement file metadata."""
    __tablename__ = "statements"

    id = Column(Integer, primary_key=True, autoincrement=True)
    filename = Column(String, nullable=False)
    card_id = Column(String, ForeignKey("cards.id"), nullable=True)
    upload_date = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    transaction_count = Column(Integer, default=0)
    total_spend = Column(Float, default=0)
    total_points_earned = Column(Float, default=0)
    total_missed = Column(Float, default=0)

    transactions = relationship("Transaction", back_populates="statement", cascade="all, delete-orphan")


class Deal(Base):
    """Active credit card deals and offers."""
    __tablename__ = "deals"

    id = Column(Integer, primary_key=True, autoincrement=True)
    card_id = Column(String, ForeignKey("cards.id"), nullable=True)
    title = Column(String, nullable=False)
    description = Column(Text, default="")
    merchant = Column(String, default="")
    category = Column(String, default="")
    discount_type = Column(String, default="")  # cashback | discount | points_multiplier
    discount_value = Column(Float, default=0)
    min_spend = Column(Float, default=0)
    max_discount = Column(Float, default=0)
    valid_from = Column(DateTime, nullable=True)
    valid_until = Column(DateTime, nullable=True)
    is_active = Column(Boolean, default=True)
    source_url = Column(String, default="")

    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


class ChatMessage(Base):
    """Chat history for the advisor chatbot."""
    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True, autoincrement=True)
    role = Column(String, nullable=False)  # user | assistant
    content = Column(Text, nullable=False)
    metadata = Column(JSON, default=dict)  # extra context like cards mentioned, actions taken
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
