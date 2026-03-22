import math
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy import func, select, or_, and_, literal, union_all
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.models.client_list import ClientList
from app.models.onboarding import OnboardingData
from app.models.portfolio import PortfolioData
from app.schemas.mastersheet import PaginatedMasterSheet, MasterSheetRow

router = APIRouter(prefix="/mastersheet", tags=["mastersheet"])


@router.get("", response_model=PaginatedMasterSheet, status_code=status.HTTP_200_OK)
async def get_mastersheet(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(50, ge=1, le=100, description="Items per page"),
    search: str | None = Query(None, description="Filter by PAN or name"),
    status: str | None = Query(None, description="Filter: active|pending|None (all)"),
    db: AsyncSession = Depends(get_db),
) -> PaginatedMasterSheet:
    """Get master sheet data with pagination and filtering."""

    offset = (page - 1) * page_size

    # Part 1: Active clients from client_list LEFT JOIN portfolio
    active_q = (
        select(
            ClientList.pan,
            ClientList.name,
            ClientList.app_code,
            ClientList.email,
            ClientList.mobile,
            ClientList.relationship_manager,
            ClientList.aum,
            ClientList.city,
            ClientList.profession,
            ClientList.kyc_check,
            ClientList.client_rating,
            ClientList.first_investment_date,
            PortfolioData.debt,
            PortfolioData.equity,
            PortfolioData.hybrid,
            PortfolioData.liquid_and_ultra_short,
            PortfolioData.other,
            PortfolioData.arbitrage,
            PortfolioData.total,
            PortfolioData.allocation,
            literal("active").label("client_status"),
        )
        .select_from(ClientList)
        .outerjoin(PortfolioData, func.upper(func.trim(ClientList.pan)) == func.upper(func.trim(PortfolioData.client_pan)))
    )

    # Part 2: Pending clients from onboarding (not yet in client_list)
    pending_q = (
        select(
            OnboardingData.pan,
            (func.concat(OnboardingData.first_name, " ", OnboardingData.last_name)).label("name"),
            literal(None).label("app_code"),
            OnboardingData.email,
            OnboardingData.mobile,
            OnboardingData.rm_name.label("relationship_manager"),
            literal(None).label("aum"),
            literal(None).label("city"),
            literal(None).label("profession"),
            literal(None).label("kyc_check"),
            literal(None).label("client_rating"),
            literal(None).label("first_investment_date"),
            literal(None).label("debt"),
            literal(None).label("equity"),
            literal(None).label("hybrid"),
            literal(None).label("liquid_and_ultra_short"),
            literal(None).label("other"),
            literal(None).label("arbitrage"),
            literal(None).label("total"),
            literal(None).label("allocation"),
            literal("pending").label("client_status"),
        )
        .where(OnboardingData.status == "pending")
    )

    # Build the query based on status filter
    if status == "active":
        base = active_q
    elif status == "pending":
        base = pending_q
    else:
        # UNION ALL both parts
        base = union_all(active_q, pending_q)

    # Wrap in subquery so we can filter/sort/paginate on columns
    sub = base.subquery("master")

    # Apply search filter
    if search:
        query = select(sub).where(
            or_(
                sub.c.pan.ilike(f"%{search}%"),
                sub.c.name.ilike(f"%{search}%"),
            )
        )
    else:
        query = select(sub)

    # Total count (before pagination)
    count_q = select(func.count()).select_from(query.subquery())
    total_count = (await db.execute(count_q)).scalar() or 0

    # Paginated data
    data_q = query.order_by(sub.c.name).offset(offset).limit(page_size)
    records = (await db.execute(data_q)).fetchall()

    # Build response
    items = []
    for r in records:
        # Check if portfolio has been updated (any portfolio field is not None)
        portfolio_updated = any([
            r.debt is not None,
            r.equity is not None,
            r.hybrid is not None,
            r.total is not None
        ])

        items.append(MasterSheetRow(
            pan=r.pan,
            name=r.name,
            app_code=r.app_code,
            email=r.email,
            mobile=r.mobile,
            relationship_manager=r.relationship_manager,
            aum=r.aum,
            city=r.city,
            profession=r.profession,
            kyc_check=r.kyc_check,
            client_rating=r.client_rating,
            first_investment_date=r.first_investment_date,
            debt=r.debt,
            equity=r.equity,
            hybrid=r.hybrid,
            liquid_and_ultra_short=r.liquid_and_ultra_short,
            other=r.other,
            arbitrage=r.arbitrage,
            total=r.total,
            allocation=r.allocation,
            client_status=r.client_status,
            portfolio_updated=portfolio_updated,
        ))

    total_pages = math.ceil(total_count / page_size) if total_count > 0 else 1

    return PaginatedMasterSheet(
        items=items,
        page=page,
        page_size=page_size,
        total_count=total_count,
        total_pages=total_pages,
    )