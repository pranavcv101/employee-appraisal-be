"""Add employee profile fields to users table

Revision ID: 002
Revises: 001
Create Date: 2026-07-08

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "002"
down_revision: Union[str, None] = "001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("users", sa.Column("employee_id", sa.String(20), nullable=True))
    op.add_column("users", sa.Column("full_name", sa.String(255), nullable=False, server_default=""))
    op.add_column("users", sa.Column("designation", sa.String(150), nullable=False, server_default=""))
    op.add_column("users", sa.Column("date_of_joining", sa.Date(), nullable=True))
    op.add_column("users", sa.Column("skillset", sa.String(500), nullable=True))

    # Backfill existing users with employee_id using a subquery
    op.execute("""
        UPDATE users u SET employee_id = 'E-' || LPAD(sub.rn::text, 3, '0')
        FROM (
            SELECT id, ROW_NUMBER() OVER (PARTITION BY company_id ORDER BY created_at) as rn
            FROM users
        ) sub
        WHERE u.id = sub.id AND u.employee_id IS NULL
    """)

    op.alter_column("users", "employee_id", nullable=False)
    op.create_unique_constraint("uq_company_employee_id", "users", ["company_id", "employee_id"])


def downgrade() -> None:
    op.drop_constraint("uq_company_employee_id", "users", type_="unique")
    op.drop_column("users", "skillset")
    op.drop_column("users", "date_of_joining")
    op.drop_column("users", "designation")
    op.drop_column("users", "full_name")
    op.drop_column("users", "employee_id")
