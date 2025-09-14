from __future__ import annotations

import re
from urllib.parse import urljoin

import structlog
from bs4 import BeautifulSoup
from playwright.async_api import Page

from .config import Settings


log = structlog.get_logger(__name__)


THREAD_RE = re.compile(r"^thread.*\.html$")
TAG_RE = re.compile(r"^tag-.*\.html$")


class Crawler:
    def __init__(self, page: Page, settings: Settings):
        self.page = page
        self.settings = settings

    async def crawl(self) -> list[str]:
        page = self.page
        base = str(self.settings.BASE_URL)
        target = str(self.settings.TARGET_URL)

        log.info("crawl.start", target=target)
        await page.goto(target)

        discovered: list[str] = []

        while True:
            html = await page.content()
            soup = BeautifulSoup(html, "lxml")

            # collect thread links on current page
            for a in soup.find_all("a", href=True):
                href = a["href"].strip()
                if THREAD_RE.match(href):
                    url = urljoin(base, href)
                    discovered.append(url)

            log.info("crawl.page_threads", count=len(discovered))

            # find next page link
            next_link = soup.select_one("a.nxt")
            if not next_link:
                log.info("crawl.no_next_link")
                break
            href = next_link.get("href", "").strip()
            if not href or not TAG_RE.match(href):
                log.info("crawl.next_not_match", href=href)
                break
            next_url = urljoin(base, href)
            log.info("crawl.next", next=next_url)
            await page.goto(next_url)

        log.info("crawl.done", total=len(discovered))
        return discovered

