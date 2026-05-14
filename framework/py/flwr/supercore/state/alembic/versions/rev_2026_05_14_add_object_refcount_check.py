# Copyright 2026 Flower Labs GmbH. All Rights Reserved.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
# ==============================================================================
"""Add object ref_count check.

On SQLite, adding the check constraint rebuilds the objects table and copies
stored object content. Large object stores should expect the upgrade to take
time and require temporary disk space.

Revision ID: 4d9f3b8e2a1c
Revises: 6f9c4b7d2e10
Create Date: 2026-05-14 00:00:00.000000
"""
from collections.abc import Sequence

from alembic import op

# pylint: disable=no-member

# revision identifiers, used by Alembic.
revision: str = "4d9f3b8e2a1c"
down_revision: str | Sequence[str] | None = "6f9c4b7d2e10"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.execute(
        """
        UPDATE objects
        SET ref_count = (
            SELECT COUNT(*)
            FROM object_children
            WHERE object_children.child_id = objects.object_id
        )
        """
    )
    with op.batch_alter_table("objects", schema=None) as batch_op:
        batch_op.create_check_constraint(
            "ck_objects_ref_count_nonnegative",
            "ref_count >= 0",
        )


def downgrade() -> None:
    """Downgrade schema."""
    with op.batch_alter_table("objects", schema=None) as batch_op:
        batch_op.drop_constraint(
            "ck_objects_ref_count_nonnegative",
            type_="check",
        )
