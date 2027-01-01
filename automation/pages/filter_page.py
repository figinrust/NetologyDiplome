"""Экран Filter news (fragment_filter_news.xml)."""

from __future__ import annotations

import allure

from core.waits import text_present
from pages.base_page import BasePage
from pages.pickers import set_date

TITLE = "filter_news_title_text_view"
CATEGORY = "filter_news_category_auto_complete"
DATE_START = "filter_news_date_start_edit_text"
DATE_END = "filter_news_date_end_edit_text"
ACTIVE = "filter_news_active_check_box"
INACTIVE = "filter_news_inactive_check_box"
APPLY = "filter_news_apply_button"
CANCEL = "filter_news_cancel_button"


class FilterPage(BasePage):
    DATE_START = DATE_START
    DATE_END = DATE_END

    @allure.step("Проверить экран «Filter news»")
    def assert_screen(self):
        text_present(self.driver, "Filter news")
        self.el(APPLY)
        return self

    @allure.step("Открыть дропдаун категорий")
    def open_categories(self):
        self.click(CATEGORY)
        return self

    @allure.step("Выбрать категорию «{category}»")
    def select_category(self, category: str):
        self.type_text(CATEGORY, category)
        self.hide_keyboard()
        return self

    @allure.step("Получить выбранную категорию в фильтре")
    def category_value(self) -> str:
        return self.text_of(CATEGORY)

    @allure.step("Указать дату начала периода: {day}.{month}.{year}")
    def set_date_start(self, year: int, month: int, day: int):
        self.click(DATE_START)
        set_date(self.driver, year, month, day)
        return self

    @allure.step("Указать дату окончания периода: {day}.{month}.{year}")
    def set_date_end(self, year: int, month: int, day: int):
        self.click(DATE_END)
        set_date(self.driver, year, month, day)
        return self

    @allure.step("Получить значение поля начальной даты")
    def date_start_value(self) -> str:
        return self.text_of(DATE_START)

    @allure.step("Получить значение поля конечной даты")
    def date_end_value(self) -> str:
        return self.text_of(DATE_END)

    @allure.step("Установить чекбоксы статуса: active={active}, inactive={inactive}")
    def set_status_checkboxes(self, active: bool, inactive: bool):
        for resource_id, expected in ((ACTIVE, active), (INACTIVE, inactive)):
            checkbox = self.el(resource_id)
            if checkbox.is_selected() != expected:
                checkbox.click()
        return self

    @allure.step("Получить состояние чекбоксов Active и Not active")
    def checkboxes_checked(self) -> tuple[bool, bool]:
        return self.el(ACTIVE).is_selected(), self.el(INACTIVE).is_selected()

    @allure.step("Нажать FILTER")
    def apply(self):
        self.click(APPLY)
        return self

    @allure.step("Нажать CANCEL")
    def cancel(self):
        self.click(CANCEL)
        return self
