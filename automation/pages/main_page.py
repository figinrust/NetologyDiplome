"""Главный экран Main (fragment_main.xml)."""

from __future__ import annotations

import allure

from core.helpers import by_id, pull_to_refresh as gesture
from core.waits import text_present, visible
from pages.news_list_widget import NewsListWidget

SWIPE_REFRESH = "main_swipe_refresh"


class MainPage(NewsListWidget):
    SWIPE_REFRESH = SWIPE_REFRESH

    @allure.step("Дождаться загрузки главного экрана Main")
    def wait_until_loaded(self):
        visible(self.driver, by_id(SWIPE_REFRESH))
        return self

    @allure.step("Проверить отображение экрана Main")
    def assert_screen(self):
        text_present(self.driver, "News")
        text_present(self.driver, "ALL NEWS")
        self.el(SWIPE_REFRESH)
        return self

    @allure.step("Выполнить pull-to-refresh на Main")
    def pull_to_refresh(self):
        gesture(self.driver, SWIPE_REFRESH)
        return self
