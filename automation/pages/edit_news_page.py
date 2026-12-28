"""Форма Creating / Editing (fragment_create_edit_news.xml)."""

from __future__ import annotations

import allure

from core.waits import text_present
from pages import pickers
from pages.base_page import BasePage

CATEGORY = "news_category_auto_complete"
TITLE = "news_title_edit_text"
PUBLISH_DATE = "news_publish_date_edit_text"
PUBLISH_TIME = "news_publish_time_edit_text"
DESCRIPTION = "news_description_edit_text"
ACTIVE_SWITCH = "news_active_switch"
SAVE = "news_save_button"
CANCEL = "news_cancel_button"

CANCEL_DIALOG_TEXT = "The changes won't be saved, do you really want to log out?"


class EditNewsPage(BasePage):
    @allure.step("Проверить форму «Creating»")
    def assert_creating(self):
        text_present(self.driver, "Creating")
        return self.el(SAVE)

    @allure.step("Проверить форму «Editing»")
    def assert_editing(self):
        text_present(self.driver, "Editing")
        return self.el(SAVE)

    @allure.step("Выбрать категорию «{category}»")
    def select_category(self, category: str):
        self.type_text(CATEGORY, category)
        self.hide_keyboard()
        return self

    @allure.step("Заполнить заголовок: {title}")
    def set_title(self, title: str):
        self.type_text(TITLE, title)
        return self

    @allure.step("Заполнить описание")
    def set_description(self, description: str):
        self.type_text(DESCRIPTION, description)
        return self

    @allure.step("Выбрать дату публикации")
    def set_publish_date(self, year: int, month: int, day: int):
        self.click(PUBLISH_DATE)
        pickers.set_date(self.driver, year, month, day)
        return self

    @allure.step("Выбрать время публикации")
    def set_publish_time(self, hour: int, minute: int):
        self.click(PUBLISH_TIME)
        pickers.set_time(self.driver, hour, minute)
        return self

    @allure.step("Нажать SAVE")
    def save(self):
        self.click(SAVE)
        return self

    @allure.step("Быстро нажать SAVE два раза подряд")
    def double_save(self):
        from core.helpers import double_click

        double_click(self.clickable_save())
        return self

    def clickable_save(self):
        from core import waits
        from core.helpers import by_id

        return waits.clickable(self.driver, by_id(SAVE))

    @allure.step("Нажать CANCEL")
    def cancel(self):
        self.click(CANCEL)
        return self
