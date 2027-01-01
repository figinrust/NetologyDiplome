"""TC-NEWS-01/03/06 — экран News."""

from __future__ import annotations

import allure
import pytest

from config import TOAST_GENERIC_ERROR
from steps.app_steps import AppSteps
from utils.assertions import (
    assert_cards_have_children,
    assert_dates_dd_mm_yyyy,
    assert_elements_not_visible,
    assert_elements_visible,
    assert_equal,
    assert_none_in,
    assert_not_empty,
)

FEATURE = "News"


@allure.feature(FEATURE)
@allure.story("TC-NEWS-01: отображение экрана и состав списка (4 новости)")
@allure.severity(allure.severity_level.CRITICAL)
@allure.testcase("Cases.csv#TC-NEWS-01")
@pytest.mark.smoke
@pytest.mark.skip(reason="Ручной регресс: список зависит от общего стенда (см. Result.md)")
def test_tc_news_01_list(news_with_standard_data: tuple[AppSteps, dict[str, str]]):
    steps, titles = news_with_standard_data
    steps.news.assert_screen()

    assert_elements_visible(steps.news, steps.news.TOOLBAR_BUTTONS)
    assert_elements_not_visible(steps.news, (steps.news.ALL_NEWS, steps.news.EXPAND), timeout=2)

    displayed = steps.news.titles()
    own = [t for t in displayed if t in titles.values()]
    expected = [titles[k] for k in ("today", "yesterday", "2d", "3d")]
    assert_equal(own, expected, f"Ожидался порядок {expected}, получено {own}")
    assert_none_in((titles["inactive"], titles["future"]), displayed)

    assert_cards_have_children(steps.news.cards(), steps.news.CARD_REQUIRED_CHILDREN)
    assert_dates_dd_mm_yyyy(steps.news.dates())

    steps.news.scroll_down_and_up()
    assert_equal(steps.news.own_titles_order(titles), expected)


@allure.feature(FEATURE)
@allure.story("TC-NEWS-03: сортировка по дате публикации")
@allure.severity(allure.severity_level.NORMAL)
@allure.testcase("Cases.csv#TC-NEWS-03")
@pytest.mark.skip(reason="Ручной регресс: список зависит от общего стенда (см. Result.md)")
def test_tc_news_03_sort(news_with_standard_data: tuple[AppSteps, dict[str, str]]):
    steps, titles = news_with_standard_data
    initial = [titles[k] for k in ("today", "yesterday", "2d", "3d")]
    assert_equal(steps.news.own_titles_order(titles), initial)

    steps.news.sort()
    assert_equal(steps.news.own_titles_order(titles), list(reversed(initial)))

    steps.news.sort()
    assert_equal(steps.news.own_titles_order(titles), initial)


@allure.feature(FEATURE)
@allure.story("TC-NEWS-06: ошибка загрузки при pull-to-refresh")
@allure.severity(allure.severity_level.NORMAL)
@allure.testcase("Cases.csv#TC-NEWS-06")
@allure.issue("D-02", "Bug_report.csv#D-02")
@pytest.mark.defect
@pytest.mark.xfail(
    reason="D-02: индикатор pull-to-refresh не скрывается после ошибки загрузки",
    strict=True,
)
def test_tc_news_06_refresh_error(news_with_standard_data: tuple[AppSteps, dict[str, str]]):
    steps, _ = news_with_standard_data
    assert_not_empty(steps.news.titles(), "Список новостей на экране News пуст до отключения сети")

    steps.set_offline(True)
    steps.news.pull_to_refresh()
    steps.news.dialog_text(TOAST_GENERIC_ERROR)
    steps.news.dialog_ok()

    steps.news.wait_refresh_finished()
    assert_not_empty(steps.news.titles(), "Список новостей исчез после ошибки обновления")
