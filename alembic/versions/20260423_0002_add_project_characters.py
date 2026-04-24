"""add project characters

Revision ID: 20260423_0002
Revises: 20260423_0001
Create Date: 2026-04-23 00:00:02

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "20260423_0002"
down_revision: Union[str, None] = "20260423_0001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "project_characters",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("project_id", sa.Integer(), nullable=False),
        sa.Column("character_id", sa.Integer(), nullable=False),
        sa.Column("alias", sa.String(length=120), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["character_id"], ["character_assets.id"]),
        sa.ForeignKeyConstraint(["project_id"], ["projects.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_project_characters_character_id"), "project_characters", ["character_id"], unique=False)
    op.create_index(op.f("ix_project_characters_project_id"), "project_characters", ["project_id"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_project_characters_project_id"), table_name="project_characters")
    op.drop_index(op.f("ix_project_characters_character_id"), table_name="project_characters")
    op.drop_table("project_characters")
