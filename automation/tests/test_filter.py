"""TC-FLT-03/09/13/14 — фильтр новостей."""

from __future__ import annotations

import allure
import pytest

from config import DIALOG_WRONG_PERIOD
from core.helpers import by_id
from core.waits import clickable
from steps.app_steps import AppSteps
from steps.data_setup import setup_eight_categories, setup_period_news, setup_standard_news

FEATURE = "Фильтр новостей"


@allure.feature(FEATURE)
@allure.story("TC-FLT-03: выбор категории из дропдауна и фильтрация")
@allure.severity(allure.severity_level.NORMAL)
@allure.testcase("Cases.csv#TC-FLT-03")
@pytest.mark.skip(reason="Ручной регресс: список зависит от общего стенда (см. Result.md)")
def test_tc_flt_03_category(logged_admin: AppSteps):
    by_category = setup_eight_categories(logged_admin)
    logged_admin.open_news()
    filter_page = logged_admin.filter
    logged_admin.news.open_filter()
    filter_page.assert_screen()

    filter_page.select_category("Объявление")
    assert filter_page.category_value() == "Объявление"
    filter_page.apply()
    logged_admin.news.assert_screen()

    displayed = logged_admin.news.titles()
    assert by_category["Объявление"] in displayed
    for category, title in by_category.items():
        if category != "Объявление":
            assert title not in displayed, f"После фильтра осталась новость категории {category}"


@allure.feature(FEATURE)
@allure.story("TC-FLT-09: дата начала позже даты окончания")
@allure.severity(allure.severity_level.NORMAL)
@allure.testcase("Cases.csv#TC-FLT-09")
@allure.issue("D-04", "Bug_report.csv#D-04")
@pytest.mark.defect
@pytest.mark.xfail(reason="D-04: обратный период не валидируется, фильтр применяется и список пустеет", strict=True)
def test_tc_flt_09_reversed_period(logged_admin: AppSteps):
    setup_period_news(logged_admin)
    logged_admin.open_news()
    before = logged_admin.news.titles()
    logged_admin.news.open_filter()
    logged_admin.filter.set_date_start(2026, 12, 12)
    logged_admin.filter.set_date_end(2026, 12, 10)
    logged_admin.filter.apply()
    logged_admin.filter.dialog_text(DIALOG_WRONG_PERIOD)
    logged_admin.filter.dialog_ok()
    assert logged_admin.news.titles() == before, "Список новостей изменился после невалидного периода"


@allure.feature(FEATURE)
@allure.story("TC-FLT-13: сняты оба чекбокса статуса")
@allure.severity(allure.severity_level.MINOR)
@allure.testcase("Cases.csv#TC-FLT-13")
@allure.issue("D-06", "Bug_report.csv#D-06")
@pytest.mark.defect
@pytest.mark.xfail(reason="D-06: при снятых обоих чекбоксах отображаются все новости", strict=True)
def test_tc_flt_13_no_status_checkboxes(logged_admin: AppSteps):
    titles = setup_standard_news(logged_admin)
    logged_admin.open_news()
    logged_admin.open_control_panel()
    logged_admin.open_filter_from_control_panel()

    logged_admin.filter.set_status_checkboxes(False, False)
    assert logged_admin.filter.checkboxes_checked() == (False, False)
    logged_admin.filter.apply()

    displayed = logged_admin.cp.titles()
    shown_own = [t for t in titles.values() if t in displayed]
    assert not shown_own, f"При снятых чекбоксах показаны новости: {shown_own}"
    assert logged_admin.cp.is_visible("control_panel_empty_news_list_text_view") or logged_admin.driver.find_elements(
        "id", "android:id/message"
    )


@allure.feature(FEATURE)
@allure.story("TC-FLT-14: повторное открытие фильтра после FILTER")
@allure.severity(allure.severity_level.NORMAL)
@allure.testcase("Cases.csv#TC-FLT-14")
@allure.issue("D-05", "Bug_report.csv#D-05")
@pytest.mark.defect
@pytest.mark.xfail(reason="D-05: форма фильтра не сохраняет выбранные значения и нет индикации активного фильтра", strict=True)
def test_tc_flt_14_filter_context_saved(logged_admin: AppSteps):
    setup_eight_categories(logged_admin)
    setup_period_news(logged_admin)
    logged_admin.open_news()
    logged_admin.news.open_filter()
    logged_admin.filter.select_category("Объявление")
    logged_admin.filter.set_date_start(2026, 12, 10)
    logged_admin.filter.set_date_end(2026, 12, 12)
    logged_admin.filter.apply()
    logged_admin.news.assert_screen()

    with allure.step("Повторно открыть фильтр и проверить сохранение контекста"):
        clickable(logged_admin.driver, by_id("news_filter_button")).click()
        logged_admin.filter.assert_screen()
        assert logged_admin.filter.category_value() == "Объявление", "Категория фильтра не сохранилась"
        assert logged_admin.filter.text_of("filter_news_date_start_edit_text") == "10.12.2026"
        assert logged_admin.filter.text_of("filter_news_date_end_edit_text") == "12.12.2026"
