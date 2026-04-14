"""Entrypoint: foreground daemon-friendly process (use LaunchAgent/systemd for background)."""

from __future__ import annotations

import argparse
import asyncio
import logging
import signal

from decbot.bot import DecBot, setup_logging

log = logging.getLogger(__name__)


def _parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Decbot background automation")
    p.add_argument(
        "--interval",
        type=float,
        default=60.0,
        help="Seconds between ticks (default: 60)",
    )
    p.add_argument(
        "--debug",
        action="store_true",
        help="Verbose logging",
    )
    return p.parse_args(argv)


async def _amain(args: argparse.Namespace) -> None:
    setup_logging(logging.DEBUG if args.debug else logging.INFO)
    bot = DecBot(interval_seconds=args.interval)
    loop = asyncio.get_running_loop()

    def _on_signal() -> None:
        log.info("signal received, stopping")
        bot.request_stop()

    for sig in (signal.SIGINT, signal.SIGTERM):
        try:
            loop.add_signal_handler(sig, _on_signal)
        except NotImplementedError:
            # Windows
            signal.signal(sig, lambda *_: bot.request_stop())

    await bot.run()


def run_sync(argv: list[str] | None = None) -> None:
    args = _parse_args(argv)
    try:
        asyncio.run(_amain(args))
    except KeyboardInterrupt:
        pass


def main() -> None:
    run_sync()


if __name__ == "__main__":
    main()
