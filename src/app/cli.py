from __future__ import annotations

import asyncio
from typing import Optional
from urllib.parse import urlparse

import structlog
import typer

from .auth import Authenticator
from .config import get_settings
from .crawl import Crawler
from .extract import Extractor
from .log_config import configure_logging
from .storage import StorageWriter
from .browser_manager import BrowserManager
from .stealth_testing import StealthTester


app = typer.Typer(add_completion=False)
log = structlog.get_logger(__name__)


async def _run_scrape(headless_override: Optional[bool] = None, timeout_override_ms: Optional[int] = None) -> None:
    settings = get_settings()
    configure_logging(json=settings.LOG_JSON, level=settings.LOG_LEVEL)

    writer = StorageWriter(settings.SAVE_DIR)

    async with BrowserManager(
        settings,
        headless_override=headless_override,
        timeout_override_ms=timeout_override_ms,
    ) as page:
        await Authenticator.login(page, settings)

        crawler = Crawler(page, settings)
        threads = await crawler.crawl()

        log.info("cli.threads_discovered", count=len(threads))

        for url in threads:
            log.info("cli.visit_thread", url=url)
            await page.goto(url)
            html = await Extractor.extract(page)
            # derive a filename from the URL path
            path = urlparse(url).path
            name = path.rsplit("/", 1)[-1] or "thread"
            writer.save_html(html, name)


@app.command()
def scrape(
    headless: Optional[bool] = typer.Option(
        None,
        help="Override headless mode (defaults to HEADLESS in env)",
        rich_help_panel="Browser",
    ),
    timeout_ms: Optional[int] = typer.Option(
        None,
        help="Override default timeout in milliseconds (defaults to TIMEOUT_MS in env)",
        rich_help_panel="Browser",
    )
) -> None:
    """
    Logs into the forum, crawls threads, and saves post content.
    """
    asyncio.run(_run_scrape(headless_override=headless, timeout_override_ms=timeout_ms))


@app.command("test-stealth")
def test_stealth(
    headless: Optional[bool] = typer.Option(
        None,
        help="Override headless mode (defaults to HEADLESS in env)",
        rich_help_panel="Browser",
    ),
    timeout_ms: Optional[int] = typer.Option(
        None,
        help="Override default timeout in milliseconds (defaults to TIMEOUT_MS in env)",
        rich_help_panel="Browser",
    ),
    output: str = typer.Option(
        "stealth_screenshot.png",
        help="Path to save the detection test screenshot",
    ),
) -> None:
    """Open a bot-detection test page and save a screenshot."""
    settings = get_settings()
    configure_logging(json=settings.LOG_JSON, level=settings.LOG_LEVEL)

    async def _run() -> None:
        async with BrowserManager(
            settings,
            headless_override=headless,
            timeout_override_ms=timeout_ms,
        ) as page:
            await StealthTester.test(page, output)

    asyncio.run(_run())


if __name__ == "__main__":
    app()
