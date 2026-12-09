"""initial schema"""

import sqlalchemy as sa

from alembic import op

revision = "0001"
down_revision = None


def upgrade() -> None:
    op.create_table(
        "markets",
        sa.Column("ticker", sa.String(64), primary_key=True),
        sa.Column("series_ticker", sa.String(32), nullable=False, index=True),
        sa.Column("open_time", sa.DateTime(timezone=True)),
        sa.Column("close_time", sa.DateTime(timezone=True)),
        sa.Column("result", sa.String(8)),
        sa.Column("raw", sa.JSON, nullable=False),
    )
    op.create_table(
        "orderbook_snapshots",
        sa.Column("id", sa.BigInteger, primary_key=True, autoincrement=True),
        sa.Column("ticker", sa.String(64), nullable=False, index=True),
        sa.Column("captured_at", sa.DateTime(timezone=True), nullable=False, index=True),
        sa.Column("yes_bids", sa.JSON, nullable=False),
        sa.Column("no_bids", sa.JSON, nullable=False),
    )
    op.create_table(
        "audit_log",
        sa.Column("id", sa.BigInteger, primary_key=True, autoincrement=True),
        sa.Column("at", sa.DateTime(timezone=True), nullable=False, index=True),
        sa.Column("event", sa.String(64), nullable=False),
        sa.Column("detail", sa.JSON, nullable=False),
    )


def downgrade() -> None:
    op.drop_table("audit_log")
    op.drop_table("orderbook_snapshots")
    op.drop_table("markets")
