"""Repair category rows where an image URL was saved as the slug."""

import re
import unicodedata
from typing import Sequence, Union

from alembic import op
from sqlalchemy import text


revision: str = "j4e5f6a7b8c9"
down_revision: Union[str, Sequence[str], None] = "i3c4d5e6f7a8"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _slugify(value: str) -> str:
    value = value.replace("đ", "d").replace("Đ", "D")
    normalized = unicodedata.normalize("NFKD", value)
    ascii_text = "".join(char for char in normalized if not unicodedata.combining(char))
    return re.sub(r"-+", "-", re.sub(r"[^a-zA-Z0-9]+", "-", ascii_text)).strip("-").lower()


def upgrade() -> None:
    connection = op.get_bind()
    rows = connection.execute(
        text("SELECT id, name, slug, image_url FROM categories ORDER BY id")
    ).mappings().all()
    url_slug_rows = [
        row for row in rows
        if str(row["slug"]).lower().startswith(("http://", "https://"))
    ]
    used_slugs = {
        str(row["slug"]).lower()
        for row in rows
        if not str(row["slug"]).lower().startswith(("http://", "https://"))
    }

    for row in url_slug_rows:
        existing_image_url = row["image_url"]
        image_url = existing_image_url if str(existing_image_url or "").strip() else row["slug"]
        base_slug = _slugify(row["name"]) or f"category-{str(row['id'])[:8]}"
        candidate = base_slug[:100]
        suffix = 2
        while candidate.lower() in used_slugs:
            suffix_text = f"-{suffix}"
            candidate = f"{base_slug[:100 - len(suffix_text)].rstrip('-')}{suffix_text}"
            suffix += 1

        connection.execute(
            text("UPDATE categories SET slug = :slug, image_url = :image_url WHERE id = :id"),
            {"slug": candidate, "image_url": image_url, "id": row["id"]},
        )
        used_slugs.add(candidate.lower())


def downgrade() -> None:
    # Restoring a URL into the slug would recreate the original data corruption.
    pass
