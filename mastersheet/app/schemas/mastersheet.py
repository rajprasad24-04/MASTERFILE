from datetime import date
from decimal import Decimal
from typing import List, Optional
from pydantic import BaseModel


class MasterSheetRow(BaseModel):
    pan: str | None = None
    name: str | None = None
    app_code: str | None = None
    email: str | None = None
    mobile: str | None = None
    relationship_manager: str | None = None
    aum: Decimal | None = None
    city: str | None = None
    profession: str | None = None
    kyc_check: str | None = None
    client_rating: str | None = None
    first_investment_date: date | None = None

    # Portfolio
    debt: Decimal | None = None
    equity: Decimal | None = None
    hybrid: Decimal | None = None
    liquid_and_ultra_short: Decimal | None = None
    other: Decimal | None = None
    arbitrage: Decimal | None = None
    total: Decimal | None = None
    allocation: Decimal | None = None

    # Status
    client_status: str = "active"  # "active" | "pending"
    portfolio_updated: bool = False

    model_config = {"from_attributes": True}


class PaginatedMasterSheet(BaseModel):
    items: List[MasterSheetRow]
    page: int
    page_size: int
    total_count: int
    total_pages: int

    model_config = {"from_attributes": True}