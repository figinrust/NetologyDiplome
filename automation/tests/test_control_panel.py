"""TC-CP-01, TC-CP-09 — Control panel."""

from __future__ import annotations

import allure
import pytest

from steps.app_steps import AppSteps
from utils.assertions import (
    assert_all_in,
    assert_elements_visible,
    assert_in,
    assert_not_in,
    assert_status_equals,
)

FEATURE = "Control panel"


@allure.feature(FEATURE)
@allure.story("TC-CP-01: открытие и отображение всех 6 новостей")
@allure.severity(allure.severity_level.CRITICAL)
@allure.testcase("Cases.csv#TC-CP-01")
@pytest.mark.smoke
@pytest.mark.skip(reason="Ручной регресс: список зависит от общего стенда (см. Result.md)")
def test_tc_cp_01_open(control_panel_with_standard_data: tuple[AppSteps, dict[str, str]]):
    steps, titles = control_panel_with_standard_data
    steps.cp.assert_screen()

    assert_elements_visible(steps.cp, (*steps.bar.HEADER_ITEMS, *steps.cp.TOOLBAR_ITEMS))

    displayed = steps.cp.titles()
    assert_all_in(titles.values(), displayed, "В Control panel отображены не все подготовленные новости")
    assert_status_equals(steps.cp.status_of(titles["today"]), "ACTIVE")
    assert_status_equals(steps.cp.status_of(titles["inactive"]), "NOT ACTIVE")

    steps.cp.scroll_down_and_up()
    assert_all_in(titles.values(), steps.cp.titles())


@allure.feature(FEATURE)
@allure.story("TC-CP-09: подтверждение удаления новости")
@allure.severity(allure.severity_level.NORMAL)
@allure.testcase("Cases.csv#TC-CP-09")
@pytest.mark.skip(reason="Ручной регресс: список зависит от общего стенда (см. Result.md)")
def test_tc_cp_09_delete(control_panel_with_news: tuple[AppSteps, str]):
    steps, title = control_panel_with_news
    assert_in(title, steps.cp.titles())

    steps.delete_news_via_ui(title)
    assert_not_in(title, steps.cp.titles())

    steps.verify_news_absent_in_news_and_main(title)
    steps.verify_news_absent_on_server(title)
