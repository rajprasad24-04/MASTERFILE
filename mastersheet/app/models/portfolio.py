from decimal import Decimal
from typing import Optional
from sqlalchemy import BigInteger, Index, Integer, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base, TimestampMixin


class PortfolioData(Base, TimestampMixin):
    __tablename__ = "portfolio_data"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    client_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    client_pan: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)

    # Portfolio amounts
    debt: Mapped[Optional[Decimal]] = mapped_column(Numeric(15, 2), nullable=True)
    equity: Mapped[Optional[Decimal]] = mapped_column(Numeric(15, 2), nullable=True)
    hybrid: Mapped[Optional[Decimal]] = mapped_column(Numeric(15, 2), nullable=True)
    liquid_and_ultra_short: Mapped[Optional[Decimal]] = mapped_column(Numeric(15, 2), nullable=True)
    other: Mapped[Optional[Decimal]] = mapped_column(Numeric(15, 2), nullable=True)
    arbitrage: Mapped[Optional[Decimal]] = mapped_column(Numeric(15, 2), nullable=True)
    total: Mapped[Optional[Decimal]] = mapped_column(Numeric(15, 2), nullable=True)
    allocation: Mapped[Optional[Decimal]] = mapped_column(Numeric(5, 2), nullable=True)
    units: Mapped[Optional[Decimal]] = mapped_column(Numeric(15, 4), nullable=True)

    # Client and family details
    family_head: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    app_code: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    equity_code: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    # Team assignments
    operations: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    operations_code: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    relationship_manager: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    relationship_manager_code: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    sub_broker: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    sub_broker_code: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    # iWell codes
    client_iwell_code: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    family_head_iwell_code: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    client_iwell_code_2: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    family_head_iwell_code_2: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    uploaded_by: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    __table_args__ = (
        Index("idx_portfolio_client_pan", "client_pan"),
    )