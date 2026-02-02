"""Observability: Langfuse (CrewAI tracing) + OpenLIT (AutoGen monitoring).

- CrewAI: OpenInference CrewAIInstrumentor → Langfuse.
- AutoGen: OpenLIT → Langfuse (LLM calls, agent conversations).

Configure via .env: LANGFUSE_SECRET_KEY, LANGFUSE_PUBLIC_KEY, LANGFUSE_BASE_URL.
Never commit real keys; use .env only.
"""

from __future__ import annotations

import base64
import os
from typing import Any, Optional

_langfuse_client: Any = None
_initialized: bool = False


def _ensure_langfuse_env() -> tuple[bool, str]:
    """Ensure LANGFUSE_* are in os.environ (from config).
    Returns (True, "") if all set, else (False, reason)."""
    try:
        from .config import get_config
        c = get_config()
        s = c.settings
        pk = getattr(s, "langfuse_public_key", None) or os.environ.get("LANGFUSE_PUBLIC_KEY")
        sk = getattr(s, "langfuse_secret_key", None) or os.environ.get("LANGFUSE_SECRET_KEY")
        base = getattr(s, "langfuse_base_url", None) or os.environ.get("LANGFUSE_BASE_URL", "https://cloud.langfuse.com")
        if not pk or not sk:
            return False, "LANGFUSE_PUBLIC_KEY or LANGFUSE_SECRET_KEY not set in config/.env"
        if pk.startswith("pk-lf-your-") or sk.startswith("sk-lf-your-"):
            return False, "Langfuse keys look like placeholders; set real keys from https://cloud.langfuse.com → Project Settings"
        os.environ.setdefault("LANGFUSE_PUBLIC_KEY", pk)
        os.environ.setdefault("LANGFUSE_SECRET_KEY", sk)
        os.environ.setdefault("LANGFUSE_BASE_URL", base)
        return True, ""
    except Exception as e:
        return False, str(e)


def _set_otel_langfuse_env() -> None:
    """Set OTEL_EXPORTER_OTLP_* to Langfuse for OpenLIT / OTLP backends."""
    base = os.environ.get("LANGFUSE_BASE_URL", "https://cloud.langfuse.com").rstrip("/")
    pk = os.environ.get("LANGFUSE_PUBLIC_KEY")
    sk = os.environ.get("LANGFUSE_SECRET_KEY")
    if not pk or not sk:
        return
    endpoint = f"{base}/api/public/otel"
    auth = base64.b64encode(f"{pk}:{sk}".encode()).decode()
    os.environ.setdefault("OTEL_EXPORTER_OTLP_ENDPOINT", endpoint)
    os.environ.setdefault("OTEL_EXPORTER_OTLP_HEADERS", f"Authorization=Basic {auth}")


def init_observability() -> bool:
    """Initialize Langfuse + CrewAI instrumentation + OpenLIT (AutoGen monitoring).

    Call once at startup when ENABLE_TRACING and Langfuse keys are set.
    Returns True if initialized, False otherwise.
    """
    global _langfuse_client, _initialized
    if _initialized:
        return _langfuse_client is not None
    try:
        from .config import get_config
        if not getattr(get_config().settings, "enable_tracing", True):
            _initialized = True
            return False
    except Exception:
        pass
    ok, reason = _ensure_langfuse_env()
    if not ok:
        try:
            from .logger import get_logger
            get_logger().warning("Langfuse disabled: %s", reason)
        except Exception:
            pass
        _initialized = True
        return False

    try:
        from langfuse import Langfuse
        client = Langfuse()
        if not client.auth_check():
            try:
                from .logger import get_logger
                get_logger().warning(
                    "Langfuse disabled: auth_check failed. Check LANGFUSE_SECRET_KEY and LANGFUSE_PUBLIC_KEY in config/.env and network."
                )
            except Exception:
                pass
            _initialized = True
            return False
        _langfuse_client = client
    except Exception as e:
        try:
            from .logger import get_logger
            get_logger().warning("Langfuse disabled: %s", e)
        except Exception:
            pass
        _initialized = True
        return False

    # CrewAI: OpenInference instrumentation → Langfuse
    try:
        from openinference.instrumentation.crewai import CrewAIInstrumentor
        CrewAIInstrumentor().instrument(skip_dep_check=True)
    except Exception:
        pass

    # AutoGen: OpenLIT → Langfuse (monitors LLM calls / agent conversations)
    try:
        import openlit
        _set_otel_langfuse_env()
        otel_tracer = getattr(_langfuse_client, "_otel_tracer", None)
        if otel_tracer is not None:
            openlit.init(tracer=otel_tracer, disable_batch=True)
        else:
            openlit.init(disable_batch=True)
    except Exception:
        pass

    _initialized = True
    return True


def get_langfuse_client():
    """Return Langfuse client if observability was initialized, else None."""
    return _langfuse_client


def flush_langfuse() -> None:
    """Flush Langfuse client (call at end of run so traces are sent to Langfuse Cloud)."""
    c = _langfuse_client
    if c is not None:
        try:
            c.flush()
            from .logger import get_logger
            get_logger().debug("Langfuse flush completed")
        except Exception as e:
            try:
                from .logger import get_logger
                get_logger().warning("Langfuse flush failed: %s", e)
            except Exception:
                pass
