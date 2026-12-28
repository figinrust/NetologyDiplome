"""TC-CP-01, TC-CP-09 — Control panel."""

from __future__ import annotations

import allure
import pytest

from api.client import to_epoch
from core.helpers import pull_to_refresh, swipe_down, swipe_up
from steps.app_steps import AppSteps
from steps.data_setup import setup_standard_news

FEATURE = "Control panel"


@allure.feature(FEATURE)
@allure.story("TC-CP-01: открытие и отображение всех 6 новостей")
@allure.severity(allure.severity_level.CRITICAL)
@allure.testcase("Cases.csv#TC-CP-01")
@pytest.mark.smoke
@pytest.mark.skip(reason="Ручной регресс: список зависит от общего стенда (см. Result.md)")
def test_tc_cp_01_open(logged_admin: AppSteps):
    titles = setup_standard_news(logged_admin)
    logged_admin.open_news().open_control_panel()
    logged_admin.cp.assert_screen()

    for item in (logged_admin.bar.MAIN_MENU, logged_admin.bar.TRADEMARK,
                 logged_admin.bar.OUR_MISSION, logged_admin.bar.PROFILE,
                 "news_sort_button", "news_filter_button", "add_news_image_view"):
        assert logged_admin.cp.is_visible(item), f"Элемент {item} не виден"

    displayed = logged_admin.cp.titles()
    for title in titles.values():
        assert title in displayed, f"Новость «{title}» отсутствует в Control panel"
    assert logged_admin.cp.status_of(titles["today"]).upper() == "ACTIVE"
    assert logged_admin.cp.status_of(titles["inactive"]).upper() == "NOT ACTIVE"

    with allure.step("Прокрутить список вниз и вверх"):
        swipe_up(logged_admin.driver)
        swipe_down(logged_admin.driver)
    assert all(t in logged_admin.cp.titles() for t in titles.values())


@allure.feature(FEATURE)
@allure.story("TC-CP-09: подтверждение удаления новости")
@allure.severity(allure.severity_level.NORMAL)
@allure.testcase("Cases.csv#TC-CP-09")
@pytest.mark.skip(reason="Ручной регресс: список зависит от общего стенда (см. Result.md)")
def test_tc_cp_09_delete(logged_admin: AppSteps):
    title = logged_admin.create_news_via_api(
        title="Новость для удаления [метка времени]",
        category="Объявление",
        publish_date=to_epoch(0, 10, 0),
    )["title"]
    logged_admin.open_news().open_control_panel()
    assert title in logged_admin.cp.titles()

    logged_admin.delete_news_via_ui(title)
    assert title not in logged_admin.cp.titles()

    with allure.step("Проверить отсутствие в News и Main"):
        logged_admin.bar.select_main_menu("News")
        pull_to_refresh(logged_admin.driver, "news_list_swipe_refresh")
        assert title not in logged_admin.news.titles()
        logged_admin.bar.select_main_menu("Main")
        pull_to_refresh(logged_admin.driver, "main_swipe_refresh")
        assert title not in logged_admin.main.titles()

    with allure.step("Проверить отсутствие в GET /news"):
        assert logged_admin.api.find_news(logged_admin.token, title) == []
