"""TC-MISSION-01/02 — страница цитат «Love is all»."""

from __future__ import annotations

import allure

from steps.app_steps import AppSteps
from utils.assertions import (
    assert_elements_visible,
    assert_empty,
    assert_equal,
    assert_not_empty,
)

FEATURE = "Страница цитат («Love is all» / «Наша миссия»)"


@allure.feature(FEATURE)
@allure.story("TC-MISSION-01: отображение и состав (8 карточек)")
@allure.severity(allure.severity_level.NORMAL)
@allure.testcase("Cases.csv#TC-MISSION-01")
def test_tc_mission_01_cards(mission_screen: AppSteps):
    page = mission_screen.mission
    page.assert_title()
    assert_elements_visible(page, mission_screen.bar.HEADER_ITEMS)

    quotes = page.quotes()
    assert_equal(len(set(quotes)), 8, f"Ожидалось 8 уникальных цитат, получено {len(quotes)}: {quotes}")

    page.scroll_down_and_up()
    assert_not_empty(page.cards(), "Карточки цитат не отображаются после прокрутки")


@allure.feature(FEATURE)
@allure.story("TC-MISSION-02: раскрытие и сворачивание дополнительного текста")
@allure.severity(allure.severity_level.NORMAL)
@allure.testcase("Cases.csv#TC-MISSION-02")
def test_tc_mission_02_expand(mission_screen: AppSteps):
    page = mission_screen.mission
    assert_empty(page.visible_descriptions(), "До раскрытия карточки дополнительный текст должен быть скрыт")

    page.expand_card(0)
    assert_not_empty(page.visible_descriptions(), "Дополнительный текст цитаты не появился")

    page.collapse_card(0)
    assert_empty(page.visible_descriptions(), "Дополнительный текст цитаты не скрылся")
