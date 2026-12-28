"""Экран News (fragment_news_list.xml)."""

from __future__ import annotations

import allure

from core.waits import text_present
from pages.news_list_widget import NewsListWidget

SWIPE_REFRESH = "news_list_swipe_refresh"


class NewsPage(NewsListWidget):
    @allure.step("Проверить отображение экрана News")
    def assert_screen(self):
        text_present(self.driver, "News")
        return self.el(SWIPE_REFRESH)

    @allure.step("Выполнить pull-to-refresh на News")
    def pull_to_refresh(self):
        from core.helpers import pull_to_refresh as gesture

        gesture(self.driver, SWIPE_REFRESH)
        return self
