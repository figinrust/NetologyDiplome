"""TC-MAIN-01, TC-MAIN-07 — главный экран Main."""

from __future__ import annotations

import allure
import pytest

from steps.app_steps import AppSteps
from utils.assertions import (
    assert_dates_dd_mm_yyyy,
    assert_element_visible,
    assert_elements_not_visible,
    assert_elements_visible,
    assert_equal,
    assert_none_in,
)

FEATURE = "Main"


@allure.feature(FEATURE)
@allure.story("TC-MAIN-01: отображение экрана и состав ленты (3 новости)")
@allure.severity(allure.severity_level.CRITICAL)
@allure.testcase("Cases.csv#TC-MAIN-01")
@pytest.mark.smoke
@pytest.mark.skip(reason="Ручной регресс: список зависит от общего стенда (см. Result.md)")
def test_tc_main_01_feed(main_with_standard_data: tuple[AppSteps, dict[str, str]]):
    steps, titles = main_with_standard_data
    steps.main.assert_screen()

    assert_elements_visible(steps.main, (*steps.bar.HEADER_ITEMS, steps.main.ALL_NEWS))
    assert_elements_not_visible(steps.main, steps.main.TOOLBAR_BUTTONS, timeout=2)

    displayed = steps.main.titles()
    own = [t for t in displayed if t in titles.values()]
    expected = [titles["today"], titles["yesterday"], titles["2d"]]
    assert_equal(
        own,
        expected,
        f"Ожидались 3 активные опубликованные новости в порядке убывания даты, получено: {own}",
    )
    assert_none_in((titles["inactive"], titles["future"]), displayed)
    assert_dates_dd_mm_yyyy(steps.main.dates())

    steps.main.scroll_down_and_up()
    steps.main.assert_screen()


@allure.feature(FEATURE)
@allure.story("TC-MAIN-07: переход на страницу цитат по иконке")
@allure.severity(allure.severity_level.NORMAL)
@allure.testcase("Cases.csv#TC-MAIN-07")
def test_tc_main_07_open_mission(logged_admin: AppSteps):
    logged_admin.open_mission()
    assert_element_visible(logged_admin.mission, logged_admin.mission.TITLE)
