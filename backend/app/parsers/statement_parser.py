"""Parse credit card statements from CSV and PDF formats."""
import re
import io
import csv
from typing import Optional


# ─── Merchant → Category Mapping ─────────────────────────────
MERCHANT_PATTERNS = [
    # Dining
    (re.compile(r"swiggy|zomato|dominos|mcdonald|starbucks|cafe|restaurant|pizza|burger|kfc|dunkin|subway|uber\s*eat|food\s*panda|biryani|chaayos|barbeque|haldiram|wow\s*momo|faasos|box8|eatclub", re.I), "Dining"),
    # Grocery
    (re.compile(r"bigbasket|grofers|blinkit|zepto|dmart|reliance\s*(fresh|smart|retail)|more\s*supermarket|nature|organic|grocery|supermarket|spar|star\s*bazaar|jiomart|instamart|licious|country\s*delight|milkbasket", re.I), "Grocery"),
    # Fuel
    (re.compile(r"hp\s*petro|bharat\s*petro|indian\s*oil|iocl|bpcl|hpcl|petrol|fuel|shell|reliance\s*petro|nayara", re.I), "Fuel"),
    # Utilities
    (re.compile(r"electricity|water\s*bill|gas\s*bill|airtel|jio|vodafone|vi\s|bsnl|broadband|tata\s*sky|dth|dish\s*tv|bescom|tpddl|msedcl|torrent\s*power|adani\s*gas|mahanagar\s*gas", re.I), "Utilities"),
    # Travel
    (re.compile(r"makemytrip|goibibo|cleartrip|irctc|indigo|spicejet|air\s*india|vistara|ola|uber|rapido|flight|hotel|booking\.com|oyo|airbnb|yatra|ease\s*my\s*trip|akasa|air\s*asia|emirates|etihad|taj\s*hotel", re.I), "Travel"),
    # Shopping
    (re.compile(r"amazon|flipkart|myntra|ajio|nykaa|meesho|croma|reliance\s*digital|tata\s*cliq|snapdeal|shoppers\s*stop|lifestyle|h&m|zara|uniqlo|decathlon|ikea|firstcry|bewakoof|lenskart", re.I), "Shopping"),
    # Entertainment
    (re.compile(r"netflix|hotstar|prime\s*video|spotify|youtube|gaana|apple\s*music|bookmyshow|pvr|inox|sony\s*liv|zee5|disney|jio\s*cinema|audible", re.I), "Entertainment"),
    # Insurance / EMI
    (re.compile(r"lic|insurance|bajaj\s*allianz|hdfc\s*life|icici\s*prudential|star\s*health|max\s*life|tata\s*aia|sbi\s*life|care\s*health", re.I), "Insurance"),
    (re.compile(r"emi|loan|credit|bajaj\s*finserv", re.I), "EMI"),
    # Rent
    (re.compile(r"rent|cred\s*rent|nobroker|magicbricks|housing|flat\s*rent", re.I), "Rent"),
    # Wallet
    (re.compile(r"paytm|phonepe|gpay|google\s*pay|mobikwik|freecharge|amazon\s*pay", re.I), "Wallet Load"),
    # Health
    (re.compile(r"apollo|pharmeasy|netmeds|1mg|medplus|hospital|clinic|diagnostic|pathology|practo|cult\.fit|healthify", re.I), "Health"),
    # Education
    (re.compile(r"udemy|coursera|unacademy|byjus|upgrad|simplilearn|edx|skillshare|linkedin\s*learn|plural\s*sight", re.I), "Education"),
    # International
    (re.compile(r"usd|eur|gbp|jpy|sgd|aed|international|forex|wire\s*transfer", re.I), "International"),
    # Online general
    (re.compile(r"\.com|\.in|\.io|online|digital|app|subscription", re.I), "Online"),
]


def categorize_merchant(description: str) -> str:
    """Categorize a transaction based on merchant description."""
    for pattern, category in MERCHANT_PATTERNS:
        if pattern.search(description):
            return category
    return "Other"


