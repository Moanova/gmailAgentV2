"""gmailagent app tables (libelles, settings, config_history, runs, checkpoints, rapports, metriques)

Revision ID: 0001_gmailagent_app_tables
Revises:
Create Date: 2026-12-15

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0001_gmailagent_app_tables"
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = ("gmailagent",)
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "libelles",
        sa.Column("cle_logique", sa.String(255), primary_key=True),
        sa.Column("libelle_physique", sa.String(225), nullable=False),
        sa.Column("description", sa.String(1024), nullable=False, server_default=""),
    )
    op.create_table(
        "settings",
        sa.Column("cle", sa.String(255), primary_key=True),
        sa.Column("valeur", sa.String(1024), nullable=False),
        sa.Column("type", sa.String(32), nullable=False, server_default="str"),
        sa.Column("description", sa.String(1024), nullable=False, server_default=""),
    )
    op.create_table(
        "config_history",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("table", sa.String(64), nullable=False),
        sa.Column("cle", sa.String(255), nullable=False),
        sa.Column("ancienne_valeur", sa.String(1024), nullable=False, server_default=""),
        sa.Column("nouvelle_valeur", sa.String(1024), nullable=False, server_default=""),
        sa.Column("timestamp", sa.DateTime(timezone=True), nullable=False),
        sa.Column("acteur", sa.String(255), nullable=False, server_default="system"),
    )
    op.create_table(
        "runs",
        sa.Column("run_id", sa.String(255), primary_key=True),
        sa.Column("mode", sa.String(16), nullable=False),
        sa.Column("statut", sa.String(32), nullable=False),
        sa.Column("demarre_a", sa.DateTime(timezone=True), nullable=False),
        sa.Column("termine_a", sa.DateTime(timezone=True), nullable=True),
        sa.Column("erreur", sa.String(1024), nullable=True),
    )
    op.create_table(
        "checkpoints",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("run_id", sa.String(255), sa.ForeignKey("runs.run_id"), nullable=False),
        sa.Column("etape", sa.String(64), nullable=False),
        sa.Column("payload", sa.JSON(), nullable=False),
        sa.Column("timestamp", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_checkpoints_run_id", "checkpoints", ["run_id"])
    op.create_table(
        "rapports",
        sa.Column("run_id", sa.String(255), sa.ForeignKey("runs.run_id"), primary_key=True),
        sa.Column("rapport", sa.JSON(), nullable=False),
        sa.Column("timestamp", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_table(
        "metriques",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("run_id", sa.String(255), sa.ForeignKey("runs.run_id"), nullable=False),
        sa.Column("duree_s", sa.Float(), nullable=False, server_default="0"),
        sa.Column("tokens_entree", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("tokens_sortie", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("tokens_cache", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("timestamp", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_metriques_run_id", "metriques", ["run_id"])


def downgrade() -> None:
    op.drop_index("ix_metriques_run_id", table_name="metriques")
    op.drop_table("metriques")
    op.drop_table("rapports")
    op.drop_index("ix_checkpoints_run_id", table_name="checkpoints")
    op.drop_table("checkpoints")
    op.drop_table("runs")
    op.drop_table("config_history")
    op.drop_table("settings")
    op.drop_table("libelles")
