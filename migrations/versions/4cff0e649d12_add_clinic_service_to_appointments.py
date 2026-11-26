"""add clinic service to appointments

Revision ID: 4cff0e649d12
Revises: 5f86cfe3edc2
Create Date: 2026-11-25 20:32:52.885701

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '4cff0e649d12'
down_revision: Union[str, Sequence[str], None] = '5f86cfe3edc2'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None



def upgrade() -> None:
    op.add_column(
        'appointments',
        sa.Column('clinic_service_id', sa.Integer(), nullable=False)
    )

    op.create_foreign_key(
        'fk_appointments_clinic_service_id',
        'appointments',
        'clinic_services',
        ['clinic_service_id'],
        ['id']
    )


def downgrade() -> None:
    op.drop_constraint(
        'fk_appointments_clinic_service_id',
        'appointments',
        type_='foreignkey'
    )

    op.drop_column('appointments', 'clinic_service_id')
