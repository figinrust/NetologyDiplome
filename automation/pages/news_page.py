"""Экран News (fragment_news_list.xml)."""

from __future__ import annotations

import allure
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support.ui import WebDriverWait

from config import APP_PACKAGE
from core.helpers import pull_to_refresh as gesture
from core.waits import text_present
from pages.news_list_widget import NewsListWidget

SWIPE_REFRESH = "news_list_swipe_refresh"


class NewsPage(NewsListWidget):
    SWIPE_REFRESH = SWIPE_REFRESH

    @allure.step("Проверить отображение экрана News")
    def assert_screen(self):
        text_present(self.driver, "News")
        self.el(SWIPE_REFRESH)
        return self

    @allure.step("Выполнить pull-to-refresh на News")
    def pull_to_refresh(self):
        gesture(self.driver, SWIPE_REFRESH)
        return self

    @allure.step("Дождаться завершения индикатора pull-to-refresh на News")
    def wait_refresh_finished(self, timeout: float = 5) -> None:
        spinner_xpath = f"//*[@resource-id='{APP_PACKAGE}:id/{SWIPE_REFRESH}']/android.widget.ImageView"
        try:
            WebDriverWait(self.driver, timeout).until(
                lambda d: not any(img.is_displayed() for img in d.find_elements("xpath", spinner_xpath))
            )
        except TimeoutException as exc:
            raise AssertionError("Индикатор pull-to-refresh завис (D-02)") from exc
