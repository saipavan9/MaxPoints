# MaxPoints — Credit Card Rewards Optimizer

A full-stack application that helps you maximize credit card reward points through statement analysis, intelligent card recommendations, and a conversational chatbot.

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        FRONTEND                              │
│                   React + Vite + Tailwind                    │
│                                                              │
│  ┌──────────┐  ┌──────────────┐  ┌────────────────────────┐ │
│  │ Dashboard │  │  Statement   │  │      Chatbot           │ │
│  │  & KPIs   │  │   Upload &   │  │  "Best card for       │ │
│  │           │  │   Analysis   │  │   dining tonight?"     │ │
│  └──────────┘  └──────────────┘  └────────────────────────┘ │
└─────────────────────────┬───────────────────────────────────┘
                          │ REST API
┌─────────────────────────┴───────────────────────────────────┐
│                        BACKEND                               │
│                   FastAPI (Python 3.12)                       │
│                                                              │
│  ┌──────────────┐  ┌──────────────┐  ┌────────────────────┐ │
│  │  Statement    │  │   Points     │  │    Chat Service    │ │
│  │  Parser       │  │   Calculator │  │    (Claude API)    │ │
│  │  CSV/PDF      │  │   & Optimizer│  │                    │ │
│  └──────────────┘  └──────────────┘  └────────────────────┘ │
│                                                              │
│  ┌──────────────┐  ┌──────────────┐  ┌────────────────────┐ │
│  │  Card Reward  │  │   Deal       │  │    Category        │ │
│  │  Rules DB     │  │   Tracker    │  │    Classifier      │ │
│  └──────────────┘  └──────────────┘  └────────────────────┘ │
└─────────────────────────┬───────────────────────────────────┘
                          │
┌─────────────────────────┴───────────────────────────────────┐
│                      DATA LAYER                              │
│              SQLite (local) → PostgreSQL (AWS)               │
│                                                              │
│  Tables: cards, reward_rules, transactions, deals,           │
│          chat_history, user_preferences                      │
└─────────────────────────────────────────────────────────────┘
```

## Features

### 1. Statement Analyzer
- Upload CSV/PDF credit card statements
- Auto-categorize transactions (50+ merchant patterns)
- Calculate points earned per transaction
- Compare against your card portfolio
- Show missed rewards & optimal card per category

### 2. Chatbot (Card Advisor)
- Natural language queries: "What card should I use at restaurants?"
- Context-aware: knows your card portfolio & spend patterns
- Deal alerts: "HDFC has 10x on Amazon this week"
- Points valuation: "How much are my 50,000 Infinia points worth?"

### 3. Deal Tracker
- Track ongoing card offers & promotions
- Alert when deals match your spend categories
- Compare deal value across cards

## Quick Start

```bash
# Backend
cd backend
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
cp .env.example .env      # Add your Claude API key
uvicorn app.main:app --reload --port 8000

# Frontend (separate terminal)
cd frontend
npm install
npm run dev               # http://localhost:5173
```

## Tech Stack

| Layer      | Technology          | Why                                    |
|------------|--------------------|-----------------------------------------|
| Frontend   | React + Vite       | Fast dev, familiar ecosystem            |
| Styling    | Tailwind CSS       | Utility-first, rapid UI                 |
| Backend    | FastAPI            | Async, auto-docs, Python ML ecosystem   |
| Database   | SQLite → PostgreSQL| Zero-config local, production-ready swap|
| AI         | Claude API         | Chatbot, category classification        |
| PDF Parse  | pdfplumber         | Reliable table extraction from PDFs     |
| Deployment | Docker → ECS       | Local containers, AWS later             |

## Environment Variables

```
ANTHROPIC_API_KEY=sk-ant-...
DATABASE_URL=sqlite:///./maxpoints.db
ENVIRONMENT=development
```
