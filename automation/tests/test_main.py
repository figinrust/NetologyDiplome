"""TC-MAIN-01, TC-MAIN-07 — главный экран Main."""

from __future__ import annotations

import re

import allure
import pytest

from config import APP_PACKAGE
from core.helpers import swipe_down, swipe_up
from steps.app_steps import AppSteps
from steps.data_setup import setup_standard_news

FEATURE = "Main"


@allure.feature(FEATURE)
@allure.story("TC-MAIN-01: отображение экрана и состав ленты (3 новости)")
@allure.severity(allure.severity_level.CRITICAL)
@allure.testcase("Cases.csv#TC-MAIN-01")
@pytest.mark.smoke
@pytest.mark.skip(reason="Ручной регресс: список зависит от общего стенда (см. Result.md)")
def test_tc_main_01_feed(logged_admin: AppSteps):
    titles = setup_standard_news(logged_admin)
    logged_admin.driver.activate_app(APP_PACKAGE)
    with allure.step("Обновить Main, чтобы подтянуть созданные через API новости"):
        from core.helpers import pull_to_refresh

        pull_to_refresh(logged_admin.driver, "main_swipe_refresh")

    logged_admin.main.assert_screen()
    for item in (logged_admin.bar.TRADEMARK, logged_admin.bar.MAIN_MENU,
                 logged_admin.bar.OUR_MISSION, logged_admin.bar.PROFILE):
        assert logged_admin.main.is_visible(item), f"Элемент шапки {item} не виден"
    assert logged_admin.main.is_visible("all_news_text_view")
    assert not logged_admin.main.is_visible("news_sort_button", timeout=2)
    assert not logged_admin.main.is_visible("news_filter_button", timeout=2)
    assert not logged_admin.main.is_visible("news_edit_button", timeout=2)

    displayed = logged_admin.main.titles()
    own = [t for t in displayed if t in titles.values()]
    assert own == [titles["today"], titles["yesterday"], titles["2d"]], (
        f"Ожидались 3 активные опубликованные новости в порядке убывания даты, получено: {own}"
    )
    assert titles["inactive"] not in displayed
    assert titles["future"] not in displayed

    dates = logged_admin.main.dates()
    assert all(re.fullmatch(r"\d{2}\.\d{2}\.\d{4}", d) for d in dates if d)

    with allure.step("Прокрутить экран вниз и вверх"):
        swipe_up(logged_admin.driver)
        swipe_down(logged_admin.driver)
    logged_admin.main.assert_screen()


@allure.feature(FEATURE)
@allure.story("TC-MAIN-07: переход на страницу цитат по иконке")
@allure.severity(allure.severity_level.NORMAL)
@allure.testcase("Cases.csv#TC-MAIN-07")
def test_tc_main_07_open_mission(logged_admin: AppSteps):
    logged_admin.open_mission()
    assert logged_admin.mission.is_visible("our_mission_title_text_view")
