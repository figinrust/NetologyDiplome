"""Экран Splash (fragment_splash_screen.xml)."""

from __future__ import annotations

import allure

from core.helpers import by_id
from core.waits import WAIT_TIMEOUT, invisible
from pages.base_page import BasePage

IMAGE = "splashscreen_image_view"
PROGRESS = "splash_screen_circular_progress_indicator"
QUOTE = "splashscreen_text_view"


class SplashPage(BasePage):
    @allure.step("Проверить элементы Splash")
    def assert_splash_visible(self):
        self.el(IMAGE)
        self.el(PROGRESS)
        self.el(QUOTE)

    def wait_until_gone(self, timeout: float = WAIT_TIMEOUT) -> None:
        invisible(self.driver, by_id(IMAGE), timeout)
