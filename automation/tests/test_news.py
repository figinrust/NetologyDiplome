"""TC-NEWS-01/03/06 — экран News."""

from __future__ import annotations

import re

import allure
import pytest
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support.ui import WebDriverWait

from config import APP_PACKAGE, TOAST_GENERIC_ERROR
from core.driver import set_airplane_mode
from core.helpers import pull_to_refresh, swipe_down, swipe_up
from steps.app_steps import AppSteps
from steps.data_setup import setup_standard_news

FEATURE = "News"


def _own_order(page, titles: dict[str, str]) -> list[str]:
    return [t for t in page.titles() if t in titles.values()]


@allure.feature(FEATURE)
@allure.story("TC-NEWS-01: отображение экрана и состав списка (4 новости)")
@allure.severity(allure.severity_level.CRITICAL)
@allure.testcase("Cases.csv#TC-NEWS-01")
@pytest.mark.smoke
@pytest.mark.skip(reason="Ручной регресс: список зависит от общего стенда (см. Result.md)")
def test_tc_news_01_list(logged_admin: AppSteps):
    titles = setup_standard_news(logged_admin)
    logged_admin.open_news()
    pull_to_refresh(logged_admin.driver, "news_list_swipe_refresh")
    logged_admin.news.assert_screen()

    for item in (logged_admin.news.SORT, logged_admin.news.FILTER, logged_admin.news.EDIT):
        assert logged_admin.news.is_visible(item), f"Кнопка {item} не видна"
    assert not logged_admin.news.is_visible("all_news_text_view", timeout=2)
    assert not logged_admin.news.is_visible("expand_material_button", timeout=2)

    displayed = logged_admin.news.titles()
    own = [t for t in displayed if t in titles.values()]
    expected = [titles[k] for k in ("today", "yesterday", "2d", "3d")]
    assert own == expected, f"Ожидался порядок {expected}, получено {own}"
    assert titles["inactive"] not in displayed
    assert titles["future"] not in displayed

    for card in logged_admin.news.cards():
        assert card.find_element("id", f"{APP_PACKAGE}:id/category_icon_image_view")
        assert card.find_element("id", f"{APP_PACKAGE}:id/news_item_date_text_view")
        assert card.find_element("id", f"{APP_PACKAGE}:id/news_item_expand_image_view")
    assert all(re.fullmatch(r"\d{2}\.\d{2}\.\d{4}", d) for d in logged_admin.news.dates() if d)

    with allure.step("Прокрутить список вниз и вверх"):
        swipe_up(logged_admin.driver)
        swipe_down(logged_admin.driver)
    assert _own_order(logged_admin.news, titles) == expected


@allure.feature(FEATURE)
@allure.story("TC-NEWS-03: сортировка по дате публикации")
@allure.severity(allure.severity_level.NORMAL)
@allure.testcase("Cases.csv#TC-NEWS-03")
@pytest.mark.skip(reason="Ручной регресс: список зависит от общего стенда (см. Result.md)")
def test_tc_news_03_sort(logged_admin: AppSteps):
    titles = setup_standard_news(logged_admin)
    logged_admin.open_news()
    pull_to_refresh(logged_admin.driver, "news_list_swipe_refresh")
    initial = [titles[k] for k in ("today", "yesterday", "2d", "3d")]
    assert _own_order(logged_admin.news, titles) == initial

    with allure.step("Нажать кнопку сортировки — порядок меняется на обратный"):
        logged_admin.news.sort()
        assert _own_order(logged_admin.news, titles) == list(reversed(initial))

    with allure.step("Нажать кнопку сортировки повторно — исходный порядок"):
        logged_admin.news.sort()
        assert _own_order(logged_admin.news, titles) == initial


@allure.feature(FEATURE)
@allure.story("TC-NEWS-06: ошибка загрузки при pull-to-refresh")
@allure.severity(allure.severity_level.NORMAL)
@allure.testcase("Cases.csv#TC-NEWS-06")
@allure.issue("D-02", "Bug_report.csv#D-02")
@pytest.mark.defect
@pytest.mark.xfail(reason="D-02: индикатор pull-to-refresh не скрывается после ошибки загрузки", strict=True)
def test_tc_news_06_refresh_error(logged_admin: AppSteps):
    setup_standard_news(logged_admin)
    logged_admin.open_news()
    pull_to_refresh(logged_admin.driver, "news_list_swipe_refresh")
    assert logged_admin.news.titles()

    set_airplane_mode(logged_admin.driver, True)
    with allure.step("Потянуть список вниз без сети"):
        logged_admin.news.pull_to_refresh()
    logged_admin.news.dialog_text(TOAST_GENERIC_ERROR)
    with allure.step('Нажать "OK"'):
        logged_admin.news.dialog_ok()
    with allure.step("Индикатор обновления скрыт, список отображается"):
        try:
            WebDriverWait(logged_admin.driver, 5).until(
                lambda d: not d.find_element(
                    "id", f"{APP_PACKAGE}:id/news_list_swipe_refresh"
                ).get_attribute("refreshing")
                if d.find_elements("id", f"{APP_PACKAGE}:id/news_list_swipe_refresh")
                else False
            )
        except TimeoutException as exc:
            raise AssertionError("Индикатор pull-to-refresh завис (D-02)") from exc
        assert logged_admin.news.titles()
