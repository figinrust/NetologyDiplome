"""Экран Control panel (fragment_news_control_panel.xml, item_news_control_panel.xml)."""

from __future__ import annotations

import allure
from selenium.webdriver.remote.webelement import WebElement

from config import APP_PACKAGE
from core.helpers import pull_to_refresh
from core.waits import text_present
from pages.base_page import BasePage

SWIPE_REFRESH = "news_control_panel_swipe_to_refresh"
ADD = "add_news_image_view"
SORT = "news_sort_button"
FILTER = "news_filter_button"
RECYCLER = "news_list_recycler_view"
EMPTY_TEXT = "control_panel_empty_news_list_text_view"
RETRY = "control_panel_news_retry_material_button"

CARD = "news_item_material_card_view"
ITEM_TITLE = "news_item_title_text_view"
ITEM_PUBLISHED = "news_item_published_text_view"
ITEM_AUTHOR = "news_item_author_name_text_view"
ITEM_PUB_DATE = "news_item_publication_date_text_view"
ITEM_CREATE_DATE = "news_item_create_date_text_view"
ITEM_DELETE = "news_item_delete_image_view"
ITEM_EDIT = "news_item_edit_image_view"
ITEM_DESC = "news_item_description_text_view"

DELETE_DIALOG_TEXT = "Are you sure you want to permanently delete the document?"


class ControlPanelPage(BasePage):
    ADD = ADD
    SORT = SORT
    FILTER = FILTER
    EMPTY_TEXT = EMPTY_TEXT
    TOOLBAR_ITEMS = (SORT, FILTER, ADD)

    @allure.step("Проверить экран «Control panel»")
    def assert_screen(self):
        text_present(self.driver, "Control panel")
        return self.el(SWIPE_REFRESH)

    @allure.step("Получить список заголовков новостей в Control panel")
    def titles(self) -> list[str]:
        return self.titles_scrolled(CARD, ITEM_TITLE)

    @allure.step("Найти карточку новости «{title}» в Control panel")
    def card(self, title: str) -> WebElement:
        return self.find_card_scrolled(CARD, ITEM_TITLE, title)

    @allure.step("Получить статус новости «{title}»")
    def status_of(self, title: str) -> str:
        return self.card(title).find_element("id", f"{APP_PACKAGE}:id/{ITEM_PUBLISHED}").text

    @allure.step("Получить автора новости «{title}»")
    def author_of(self, title: str) -> str:
        return self.card(title).find_element("id", f"{APP_PACKAGE}:id/{ITEM_AUTHOR}").text

    @allure.step("Обновить список Control panel (pull-to-refresh)")
    def refresh(self):
        pull_to_refresh(self.driver, SWIPE_REFRESH)
        return self

    @allure.step("Добавить новость")
    def add_news(self):
        self.click(ADD)
        return self

    @allure.step("Удалить новость «{title}» с подтверждением")
    def delete_news(self, title: str):
        self.card(title).find_element("id", f"{APP_PACKAGE}:id/{ITEM_DELETE}").click()
        self.dialog_text(DELETE_DIALOG_TEXT)
        self.dialog_ok()
        return self

    @allure.step("Открыть редактирование новости «{title}»")
    def edit_news(self, title: str):
        self.card(title).find_element("id", f"{APP_PACKAGE}:id/{ITEM_EDIT}").click()
        return self

    @allure.step("Проверить пустое состояние Control panel")
    def assert_empty(self):
        text_present(self.driver, "There is nothing here yet…")
        return self.el(EMPTY_TEXT)

    @allure.step("Проверить отображение пустого состояния или диалога предупреждения")
    def is_empty_state_or_dialog_visible(self) -> bool:
        return self.is_visible(EMPTY_TEXT) or self.has_system_dialog_message()
