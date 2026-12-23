"""add deleting document status

Revision ID: f65c548e1c0c
Revises: c71d6702561e
Create Date: 2026-12-03 10:30:26.771476

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'f65c548e1c0c'
down_revision: Union[str, Sequence[str], None] = 'c71d6702561e'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade():

    op.execute(
        "ALTER TYPE document_status "
        "ADD VALUE IF NOT EXISTS 'deleting'"
    )

def downgrade():

    raise NotImplementedError(
        "Removing a PostgreSQL enum value "
        "requires a dedicated migration."
    )