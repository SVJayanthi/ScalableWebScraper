from __future__ import annotations

import structlog
from playwright.async_api import Page


log = structlog.get_logger(__name__)


class StealthTester:
    TEST_URL = "https://bot.sannysoft.com/"

    @staticmethod
    async def test(page: Page, output_path: str) -> None:
        log.info("stealth_test.start", url=StealthTester.TEST_URL)
        await page.goto(StealthTester.TEST_URL)
        await page.screenshot(path=output_path, full_page=True)
        log.info("stealth_test.done", screenshot_path=output_path)

