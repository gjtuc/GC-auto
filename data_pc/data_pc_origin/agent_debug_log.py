# -*- coding: utf-8 -*-
"""Optional debug trace for the Origin job (o8_job / o9_facade).

PR #8 added ``agent_dbg`` calls, but this module was never committed, so
O8 ``run_writes`` failed with ModuleNotFoundError.

Off by default. Set ``DATA_PC_AGENT_DEBUG_LOG=1`` (default file under
gc-runtime-temp) or to a file path, and each call appends one JSON line.
Never raises: a debug trace must not stop the Origin job.
"""
from __future__ import annotations

import json
import os
import time
from typing import Any, Mapping, Optional

_ENV = "DATA_PC_AGENT_DEBUG_LOG"
_DEFAULT_NAME = "data_pc_agent_debug.jsonl"


def _log_path() -> Optional[str]:
    raw = (os.environ.get(_ENV) or "").strip()
    if not raw or raw.lower() in ("0", "false", "no", "off"):
        return None
    if raw.lower() in ("1", "true", "yes", "on"):
        try:
            from runtime_paths import runtime_temp_dir

            base = runtime_temp_dir()
        except Exception:
            base = os.path.join(os.path.expanduser("~"), ".cursor", "gc-runtime-temp")
        return os.path.join(base, _DEFAULT_NAME)
    return raw


def agent_dbg(
    hypothesis: str,
    location: str,
    message: str,
    data: Optional[Mapping[str, Any]] = None,
) -> None:
    """Append one debug record when enabled; otherwise do nothing."""
    path = _log_path()
    if not path:
        return
    try:
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        record = {
            "ts": time.strftime("%Y-%m-%d %H:%M:%S"),
            "hypothesis": hypothesis,
            "location": location,
            "message": message,
            "data": dict(data or {}),
        }
        with open(path, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(record, ensure_ascii=False, default=str) + "\n")
    except Exception:
        pass
