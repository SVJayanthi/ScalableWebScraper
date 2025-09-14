from __future__ import annotations

import structlog
from playwright.async_api import Page

from .config import Settings


log = structlog.get_logger(__name__)


class Authenticator:
    @staticmethod
    async def login(page: Page, settings: Settings) -> None:
        log.info("login.start", url=str(settings.LOGIN_PAGE_URL))
        await page.goto(str(settings.LOGIN_PAGE_URL))

        log.info("login.fill_credentials", user=settings.USERNAME)
        await page.fill(settings.USERNAME_SELECTOR, settings.USERNAME)
        await page.fill(settings.PASSWORD_SELECTOR, settings.PASSWORD.get_secret_value())

        log.info("login.submit")
        await page.click(settings.LOGIN_SUBMIT_SELECTOR)

        log.info("login.alert_link_click", selector=settings.ALERT_LINK_SELECTOR)
        await page.click(settings.ALERT_LINK_SELECTOR)

        log.info("login.enter_email_code")
        await page.fill(settings.EMAIL_CODE_SELECTOR, settings.EMAIL_CODE)

        log.info("login.final_submit")
        await page.click(settings.EMAIL_SUBMIT_SELECTOR)

        log.info("login.done")

