from __future__ import annotations

from types import TracebackType
from typing import Optional, Type

import structlog
from fake_useragent import UserAgent
from playwright.async_api import Browser, Page, async_playwright
from playwright_stealth import Stealth

from .config import Settings


log = structlog.get_logger(__name__)


class BrowserManager:
    def __init__(
        self,
        settings: Settings,
        headless_override: Optional[bool] = None,
        timeout_override_ms: Optional[int] = None,
    ):
        self.settings = settings
        self._headless = settings.HEADLESS if headless_override is None else headless_override
        self._timeout_ms = settings.TIMEOUT_MS if timeout_override_ms is None else timeout_override_ms
        self._playwright = None
        self.browser: Optional[Browser] = None
        self.page: Optional[Page] = None

    async def __aenter__(self) -> Page:
        settings = self.settings
        log.info(
            "browser.launch",
            headless=self._headless,
            stealth=settings.STEALTH_ENABLED,
        )
        self._playwright = await async_playwright().start()
        browser = await self._playwright.chromium.launch(headless=self._headless)

        # Build a Chromium-like UA to avoid stealth sec-ch-ua parsing issues
        user_agent = settings.USER_AGENT
        if not user_agent:
            try:
                ua = UserAgent()
                # Prefer a Chrome UA explicitly
                user_agent = ua.chrome
            except Exception:
                user_agent = ""
            if not user_agent or "Chrome/" not in user_agent:
                # fallback to a reasonable desktop Chrome UA if generator fails or returns non-Chrome
                user_agent = (
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/123.0.0.0 Safari/537.36"
                )
        context = await browser.new_context(user_agent=user_agent)
        # Apply default timeouts on the context
        try:
            context.set_default_timeout(self._timeout_ms)
            context.set_default_navigation_timeout(self._timeout_ms)
        except Exception:
            # If context methods are unavailable, apply on page below
            pass

        if settings.STEALTH_ENABLED:
            log.info("browser.apply_stealth")
            ua_override = user_agent if "Chrome/" in user_agent else None
            stealth = Stealth(
                navigator_user_agent_override=ua_override,
            )
            await stealth.apply_stealth_async(context)

        page = await context.new_page()
        try:
            page.set_default_timeout(self._timeout_ms)
            page.set_default_navigation_timeout(self._timeout_ms)
        except Exception:
            pass

        self.browser = browser
        self.page = page
        return page

    async def __aexit__(
        self,
        exc_type: Optional[Type[BaseException]],
        exc_val: Optional[BaseException],
        exc_tb: Optional[TracebackType],
    ) -> None:
        try:
            if self.page and not self.page.is_closed():
                await self.page.context.close()
        finally:
            if self.browser:
                await self.browser.close()
            if self._playwright:
                await self._playwright.stop()
