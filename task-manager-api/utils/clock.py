from datetime import UTC, datetime


def utc_now():
    """SQLite guarda o UTC sem offset, inclusive nas colunas criadas pelo legado."""
    return datetime.now(UTC).replace(tzinfo=None)
