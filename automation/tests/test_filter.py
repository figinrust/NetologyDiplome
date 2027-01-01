"""TC-FLT-03/09/13/14 — фильтр новостей."""

from __future__ import annotations

import allure
import pytest

from config import DIALOG_WRONG_PERIOD
from steps.app_steps import AppSteps
from utils.assertions import (
    assert_empty,
    assert_equal,
    assert_in,
    assert_none_in,
    assert_true,
)

FEATURE = "Фильтр новостей"


@allure.feature(FEATURE)
@allure.story("TC-FLT-03: выбор категории из дропдауна и фильтрация")
@allure.severity(allure.severity_level.NORMAL)
@allure.testcase("Cases.csv#TC-FLT-03")
@pytest.mark.skip(reason="Ручной регресс: список зависит от общего стенда (см. Result.md)")
def test_tc_flt_03_category(filter_with_categories: tuple[AppSteps, dict[str, str]]):
    steps, by_category = filter_with_categories
    steps.filter.select_category("Объявление")
    assert_equal(steps.filter.category_value(), "Объявление")

    steps.filter.apply()
    steps.news.assert_screen()

    displayed = steps.news.titles()
    assert_in(by_category["Объявление"], displayed)
    other_titles = [title for category, title in by_category.items() if category != "Объявление"]
    assert_none_in(other_titles, displayed, "После фильтрации остались новости других категорий")


@allure.feature(FEATURE)
@allure.story("TC-FLT-09: дата начала позже даты окончания")
@allure.severity(allure.severity_level.NORMAL)
@allure.testcase("Cases.csv#TC-FLT-09")
@allure.issue("D-04", "Bug_report.csv#D-04")
@pytest.mark.defect
@pytest.mark.xfail(
    reason="D-04: обратный период не валидируется, фильтр применяется и список пустеет",
    strict=True,
)
def test_tc_flt_09_reversed_period(news_with_period_data: tuple[AppSteps, dict[str, str]]):
    steps, _ = news_with_period_data
    before = steps.news.titles()

    steps.open_filter_from_news()
    steps.filter.set_date_start(2026, 12, 12)
    steps.filter.set_date_end(2026, 12, 10)
    steps.filter.apply()

    steps.filter.dialog_text(DIALOG_WRONG_PERIOD)
    steps.filter.dialog_ok()
    assert_equal(steps.news.titles(), before, "Список новостей изменился после невалидного периода")


@allure.feature(FEATURE)
@allure.story("TC-FLT-13: сняты оба чекбокса статуса")
@allure.severity(allure.severity_level.MINOR)
@allure.testcase("Cases.csv#TC-FLT-13")
@allure.issue("D-06", "Bug_report.csv#D-06")
@pytest.mark.defect
@pytest.mark.xfail(reason="D-06: при снятых обоих чекбоксах отображаются все новости", strict=True)
def test_tc_flt_13_no_status_checkboxes(
    control_panel_with_standard_data: tuple[AppSteps, dict[str, str]],
):
    steps, titles = control_panel_with_standard_data
    steps.open_filter_from_control_panel()

    steps.filter.set_status_checkboxes(False, False)
    assert_equal(steps.filter.checkboxes_checked(), (False, False))
    steps.filter.apply()

    displayed = steps.cp.titles()
    shown_own = [t for t in titles.values() if t in displayed]
    assert_empty(shown_own, f"При снятых чекбоксах показаны новости: {shown_own}")
    assert_true(
        steps.cp.is_empty_state_or_dialog_visible(),
        "Ожидалось пустое состояние Control panel или предупреждающий диалог",
    )


@allure.feature(FEATURE)
@allure.story("TC-FLT-14: повторное открытие фильтра после FILTER")
@allure.severity(allure.severity_level.NORMAL)
@allure.testcase("Cases.csv#TC-FLT-14")
@allure.issue("D-05", "Bug_report.csv#D-05")
@pytest.mark.defect
@pytest.mark.xfail(
    reason="D-05: форма фильтра не сохраняет выбранные значения и нет индикации активного фильтра",
    strict=True,
)
def test_tc_flt_14_filter_context_saved(filter_with_categories_and_period: AppSteps):
    steps = filter_with_categories_and_period
    steps.filter.select_category("Объявление")
    steps.filter.set_date_start(2026, 12, 10)
    steps.filter.set_date_end(2026, 12, 12)
    steps.filter.apply()
    steps.news.assert_screen()

    steps.open_filter_from_news()
    assert_equal(steps.filter.category_value(), "Объявление", "Категория фильтра не сохранилась")
    assert_equal(steps.filter.date_start_value(), "10.12.2026", "Начальная дата фильтра не сохранилась")
    assert_equal(steps.filter.date_end_value(), "12.12.2026", "Конечная дата фильтра не сохранилась")
