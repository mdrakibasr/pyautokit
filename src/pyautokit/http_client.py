"""Minimal zero-dependency HTTP JSON client with retry support."""

from __future__ import annotations

import json
import urllib.request
from typing import Any, Dict, Optional

from .workflow import retry


@retry(attempts=3, delay_seconds=0.3, backoff=2.0)
def http_get_json(url: str, headers: Optional[Dict[str, str]] = None, timeout: float = 15.0) -> Any:
    """Perform an HTTP GET request and parse JSON response."""
    req = urllib.request.Request(url, headers=headers or {"User-Agent": "PyAutoKit/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


@retry(attempts=3, delay_seconds=0.3, backoff=2.0)
def http_post_json(
    url: str,
    payload: Dict[str, Any],
    headers: Optional[Dict[str, str]] = None,
    timeout: float = 15.0,
) -> Any:
    """Perform an HTTP POST with JSON payload and parse JSON response."""
    hdrs = {"Content-Type": "application/json", "User-Agent": "PyAutoKit/1.0"}
    if headers:
        hdrs.update(headers)
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers=hdrs, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))
