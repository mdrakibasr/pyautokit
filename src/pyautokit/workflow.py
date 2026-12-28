"""Workflow engine, retry handling, configuration, and structured logging."""

from __future__ import annotations

import functools
import json
import logging
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple


def setup_logger(name: str = "pyautokit", level: int = logging.INFO) -> logging.Logger:
    """Configure a clean structured console logger."""
    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s"))
        logger.addHandler(handler)
    logger.setLevel(level)
    return logger


def retry(
    attempts: int = 3,
    delay_seconds: float = 0.25,
    backoff: float = 2.0,
    exceptions: Tuple[type[BaseException], ...] = (Exception,),
) -> Callable:
    """Decorator that retries a callable with exponential backoff."""
    def decorator(fn: Callable) -> Callable:
        @functools.wraps(fn)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            wait = delay_seconds
            last_exc: Optional[BaseException] = None
            for idx in range(attempts):
                try:
                    return fn(*args, **kwargs)
                except exceptions as exc:
                    last_exc = exc
                    if idx + 1 < attempts:
                        time.sleep(wait)
                        wait *= backoff
            assert last_exc is not None
            raise last_exc
        return wrapper
    return decorator


def load_config(path: Path | str, defaults: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Load JSON configuration merged with optional defaults."""
    cfg = dict(defaults or {})
    p = Path(path)
    if p.exists():
        cfg.update(json.loads(p.read_text(encoding="utf-8")))
    return cfg


@dataclass
class WorkflowResult:
    name: str
    succeeded: bool
    steps_completed: List[str] = field(default_factory=list)
    context: Dict[str, Any] = field(default_factory=dict)
    error: Optional[str] = None
    elapsed_ms: float = 0.0


class Workflow:
    """Composable sequential workflow runner with shared context and error capture."""

    def __init__(self, name: str) -> None:
        self.name = name
        self._steps: List[Tuple[str, Callable[[Dict[str, Any]], Any]]] = []

    def add_step(self, step_name: str, fn: Callable[[Dict[str, Any]], Any]) -> "Workflow":
        self._steps.append((step_name, fn))
        return self

    def run(self, initial_context: Optional[Dict[str, Any]] = None) -> WorkflowResult:
        t0 = time.perf_counter()
        ctx = dict(initial_context or {})
        completed: List[str] = []
        try:
            for step_name, fn in self._steps:
                out = fn(ctx)
                if out is not None:
                    ctx[step_name] = out
                completed.append(step_name)
            return WorkflowResult(
                name=self.name,
                succeeded=True,
                steps_completed=completed,
                context=ctx,
                elapsed_ms=round((time.perf_counter() - t0) * 1000, 2),
            )
        except Exception as exc:
            return WorkflowResult(
                name=self.name,
                succeeded=False,
                steps_completed=completed,
                context=ctx,
                error=f"{type(exc).__name__}: {exc}",
                elapsed_ms=round((time.perf_counter() - t0) * 1000, 2),
            )
