import logging
import os
from typing import Optional

from langfuse import Langfuse
from langfuse.langchain import CallbackHandler
from langfuse import Langfuse, get_client



logger = logging.getLogger("agentic-workflow.monitoring")


def _configure_logger() -> None:
    """Ensure the monitoring logger has at least a basic handler configured."""
    if logger.handlers:
        return

    handler = logging.StreamHandler()
    formatter = logging.Formatter(
        fmt="%(asctime)s | %(name)s | %(levelname)s | %(message)s"
    )
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    logger.propagate = True


_configure_logger()


def get_langfuse_handler() -> Optional[CallbackHandler]:
    """
    Get Langfuse callback handler if monitoring is enabled.

    Returns:
        CallbackHandler: Langfuse callback handler if enabled and configured
        None: If monitoring is disabled or configuration is invalid

    Environment Variables Required:
        LANGFUSE_ENABLED: "true" to enable monitoring (case-insensitive)
        LANGFUSE_PUBLIC_KEY: Langfuse public API key
        LANGFUSE_SECRET_KEY: Langfuse secret API key
        LANGFUSE_HOST: Langfuse host URL (optional, defaults to cloud)

    Raises:
        No exceptions raised - errors are logged and None is returned.
    """
    enabled = os.getenv("LANGFUSE_ENABLED", "").lower() == "true"
    if not enabled:
        # Silent disable is allowed, but we log when explicitly set to false.
        if os.getenv("LANGFUSE_ENABLED") is not None:
            logger.info("Langfuse monitoring disabled via LANGFUSE_ENABLED.")
        return None

    public_key = os.getenv("LANGFUSE_PUBLIC_KEY")
    secret_key = os.getenv("LANGFUSE_SECRET_KEY")
    host = os.getenv("LANGFUSE_HOST", "https://cloud.langfuse.com")

    if not public_key or not secret_key:
        logger.error(
            "Langfuse monitoring enabled but credentials are missing: "
            "LANGFUSE_PUBLIC_KEY / LANGFUSE_SECRET_KEY."
        )
        return None

    try:
        # Langfuse(
        #     public_key=public_key,
        #     secret_key=secret_key,
        #     host=host
        # )
        # langfuse = get_client()
        handler = CallbackHandler()
        logger.info("✓ Langfuse monitoring enabled.")
        return handler
    except Exception as exc:  # pragma: no cover - defensive
        logger.error(f"✗ Langfuse initialization failed: {exc}")
        return None

