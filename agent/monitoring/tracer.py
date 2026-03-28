from datetime import datetime


def format_trace_name(query: str) -> str:
    """
    Format a human-readable trace name from the user's query.

    The name is composed of the first 50 characters of the query (with ellipsis
    if truncated) plus a timestamp in ``YYYY-MM-DD HH:MM:SS`` format.
    """
    query = query or ""
    preview = query[:50]
    if len(query) > 50:
        preview += "..."

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    return f"{preview} [{timestamp}]"

