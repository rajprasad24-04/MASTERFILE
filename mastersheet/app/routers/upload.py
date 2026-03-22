from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.schemas.upload import ImportResultSchema
from app.services.import_service import ImportService

router = APIRouter(prefix="/upload", tags=["upload"])


@router.post("/onboarding", response_model=ImportResultSchema, status_code=status.HTTP_200_OK)
async def upload_onboarding(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db)
) -> ImportResultSchema:
    """Upload onboarding data from Excel file."""

    # Validate file extension
    if not file.filename or not file.filename.lower().endswith('.xlsx'):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File must be an Excel file with .xlsx extension"
        )

    # Read file bytes
    file_bytes = await file.read()

    # Import data
    result = await ImportService.import_onboarding(
        db=db,
        file_bytes=file_bytes,
        uploaded_by=1  # Hardcoded for now, no auth
    )

    return result


@router.post("/client-list", response_model=ImportResultSchema, status_code=status.HTTP_200_OK)
async def upload_client_list(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db)
) -> ImportResultSchema:
    """Upload client list data from Excel file."""

    # Validate file extension
    if not file.filename or not file.filename.lower().endswith('.xlsx'):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File must be an Excel file with .xlsx extension"
        )

    # Read file bytes
    file_bytes = await file.read()

    # Import data
    result = await ImportService.import_client_list(
        db=db,
        file_bytes=file_bytes,
        uploaded_by=1  # Hardcoded for now, no auth
    )

    return result


@router.post("/portfolio", response_model=ImportResultSchema, status_code=status.HTTP_200_OK)
async def upload_portfolio(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db)
) -> ImportResultSchema:
    """Upload portfolio data from Excel file."""

    # Validate file extension
    if not file.filename or not file.filename.lower().endswith('.xlsx'):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File must be an Excel file with .xlsx extension"
        )

    # Read file bytes
    file_bytes = await file.read()

    # Import data
    result = await ImportService.import_portfolio(
        db=db,
        file_bytes=file_bytes,
        uploaded_by=1  # Hardcoded for now, no auth
    )

    return result