def parse_csv_statement(content: str) -> list[dict]:
    """
    Parse CSV credit card statement.
    Auto-detects column layout for major Indian banks:
    HDFC, ICICI, Axis, SBI, Amex, Kotak, etc.
    """
    lines = content.strip().split("\n")
    if len(lines) < 2:
        return []

    # Try to detect header row (might not be first line for some banks)
    header_idx = 0
    for i, line in enumerate(lines[:5]):
        lower = line.lower()
        if any(kw in lower for kw in ["date", "description", "amount", "narration", "particulars", "transaction"]):
            header_idx = i
            break

    # Parse header
    reader = csv.reader(io.StringIO(lines[header_idx]))
    headers = [h.strip().strip('"').lower() for h in next(reader)]

    # Find columns
    date_idx = _find_column(headers, ["date", "txn date", "transaction date", "posting date", "txn_date"])
    desc_idx = _find_column(headers, ["description", "narration", "details", "particulars", "merchant", "transaction description"])
    amount_idx = _find_column(headers, ["amount", "debit", "spend", "transaction amount", "debit amount", "dr amount"])
    credit_idx = _find_column(headers, ["credit", "cr", "credit amount", "cr amount"])

    if desc_idx is None:
        # Fallback: assume columns are date, description, amount
        date_idx, desc_idx, amount_idx = 0, 1, 2

    transactions = []
    reader = csv.reader(io.StringIO("\n".join(lines[header_idx + 1:])))

    for row_num, cols in enumerate(reader):
        if not cols or all(not c.strip() for c in cols):
            continue

        try:
            desc = cols[desc_idx].strip().strip('"') if desc_idx is not None and desc_idx < len(cols) else ""
            if not desc:
                continue

            amount = _parse_amount(cols[amount_idx]) if amount_idx is not None and amount_idx < len(cols) else 0
            credit = _parse_amount(cols[credit_idx]) if credit_idx is not None and credit_idx < len(cols) else 0
            date = cols[date_idx].strip().strip('"') if date_idx is not None and date_idx < len(cols) else ""

            # Skip credits/payments
            if amount <= 0 and credit > 0:
                continue
            if amount < 0:
                amount = abs(amount)
            if amount == 0:
                continue

            category = categorize_merchant(desc)
            transactions.append({
                "date": date,
                "description": desc,
                "amount": round(amount, 2),
                "category": category,
                "is_debit": True,
            })
        except (IndexError, ValueError):
            continue

    return transactions


def parse_pdf_statement(file_bytes: bytes) -> list[dict]:
    """Parse PDF credit card statement using pdfplumber."""
    try:
        import pdfplumber
    except ImportError:
        raise ImportError("pdfplumber is required for PDF parsing. Install with: pip install pdfplumber")

    transactions = []
    with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
        for page in pdf.pages:
            tables = page.extract_tables()
            for table in tables:
                for row in table:
                    if not row or len(row) < 3:
                        continue
                    # Try to identify transaction rows
                    # Look for rows with a date-like first column and a numeric amount
                    cleaned = [str(cell).strip() if cell else "" for cell in row]
                    date_cell = cleaned[0]
                    if not re.match(r"\d{1,2}[/\-]\d{1,2}[/\-]\d{2,4}", date_cell):
                        continue

                    # Find description and amount
                    desc = ""
                    amount = 0
                    for cell in cleaned[1:]:
                        parsed = _parse_amount(cell)
                        if parsed > 0 and not desc:
                            continue
                        if parsed > 0:
                            amount = parsed
                        elif cell and not desc:
                            desc = cell

                    if desc and amount > 0:
                        transactions.append({
                            "date": date_cell,
                            "description": desc,
                            "amount": round(amount, 2),
                            "category": categorize_merchant(desc),
                            "is_debit": True,
                        })

    return transactions


def _find_column(headers: list[str], candidates: list[str]) -> Optional[int]:
    """Find column index matching any candidate name."""
    for i, header in enumerate(headers):
        for candidate in candidates:
            if candidate in header:
                return i
    return None


def _parse_amount(value: str) -> float:
    """Parse amount string, handling Indian number formats."""
    if not value:
        return 0
    cleaned = re.sub(r"[^\d.\-]", "", str(value).replace(",", ""))
    try:
        return float(cleaned)
    except ValueError:
        return 0
