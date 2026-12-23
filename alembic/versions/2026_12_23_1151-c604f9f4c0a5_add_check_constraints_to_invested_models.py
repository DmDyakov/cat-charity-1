"""Add check constraints to invested models

Revision ID: c604f9f4c0a5
Revises: 931ccb9bcd4d
Create Date: 2026-12-23 11:51:54.361385

"""
from alembic import op


# revision identifiers, used by Alembic.
revision = 'c604f9f4c0a5'
down_revision = '931ccb9bcd4d'
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table('charityproject', schema=None) as batch_op:
        batch_op.create_check_constraint(
            'ck_full_amount_positive', 'full_amount > 0'
        )
        batch_op.create_check_constraint(
            'ck_invested_amount_not_exceed_full',
            'invested_amount <= full_amount',
        )
    with op.batch_alter_table('donation', schema=None) as batch_op:
        batch_op.create_check_constraint(
            'ck_full_amount_positive', 'full_amount > 0'
        )
        batch_op.create_check_constraint(
            'ck_invested_amount_not_exceed_full',
            'invested_amount <= full_amount',
        )


def downgrade():
    with op.batch_alter_table('donation', schema=None) as batch_op:
        batch_op.drop_constraint(
            'ck_invested_amount_not_exceed_full', type_='check'
        )
        batch_op.drop_constraint('ck_full_amount_positive', type_='check')
    with op.batch_alter_table('charityproject', schema=None) as batch_op:
        batch_op.drop_constraint(
            'ck_invested_amount_not_exceed_full', type_='check'
        )
        batch_op.drop_constraint('ck_full_amount_positive', type_='check')
