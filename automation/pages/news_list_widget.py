"""Общий блок списка новостей (container_list_news.xml) для Main и News."""

from __future__ import annotations

from collections.abc import Mapping

import allure

from config import APP_PACKAGE
from pages.base_page import BasePage

SORT = "news_sort_button"
FILTER = "news_filter_button"
EDIT = "news_edit_button"
EXPAND = "expand_material_button"
ALL_NEWS = "all_news_text_view"
ALL_NEWS_BLOCK = "all_news_cards_block_constraint_layout"
RECYCLER = "news_list_recycler_view"
EMPTY_TEXT = "empty_news_list_text_view"
RETRY = "news_retry_material_button"

CARD = "news_item_material_card_view"
ITEM_TITLE = "news_item_title_text_view"
ITEM_DATE = "news_item_date_text_view"
ITEM_DESC = "news_item_description_text_view"
ITEM_EXPAND = "news_item_expand_image_view"
ITEM_CATEGORY_ICON = "category_icon_image_view"


class NewsListWidget(BasePage):
    SORT = SORT
    FILTER = FILTER
    EDIT = EDIT
    EXPAND = EXPAND
    ALL_NEWS = ALL_NEWS
    TOOLBAR_BUTTONS = (SORT, FILTER, EDIT)
    CARD_REQUIRED_CHILDREN = (ITEM_CATEGORY_ICON, ITEM_DATE, ITEM_EXPAND)

    @allure.step("Получить видимые карточки новостей")
    def cards(self):
        return self.all(CARD)

    @allure.step("Получить заголовки новостей в списке с прокруткой")
    def titles(self) -> list[str]:
        return self.titles_scrolled(CARD, ITEM_TITLE)

    @allure.step("Отфильтровать тестовые новости в порядке отображения на экране")
    def own_titles_order(self, titles_map: Mapping[str, str]) -> list[str]:
        known = set(titles_map.values())
        return [t for t in self.titles() if t in known]

    @allure.step("Получить даты публикации видимых карточек новостей")
    def dates(self) -> list[str]:
        return self.texts_in(CARD, ITEM_DATE)

    @allure.step("Получить тексты описаний раскрытых карточек новостей")
    def descriptions(self) -> list[str]:
        return [
            e.text
            for e in self.driver.find_elements("id", f"{APP_PACKAGE}:id/{ITEM_DESC}")
            if e.is_displayed() and e.text
        ]

    @allure.step("Нажать кнопку сортировки")
    def sort(self):
        self.click(SORT)
        return self

    @allure.step("Открыть фильтр новостей")
    def open_filter(self):
        self.click(FILTER)
        return self

    @allure.step("Нажать кнопку редактирования (Control panel)")
    def open_editor(self):
        self.click(EDIT)
        return self

    @allure.step("Нажать ссылку ALL NEWS")
    def open_all_news(self):
        self.click(ALL_NEWS)
        return self

    @allure.step("Раскрыть/свернуть блок последних новостей")
    def toggle_expand(self):
        self.click(EXPAND)
        return self

    @allure.step("Раскрыть карточку новости «{title}»")
    def expand_card(self, title: str):
        for card in self.cards():
            el = card.find_element("id", f"{APP_PACKAGE}:id/{ITEM_TITLE}")
            if el.text == title:
                card.click()
                return self
        raise AssertionError(f"Карточка с заголовком «{title}» не найдена: {self.titles()}")
