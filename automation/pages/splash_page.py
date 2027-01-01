"""Экран Splash (fragment_splash_screen.xml)."""

from __future__ import annotations

import allure
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support.ui import WebDriverWait

from config import APP_PACKAGE
from core.helpers import by_id
from core.waits import WAIT_TIMEOUT, invisible
from pages.auth_page import LOGIN as AUTH_LOGIN
from pages.base_page import BasePage

IMAGE = "splashscreen_image_view"
PROGRESS = "splash_screen_circular_progress_indicator"
QUOTE = "splashscreen_text_view"


class SplashPage(BasePage):
    @allure.step("Проверить элементы экрана Splash")
    def assert_splash_visible(self):
        self.el(IMAGE)
        self.el(PROGRESS)
        self.el(QUOTE)
        return self

    @allure.step("Дождаться скрытия экрана Splash")
    def wait_until_gone(self, timeout: float = WAIT_TIMEOUT) -> None:
        invisible(self.driver, by_id(IMAGE), timeout)

    @allure.step("Ожидать ухода со Splash на экран Authorization или сообщение об ошибке (таймаут {timeout} с)")
    def wait_exit_to_auth_or_error(self, timeout: float = 5) -> None:
        try:
            WebDriverWait(self.driver, timeout).until(lambda _: self.is_auth_or_error_displayed())
        except TimeoutException as exc:
            raise AssertionError("Приложение зависло на Splash (D-01)") from exc

    @allure.step("Проверить отображение экрана Authorization или диалога ошибки")
    def is_auth_or_error_displayed(self) -> bool:
        return bool(
            self.driver.find_elements("id", f"{APP_PACKAGE}:id/{AUTH_LOGIN}")
            or self.has_system_dialog_message()
        )
