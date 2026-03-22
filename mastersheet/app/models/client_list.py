from datetime import date
from decimal import Decimal
from typing import Optional
from sqlalchemy import BigInteger, Boolean, Date, Index, Integer, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base, TimestampMixin


class ClientList(Base, TimestampMixin):
    __tablename__ = "client_list"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    pan: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    title: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    app_code: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    email: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    disable_emails: Mapped[bool] = mapped_column(Boolean, default=False)
    secondary_email: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    iwell_code: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    username: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    mobile: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    landline: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    date_of_birth: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    birthday_wish: Mapped[bool] = mapped_column(Boolean, default=False)
    anniversary: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    date_of_death: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    family_head: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    family_head_iwell_code: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    referred_by: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    iwell_code_2: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    family_head_iwell_code_2: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    # Address fields
    address1: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    address2: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    address3: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    city: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    state: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    country: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    pin: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    # Client management fields
    client_rating: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    first_investment_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    review_frequency: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    last_review_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    model_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    file_no: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    tags: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    update_lock: Mapped[bool] = mapped_column(Boolean, default=False)

    # Trading and DP fields
    equity_code1: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    equity_code2: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    depository: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    dp_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    dp_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    nps_account_no: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    # Financial fields
    annual_income: Mapped[Optional[Decimal]] = mapped_column(Numeric(15, 2), nullable=True)
    profession: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    bill_state: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    bill_gstin: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    aum: Mapped[Optional[Decimal]] = mapped_column(Numeric(15, 2), nullable=True)
    target_sip_amount: Mapped[Optional[Decimal]] = mapped_column(Numeric(15, 2), nullable=True)
    target_elss_amount: Mapped[Optional[Decimal]] = mapped_column(Numeric(15, 2), nullable=True)
    target_equity_allocation_pct: Mapped[Optional[Decimal]] = mapped_column(Numeric(5, 2), nullable=True)
    target_debt_allocation_pct: Mapped[Optional[Decimal]] = mapped_column(Numeric(5, 2), nullable=True)

    # Billing fields
    preferred_billing_mode: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    equity_mf_billing_pct: Mapped[Optional[Decimal]] = mapped_column(Numeric(5, 2), nullable=True)
    debt_mf_billing_pct: Mapped[Optional[Decimal]] = mapped_column(Numeric(5, 2), nullable=True)
    shares_billing_pct: Mapped[Optional[Decimal]] = mapped_column(Numeric(5, 2), nullable=True)
    bonds_billing_pct: Mapped[Optional[Decimal]] = mapped_column(Numeric(5, 2), nullable=True)
    fd_billing_pct: Mapped[Optional[Decimal]] = mapped_column(Numeric(5, 2), nullable=True)
    other_assets_billing_pct: Mapped[Optional[Decimal]] = mapped_column(Numeric(5, 2), nullable=True)

    # Additional info
    remarks: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    bank_details: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Overseas address
    os_address1: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    os_address2: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    os_address3: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    overseas_city: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    overseas_state: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    overseas_country: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    overseas_pin: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    overseas_phone: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    overseas_mobile: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)

    # Legal and compliance
    tax_status: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    mode_of_holding: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    occupation: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    joint_holder_1: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    joint_holder_2: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    guardian_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    guardian_pan: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    attorney_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    attorney_pan: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    nominee_details: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Income and net worth
    gross_annual_income: Mapped[Optional[Decimal]] = mapped_column(Numeric(15, 2), nullable=True)
    net_worth: Mapped[Optional[Decimal]] = mapped_column(Numeric(15, 2), nullable=True)
    net_worth_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    for_individual: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    for_non_individual: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    # Personal details
    nationality: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    gender: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    place_of_birth: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    country_of_birth: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    father_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    mother_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    spouse: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    # KYC fields
    kyc_check: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    supplementary_kyc: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    kyc_source: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    fatca_cams: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    fatca_karvy: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    ckyc: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    fatca_other_details: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Source and tracking
    source: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    created_at_source: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    invite_sent_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    last_login_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    level_name: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    code_to_be_updated: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    liquiloan_no: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    # Team assignments
    operations: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    operations_code: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    relationship_manager: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    relationship_manager_code: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    sub_broker: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    sub_broker_code: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    family_head_username: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    uploaded_by: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    __table_args__ = (
        Index("idx_client_list_pan", "pan"),
    )