"""Rename operations to client_list and simplify

Revision ID: 003_simplify
Revises: 002_add_client_master
Create Date: 2026-03-22 20:30:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '003_simplify'
down_revision: Union[str, None] = '002_add_client_master'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Drop client_master table (and its indexes)
    op.drop_index('idx_client_master_pan', table_name='client_master')
    op.drop_table('client_master')

    # 2. Rename table operations_data → client_list
    op.execute("RENAME TABLE operations_data TO client_list")

    # 3. Drop old index idx_operations_pan, create new idx_client_list_pan on client_list.pan
    op.drop_index('idx_operations_pan', table_name='client_list')
    op.create_index('idx_client_list_pan', 'client_list', ['pan'], unique=False)

    # 4. Add status column to onboarding_data: VARCHAR(20) DEFAULT 'pending'
    op.add_column('onboarding_data', sa.Column('status', sa.String(length=20), nullable=True, server_default='pending'))


def downgrade() -> None:
    # 1. Remove status column from onboarding_data
    op.drop_column('onboarding_data', 'status')

    # 2. Drop idx_client_list_pan, rename client_list → operations_data, create idx_operations_pan
    op.drop_index('idx_client_list_pan', table_name='client_list')
    op.execute("RENAME TABLE client_list TO operations_data")
    op.create_index('idx_operations_pan', 'operations_data', ['pan'], unique=False)

    # 3. Recreate client_master table (just the basic structure for reversibility)
    op.create_table('client_master',
        sa.Column('id', sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column('pan', sa.String(length=20), nullable=True),

        # Source tracking - boolean flags
        sa.Column('has_onboarding', sa.Boolean(), nullable=False, server_default=sa.text('false')),
        sa.Column('has_operations', sa.Boolean(), nullable=False, server_default=sa.text('false')),
        sa.Column('has_portfolio', sa.Boolean(), nullable=False, server_default=sa.text('false')),

        # From onboarding
        sa.Column('ob_first_name', sa.String(length=255), nullable=True),
        sa.Column('ob_last_name', sa.String(length=255), nullable=True),
        sa.Column('ob_dob', sa.Date(), nullable=True),
        sa.Column('ob_client_id', sa.String(length=100), nullable=True),
        sa.Column('ob_client_no', sa.String(length=100), nullable=True),
        sa.Column('ob_mobile', sa.String(length=20), nullable=True),
        sa.Column('ob_email', sa.String(length=255), nullable=True),
        sa.Column('ob_address', sa.Text(), nullable=True),
        sa.Column('ob_rm_name', sa.String(length=255), nullable=True),

        # From operations (key display fields)
        sa.Column('op_name', sa.String(length=255), nullable=True),
        sa.Column('op_app_code', sa.String(length=100), nullable=True),
        sa.Column('op_email', sa.String(length=255), nullable=True),
        sa.Column('op_mobile', sa.String(length=20), nullable=True),
        sa.Column('op_aum', sa.Numeric(precision=15, scale=2), nullable=True),
        sa.Column('op_relationship_manager', sa.String(length=255), nullable=True),
        sa.Column('op_iwell_code', sa.String(length=100), nullable=True),
        sa.Column('op_city', sa.String(length=100), nullable=True),
        sa.Column('op_profession', sa.String(length=255), nullable=True),
        sa.Column('op_kyc_check', sa.String(length=100), nullable=True),

        # From portfolio
        sa.Column('pf_client_name', sa.String(length=255), nullable=True),
        sa.Column('pf_debt', sa.Numeric(precision=15, scale=2), nullable=True),
        sa.Column('pf_equity', sa.Numeric(precision=15, scale=2), nullable=True),
        sa.Column('pf_hybrid', sa.Numeric(precision=15, scale=2), nullable=True),
        sa.Column('pf_liquid_and_ultra_short', sa.Numeric(precision=15, scale=2), nullable=True),
        sa.Column('pf_other', sa.Numeric(precision=15, scale=2), nullable=True),
        sa.Column('pf_arbitrage', sa.Numeric(precision=15, scale=2), nullable=True),
        sa.Column('pf_total', sa.Numeric(precision=15, scale=2), nullable=True),
        sa.Column('pf_allocation', sa.Numeric(precision=5, scale=2), nullable=True),

        # Data quality flags
        sa.Column('missing_pan', sa.Boolean(), nullable=False, server_default=sa.text('false')),
        sa.Column('pan_mismatch', sa.Boolean(), nullable=False, server_default=sa.text('false')),
        sa.Column('mismatch_detail', sa.Text(), nullable=True),

        # Timestamps
        sa.Column('created_at', sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.func.now(), nullable=False),

        sa.PrimaryKeyConstraint('id'),
        # MySQL allows multiple NULLs in UNIQUE — non-null PANs are deduplicated
        sa.UniqueConstraint('pan', name='uq_client_master_pan'),
    )

    op.create_index('idx_client_master_pan', 'client_master', ['pan'], unique=False)