from __future__ import annotations

import asyncio
from typing import Optional
from urllib.parse import urlparse

import structlog
import typer
from playwright.async_api import async_playwright

from .auth import Authenticator
from .config import get_settings
from .crawl import Crawler
from .extract import Extractor
from .log_config import configure_logging
from .storage import StorageWriter


app = typer.Typer(add_completion=False)
log = structlog.get_logger(__name__)


async def _run_scrape(headless_override: Optional[bool] = None) -> None:
    settings = get_settings()
    configure_logging(json=settings.LOG_JSON, level=settings.LOG_LEVEL)

    writer = StorageWriter(settings.SAVE_DIR)

    async with async_playwright() as p:
        headless = settings.HEADLESS if headless_override is None else headless_override
        browser = await p.chromium.launch(headless=headless)
        context = await browser.new_context()
        page = await context.new_page()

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

        await context.close()
        await browser.close()


@app.command()
def scrape(
    headless: Optional[bool] = typer.Option(
        None,
        help="Override headless mode (defaults to HEADLESS in env)",
        rich_help_panel="Browser",
    )
) -> None:
    """
    Logs into the forum, crawls threads, and saves post content.
    """
    asyncio.run(_run_scrape(headless_override=headless))


if __name__ == "__main__":
    app()
