"""TC-MISSION-01/02 — страница цитат «Love is all»."""

from __future__ import annotations

import allure
import pytest

from config import APP_PACKAGE
from core.helpers import swipe_down, swipe_up
from pages.app_bar import AppBar
from steps.app_steps import AppSteps

FEATURE = "Страница цитат («Love is all» / «Наша миссия»)"
CARD = "our_mission_item_material_card_view"
QUOTE = "our_mission_item_title_text_view"


@allure.feature(FEATURE)
@allure.story("TC-MISSION-01: отображение и состав (8 карточек)")
@allure.severity(allure.severity_level.NORMAL)
@allure.testcase("Cases.csv#TC-MISSION-01")
def test_tc_mission_01_cards(logged_admin: AppSteps):
    page = logged_admin.open_mission().mission
    page.assert_title()
    bar = AppBar(page.driver)
    for item in (bar.MAIN_MENU, bar.TRADEMARK, bar.OUR_MISSION, bar.PROFILE):
        assert page.is_visible(item), f"Элемент шапки {item} не виден"

    quotes = page.titles_scrolled(CARD, QUOTE)
    assert len(set(quotes)) == 8, f"Ожидалось 8 цитат, получено {len(quotes)}: {quotes}"

    with allure.step("Прокрутить список вниз и вверх"):
        swipe_up(page.driver)
        swipe_down(page.driver)
    assert page.cards()


@allure.feature(FEATURE)
@allure.story("TC-MISSION-02: раскрытие и сворачивание дополнительного текста")
@allure.severity(allure.severity_level.NORMAL)
@allure.testcase("Cases.csv#TC-MISSION-02")
def test_tc_mission_02_expand(logged_admin: AppSteps):
    page = logged_admin.open_mission().mission
    assert not page.visible_descriptions()

    with allure.step("Нажать на карточку первой цитаты"):
        page.expand_card(0)
        assert page.visible_descriptions(), "Дополнительный текст не появился"

    with allure.step("Нажать на карточку первой цитаты повторно"):
        page.collapse_card(0)
        assert not page.visible_descriptions(), "Дополнительный текст не скрылся"
