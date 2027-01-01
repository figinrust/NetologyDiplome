"""Страница цитат «Love is all» (fragment_our_mission.xml, item_our_mission.xml)."""

from __future__ import annotations

import allure

from config import APP_PACKAGE
from core.waits import text_present
from pages.base_page import BasePage

TITLE = "our_mission_title_text_view"
RECYCLER = "our_mission_item_list_recycler_view"
CARD = "our_mission_item_material_card_view"
QUOTE = "our_mission_item_title_text_view"
DESCRIPTION = "our_mission_item_description_text_view"


class MissionPage(BasePage):
    TITLE = TITLE
    CARD = CARD
    QUOTE = QUOTE

    @allure.step("Проверить заголовок «Love is all»")
    def assert_title(self):
        text_present(self.driver, "Love is all")
        self.el(TITLE)
        return self

    @allure.step("Получить видимые карточки цитат")
    def cards(self):
        return self.all(CARD)

    @allure.step("Собрать тексты всех цитат на странице с прокруткой")
    def quotes(self) -> list[str]:
        return self.titles_scrolled(CARD, QUOTE)

    @allure.step("Раскрыть карточку цитаты №{index}")
    def expand_card(self, index: int = 0):
        self.cards()[index].click()
        return self

    @allure.step("Свернуть карточку цитаты №{index}")
    def collapse_card(self, index: int = 0):
        self.cards()[index].click()
        return self

    @allure.step("Получить видимые описания раскрытых цитат")
    def visible_descriptions(self) -> list[str]:
        items = self.driver.find_elements("id", f"{APP_PACKAGE}:id/{DESCRIPTION}")
        return [e.text for e in items if e.is_displayed() and e.text]
