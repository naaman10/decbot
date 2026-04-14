"""Core bot loop: extend `tick` for your automation."""

from __future__ import annotations

import asyncio
import logging
from typing import Any

log = logging.getLogger(__name__)


class DecBot:
    """Runs `tick` on an interval until stopped."""

    def __init__(self, *, interval_seconds: float = 60.0) -> None:
        self._interval = interval_seconds
        self._stop = asyncio.Event()

    def request_stop(self) -> None:
        self._stop.set()

    async def tick(self) -> None:
        """Override or monkey-patch for real work (API calls, checks, etc.)."""
        log.debug("tick (no-op stub)")

    async def run(self) -> None:
        log.info("bot started (interval=%ss)", self._interval)
        while not self._stop.is_set():
            try:
                await self.tick()
            except Exception:
                log.exception("tick failed")
            try:
                await asyncio.wait_for(self._stop.wait(), timeout=self._interval)
            except TimeoutError:
                pass
        log.info("bot stopped")


def setup_logging(level: int = logging.INFO) -> None:
    logging.basicConfig(
        level=level,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        datefmt="%Y-%m-%dT%H:%M:%S",
    )
