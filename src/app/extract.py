from __future__ import annotations

import structlog
from playwright.async_api import Page


log = structlog.get_logger(__name__)


class Extractor:
    @staticmethod
    async def extract(page: Page) -> str:
        selector = "div#postlist.pl.bm"
        log.info("extract.start", selector=selector)
        locator = page.locator(selector)
        # Rely on default timeouts; will raise if not found
        html = await locator.inner_html()
        log.info("extract.done", length=len(html))
        return html

