"""Главный экран Main (fragment_main.xml)."""

from __future__ import annotations

import allure

from core.waits import text_present
from pages.news_list_widget import NewsListWidget

SWIPE_REFRESH = "main_swipe_refresh"


class MainPage(NewsListWidget):
    @allure.step("Проверить отображение экрана Main")
    def assert_screen(self):
        text_present(self.driver, "News")
        text_present(self.driver, "ALL NEWS")
        return self.el(SWIPE_REFRESH)
