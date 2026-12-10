"""lowercase users.email

The application now lowercases emails on write and on lookup. Rows created
earlier may hold mixed-case emails and would stop matching, so normalise them.

Revision ID: d4e7a1b92c05
Revises: cc1ce4d9a86f
Create Date: 2026-12-10 20:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'd4e7a1b92c05'
down_revision: Union[str, None] = 'cc1ce4d9a86f'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Lowercase users.email, refusing to touch data if that would collide."""
    conn = op.get_bind()
    duplicates = conn.execute(
        sa.text(
            "SELECT COUNT(*) FROM ("
            "SELECT lower(email) FROM users GROUP BY lower(email) HAVING COUNT(*) > 1"
            ") AS d"
        )
    ).scalar_one()
    if duplicates:
        raise RuntimeError(
            f"Cannot lowercase users.email: {duplicates} email address(es) exist more than "
            "once when compared case-insensitively. Merge or remove the duplicate accounts, "
            "then run the migration again. No data was changed."
        )
    op.execute("UPDATE users SET email = lower(email) WHERE email <> lower(email)")


def downgrade() -> None:
    """No-op: the original mixed-case spellings are not stored, so they cannot be restored."""
    pass
