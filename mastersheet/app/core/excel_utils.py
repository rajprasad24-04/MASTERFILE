from datetime import date, datetime, timedelta
from decimal import Decimal, InvalidOperation
from typing import Any


def parse_pan(value: Any) -> str | None:
    """Uppercase + strip, return None if empty."""
    if value is None:
        return None
    s = str(value).strip().upper()
    return s if s else None


def parse_email(value: Any) -> str | None:
    """Lowercase + strip, return None if empty."""
    if value is None:
        return None
    s = str(value).strip().lower()
    return s if s else None


def parse_date(value: Any) -> date | None:
    """Handle: openpyxl date objects, Excel serial int/float, string dates (multiple formats).
    Excel serial: from datetime(1899,12,30) + timedelta(days=serial)
    String formats to try: %d/%m/%Y, %Y-%m-%d, %d-%m-%Y, %d-%b-%Y
    Return None on any failure, never raise."""
    if value is None:
        return None
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    if isinstance(value, (int, float)):
        try:
            return (datetime(1899, 12, 30) + timedelta(days=int(value))).date()
        except Exception:
            return None
    s = str(value).strip()
    if not s:
        return None
    for fmt in ("%d/%m/%Y", "%Y-%m-%d", "%d-%m-%Y", "%d-%b-%Y"):
        try:
            return datetime.strptime(s, fmt).date()
        except ValueError:
            continue
    return None


def parse_decimal(value: Any) -> Decimal | None:
    """Strip commas (Indian format: 1,00,000), cast to Decimal.
    Return None if empty or non-numeric."""
    if value is None:
        return None
    if isinstance(value, Decimal):
        return value
    if isinstance(value, (int, float)):
        try:
            return Decimal(str(value))
        except (InvalidOperation, ValueError):
            return None
    s = str(value).strip().replace(",", "")
    if not s:
        return None
    try:
        return Decimal(s)
    except (InvalidOperation, ValueError):
        return None


def parse_bool(value: Any) -> bool:
    """Handle: "yes"/"no", "1"/"0", True/False, 1/0. Default False."""
    if value is None:
        return False
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return value != 0
    s = str(value).strip().lower()
    return s in ("yes", "1", "true")


def is_row_empty(row: dict) -> bool:
    """True if all values are None/empty string."""
    return all(v is None or (isinstance(v, str) and v.strip() == "") for v in row.values())


def normalize_header(header: str) -> str:
    """Lowercase, strip, replace spaces with underscore."""
    if header is None:
        return ""
    return str(header).strip().lower().replace(" ", "_")


def find_header_row(rows: list, expected_columns: set[str]) -> int:
    """Find the index of the header row by looking for rows containing expected column names.
    Returns 0 if no match is found (fallback to first row)."""
    for idx, row in enumerate(rows):
        if row is None:
            continue
        normalized = {normalize_header(str(c)) if c is not None else "" for c in row}
        # Match if at least 2 expected columns are found
        matches = normalized & expected_columns
        if len(matches) >= 2:
            return idx
    return 0