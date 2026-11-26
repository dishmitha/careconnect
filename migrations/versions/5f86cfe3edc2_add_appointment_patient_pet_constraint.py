"""add appointment patient pet constraint

Revision ID: 5f86cfe3edc2
Revises: 76c4da695386
Create Date: 2026-11-25 17:28:45.915484

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '5f86cfe3edc2'
down_revision: Union[str, Sequence[str], None] = '76c4da695386'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None



def upgrade() -> None:
    op.create_check_constraint(
        "check_patient_or_pet",
        "appointments",
        """
        (patient_id IS NOT NULL AND pet_id IS NULL)
        OR
        (patient_id IS NULL AND pet_id IS NOT NULL)
        """
    )


def downgrade() -> None:
    op.drop_constraint(
        "check_patient_or_pet",
        "appointments",
        type_="check"
    )
