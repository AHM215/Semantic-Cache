import logging
from typing import Any, Literal, Optional

from langfuse.langchain import CallbackHandler


logger = logging.getLogger("agentic-workflow.monitoring")


def log_cache_event(
    handler: Optional[CallbackHandler],
    event_type: Literal["cache_hit", "cache_miss"],
    query: str,
    cache_key: str,
    **metadata: Any,
) -> None:
    """
    Log a cache hit or miss event to Langfuse.

    Args:
        handler: Langfuse callback handler (may be None).
        event_type: Type of cache event ("cache_hit" or "cache_miss").
        query: Query text being looked up.
        cache_key: Cache key used for lookup.
        **metadata: Additional metadata (similarity_score, cached_response, reason, etc.).

    This function never raises; it logs any internal errors instead.
    """
    if handler is None:
        return

    try:
        payload = {
            "event_type": event_type,
            "query_text": query,
            "cache_key": cache_key,
            **metadata,
        }

        handler.trace.event(
            name="cache_lookup",
            metadata=payload,
        )
    except Exception as exc:  # pragma: no cover - defensive
        logger.error(f"Failed to log cache event to Langfuse: {exc}")

