from dataclasses import dataclass, field
from io import BytesIO
from typing import Any, Dict

import openpyxl
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, insert

from app.core.excel_utils import (
    parse_pan, parse_email, parse_date, parse_decimal, parse_bool,
    is_row_empty, normalize_header, find_header_row
)
from app.models.onboarding import OnboardingData
from app.models.client_list import ClientList
from app.models.portfolio import PortfolioData


@dataclass
class ImportResult:
    total_rows: int = 0
    imported: int = 0
    updated: int = 0
    skipped: int = 0
    errors: list[str] = field(default_factory=list)


class ImportService:
    @staticmethod
    async def import_onboarding(
        db: AsyncSession,
        file_bytes: bytes,
        uploaded_by: int
    ) -> ImportResult:
        result = ImportResult()

        try:
            # Parse xlsx
            workbook = openpyxl.load_workbook(BytesIO(file_bytes), read_only=True, data_only=True)
            sheet = workbook.active
            rows = list(sheet.iter_rows(values_only=True))

            if len(rows) < 2:  # Need header + at least one row
                result.errors.append("File must contain a header row and at least one data row")
                return result

            # Find actual header row (handles banner rows in exported reports)
            expected_ob_cols = {"first_name", "last_name", "pan", "email", "mobile", "dob"}
            header_idx = find_header_row(rows, expected_ob_cols)

            # Extract and normalize headers
            headers = [normalize_header(str(h)) if h is not None else "" for h in rows[header_idx]]

            # Process data rows
            for row_idx, row_values in enumerate(rows[header_idx + 1:], start=header_idx + 2):
                try:
                    result.total_rows += 1

                    # Create row dict
                    row_dict = dict(zip(headers, row_values))

                    # Skip empty rows
                    if is_row_empty(row_dict):
                        result.skipped += 1
                        continue

                    # Parse and validate required fields
                    first_name = row_dict.get("first_name")
                    last_name = row_dict.get("last_name")

                    if first_name:
                        first_name = str(first_name).strip()
                    if last_name:
                        last_name = str(last_name).strip()

                    # Skip rows where both first_name and last_name are empty
                    if not first_name and not last_name:
                        result.skipped += 1
                        continue

                    # Parse other fields
                    pan = parse_pan(row_dict.get("pan"))
                    dob = parse_date(row_dict.get("dob"))
                    client_id = row_dict.get("client_id")
                    if client_id:
                        client_id = str(client_id).strip() if client_id else None
                    client_no = row_dict.get("client_no")
                    if client_no:
                        client_no = str(client_no).strip() if client_no else None
                    mobile = row_dict.get("mobile")
                    if mobile:
                        mobile = str(mobile).strip() if mobile else None
                    email = parse_email(row_dict.get("email"))
                    address = row_dict.get("address")
                    if address:
                        address = str(address).strip() if address else None
                    rm_name = row_dict.get("rm_name")
                    if rm_name:
                        rm_name = str(rm_name).strip() if rm_name else None

                    # Check if record exists (upsert on PAN)
                    existing_record = None
                    if pan:
                        stmt = select(OnboardingData).where(OnboardingData.pan == pan)
                        result_row = await db.execute(stmt)
                        existing_record = result_row.scalar_one_or_none()

                    if existing_record:
                        # Update existing record
                        update_stmt = (
                            update(OnboardingData)
                            .where(OnboardingData.pan == pan)
                            .values(
                                first_name=first_name,
                                last_name=last_name,
                                dob=dob,
                                client_id=client_id,
                                client_no=client_no,
                                mobile=mobile,
                                email=email,
                                address=address,
                                rm_name=rm_name,
                                created_by=uploaded_by
                            )
                        )
                        await db.execute(update_stmt)
                        result.updated += 1
                    else:
                        # Insert new record
                        insert_stmt = insert(OnboardingData).values(
                            first_name=first_name,
                            last_name=last_name,
                            dob=dob,
                            pan=pan,
                            client_id=client_id,
                            client_no=client_no,
                            mobile=mobile,
                            email=email,
                            address=address,
                            rm_name=rm_name,
                            created_by=uploaded_by
                        )
                        await db.execute(insert_stmt)
                        result.imported += 1

                    # After upsert: check if this PAN exists in client_list
                    if pan:
                        client_list_stmt = select(ClientList).where(ClientList.pan == pan)
                        client_list_result = await db.execute(client_list_stmt)
                        client_list_record = client_list_result.scalar_one_or_none()

                        if client_list_record:
                            # Update onboarding_data SET status = 'processed' WHERE pan = :pan
                            update_status_stmt = (
                                update(OnboardingData)
                                .where(OnboardingData.pan == pan)
                                .values(status="processed")
                            )
                            await db.execute(update_status_stmt)
                        # If no client_list record exists, status stays 'pending' (default on insert)

                    # Commit in batches
                    if (result.imported + result.updated) % 100 == 0:
                        await db.commit()

                except Exception as e:
                    result.errors.append(f"Row {row_idx}: {str(e)}")
                    continue

            # Final commit
            await db.commit()

        except Exception as e:
            result.errors.append(f"File processing error: {str(e)}")
            await db.rollback()

        return result

    @staticmethod
    async def import_client_list(
        db: AsyncSession,
        file_bytes: bytes,
        uploaded_by: int
    ) -> ImportResult:
        result = ImportResult()

        try:
            # Parse xlsx
            workbook = openpyxl.load_workbook(BytesIO(file_bytes), read_only=True, data_only=True)
            sheet = workbook.active
            rows = list(sheet.iter_rows(values_only=True))

            if len(rows) < 2:
                result.errors.append("File must contain a header row and at least one data row")
                return result

            # Find actual header row (handles banner rows in exported reports)
            expected_ops_cols = {"name", "pan", "email", "mobile", "aum", "city", "appcode", "app_code"}
            header_idx = find_header_row(rows, expected_ops_cols)

            # Extract and normalize headers
            headers = [normalize_header(str(h)) if h is not None else "" for h in rows[header_idx]]

            # Column mapping for client_list
            column_mapping = {
                "appcode": "app_code",
                "nps_ac_no": "nps_account_no",
                "target_sip_amout": "target_sip_amount",  # Handle typo in source
                "target_equity_allocation": "target_equity_allocation_pct",
                "target_debt_allocation": "target_debt_allocation_pct",
                "equity_mf_billing": "equity_mf_billing_pct",
                "debt_mf_billing": "debt_mf_billing_pct",
                "shares_billing": "shares_billing_pct",
                "bonds_billing": "bonds_billing_pct",
                "fd_billing": "fd_billing_pct",
                "other_assets_billing": "other_assets_billing_pct"
            }

            # Process data rows
            for row_idx, row_values in enumerate(rows[header_idx + 1:], start=header_idx + 2):
                try:
                    result.total_rows += 1

                    # Create row dict
                    row_dict = dict(zip(headers, row_values))

                    # Skip empty rows
                    if is_row_empty(row_dict):
                        result.skipped += 1
                        continue

                    # Parse and validate required fields
                    name = row_dict.get("name")
                    if name:
                        name = str(name).strip()
                    pan = parse_pan(row_dict.get("pan"))

                    # Skip rows where both name and pan are empty
                    if not name and not pan:
                        result.skipped += 1
                        continue

                    # Parse all client_list fields
                    data = {}

                    # String fields
                    string_fields = [
                        "title", "name", "email", "secondary_email", "iwell_code",
                        "username", "mobile", "landline", "family_head", "family_head_iwell_code",
                        "referred_by", "iwell_code_2", "family_head_iwell_code_2",
                        "address1", "address2", "address3", "city", "state", "country", "pin",
                        "client_rating", "review_frequency", "model_name", "file_no", "tags",
                        "equity_code1", "equity_code2", "depository", "dp_name", "dp_id",
                        "profession", "bill_state", "bill_gstin", "preferred_billing_mode",
                        "remarks", "bank_details", "os_address1", "os_address2", "os_address3",
                        "overseas_city", "overseas_state", "overseas_country", "overseas_pin",
                        "overseas_phone", "overseas_mobile", "tax_status", "mode_of_holding",
                        "occupation", "joint_holder_1", "joint_holder_2", "guardian_name",
                        "guardian_pan", "attorney_name", "attorney_pan", "nominee_details",
                        "for_individual", "for_non_individual", "nationality", "gender",
                        "place_of_birth", "country_of_birth", "father_name", "mother_name",
                        "spouse", "kyc_check", "supplementary_kyc", "kyc_source", "fatca_cams",
                        "fatca_karvy", "ckyc", "fatca_other_details", "source", "level_name",
                        "code_to_be_updated", "liquiloan_no", "operations", "operations_code",
                        "relationship_manager", "relationship_manager_code", "sub_broker",
                        "sub_broker_code", "family_head_username"
                    ]

                    for field in string_fields:
                        mapped_field = column_mapping.get(field, field)
                        value = row_dict.get(field)
                        if value is not None:
                            data[mapped_field] = str(value).strip() if str(value).strip() else None

                    # Email fields
                    email_fields = ["email", "secondary_email"]
                    for field in email_fields:
                        data[field] = parse_email(row_dict.get(field))

                    # Date fields
                    date_fields = [
                        "date_of_birth", "anniversary", "date_of_death", "first_investment_date",
                        "last_review_date", "net_worth_date", "created_at_source", "invite_sent_date",
                        "last_login_date"
                    ]
                    for field in date_fields:
                        data[field] = parse_date(row_dict.get(field))

                    # Decimal fields
                    decimal_fields = [
                        "annual_income", "aum", "target_sip_amount", "target_elss_amount",
                        "target_equity_allocation_pct", "target_debt_allocation_pct",
                        "equity_mf_billing_pct", "debt_mf_billing_pct", "shares_billing_pct",
                        "bonds_billing_pct", "fd_billing_pct", "other_assets_billing_pct",
                        "gross_annual_income", "net_worth"
                    ]
                    for field in decimal_fields:
                        mapped_field = column_mapping.get(field, field)
                        data[mapped_field] = parse_decimal(row_dict.get(field))

                    # Boolean fields
                    bool_fields = ["disable_emails", "birthday_wish", "update_lock"]
                    for field in bool_fields:
                        data[field] = parse_bool(row_dict.get(field))

                    # Add required fields
                    data["pan"] = pan
                    data["uploaded_by"] = uploaded_by

                    # Handle mapped fields
                    if "nps_ac_no" in row_dict:
                        data["nps_account_no"] = str(row_dict["nps_ac_no"]).strip() if row_dict["nps_ac_no"] else None

                    # Check if record exists (upsert on PAN)
                    existing_record = None
                    if pan:
                        stmt = select(ClientList).where(ClientList.pan == pan)
                        result_row = await db.execute(stmt)
                        existing_record = result_row.scalar_one_or_none()

                    if existing_record:
                        # Update existing record
                        update_stmt = (
                            update(ClientList)
                            .where(ClientList.pan == pan)
                            .values(**data)
                        )
                        await db.execute(update_stmt)
                        result.updated += 1
                    else:
                        # Insert new record
                        insert_stmt = insert(ClientList).values(**data)
                        await db.execute(insert_stmt)
                        result.imported += 1

                    # After each upsert: check if this PAN exists in onboarding_data with status='pending'
                    if pan:
                        onboarding_stmt = select(OnboardingData).where(
                            (OnboardingData.pan == pan) & (OnboardingData.status == "pending")
                        )
                        onboarding_result = await db.execute(onboarding_stmt)
                        onboarding_record = onboarding_result.scalar_one_or_none()

                        if onboarding_record:
                            # Update onboarding_data SET status = 'processed' WHERE pan = :pan
                            update_status_stmt = (
                                update(OnboardingData)
                                .where(OnboardingData.pan == pan)
                                .values(status="processed")
                            )
                            await db.execute(update_status_stmt)

                    # Commit in batches
                    if (result.imported + result.updated) % 100 == 0:
                        await db.commit()

                except Exception as e:
                    result.errors.append(f"Row {row_idx}: {str(e)}")
                    continue

            # Final commit
            await db.commit()

        except Exception as e:
            result.errors.append(f"File processing error: {str(e)}")
            await db.rollback()

        return result

    @staticmethod
    async def import_portfolio(
        db: AsyncSession,
        file_bytes: bytes,
        uploaded_by: int
    ) -> ImportResult:
        result = ImportResult()

        try:
            # Parse xlsx
            workbook = openpyxl.load_workbook(BytesIO(file_bytes), read_only=True, data_only=True)
            sheet = workbook.active
            rows = list(sheet.iter_rows(values_only=True))

            if len(rows) < 2:
                result.errors.append("File must contain a header row and at least one data row")
                return result

            # Find actual header row (handles banner rows in exported reports)
            expected_pf_cols = {"client", "client_pan", "debt", "equity", "total", "allocation", "hybrid"}
            header_idx = find_header_row(rows, expected_pf_cols)

            # Extract and normalize headers
            headers = [normalize_header(str(h)) if h is not None else "" for h in rows[header_idx]]

            # Column mapping for portfolio
            column_mapping = {
                "client": "client_name"
            }

            # Process data rows (start after header row)
            for row_idx, row_values in enumerate(rows[header_idx + 1:], start=header_idx + 2):
                try:
                    result.total_rows += 1

                    # Create row dict
                    row_dict = dict(zip(headers, row_values))

                    # Skip empty rows
                    if is_row_empty(row_dict):
                        result.skipped += 1
                        continue

                    # Parse and validate required fields
                    client_name = row_dict.get("client") or row_dict.get("client_name")
                    if client_name:
                        client_name = str(client_name).strip()
                    client_pan = parse_pan(row_dict.get("client_pan"))

                    # Skip rows where both client_name and client_pan are empty
                    if not client_name and not client_pan:
                        result.skipped += 1
                        continue

                    # Parse all portfolio fields
                    data = {}

                    # String fields
                    string_fields = [
                        "client_name", "family_head", "app_code", "equity_code",
                        "operations", "operations_code", "relationship_manager",
                        "relationship_manager_code", "sub_broker", "sub_broker_code",
                        "client_iwell_code", "family_head_iwell_code",
                        "client_iwell_code_2", "family_head_iwell_code_2"
                    ]

                    for field in string_fields:
                        if field == "client_name":
                            data[field] = client_name
                        else:
                            value = row_dict.get(field)
                            if value is not None:
                                data[field] = str(value).strip() if str(value).strip() else None

                    # Decimal fields
                    decimal_fields = [
                        "debt", "equity", "hybrid", "liquid_and_ultra_short", "other",
                        "arbitrage", "total", "allocation", "units"
                    ]
                    for field in decimal_fields:
                        data[field] = parse_decimal(row_dict.get(field))

                    # Add required fields
                    data["client_pan"] = client_pan
                    data["uploaded_by"] = uploaded_by

                    # Check if record exists (upsert on client_pan)
                    existing_record = None
                    if client_pan:
                        stmt = select(PortfolioData).where(PortfolioData.client_pan == client_pan)
                        result_row = await db.execute(stmt)
                        existing_record = result_row.scalar_one_or_none()

                    if existing_record:
                        # Update existing record
                        update_stmt = (
                            update(PortfolioData)
                            .where(PortfolioData.client_pan == client_pan)
                            .values(**data)
                        )
                        await db.execute(update_stmt)
                        result.updated += 1
                    else:
                        # Insert new record
                        insert_stmt = insert(PortfolioData).values(**data)
                        await db.execute(insert_stmt)
                        result.imported += 1

                    # Commit in batches
                    if (result.imported + result.updated) % 100 == 0:
                        await db.commit()

                except Exception as e:
                    result.errors.append(f"Row {row_idx}: {str(e)}")
                    continue

            # Final commit
            await db.commit()

        except Exception as e:
            result.errors.append(f"File processing error: {str(e)}")
            await db.rollback()

        return result