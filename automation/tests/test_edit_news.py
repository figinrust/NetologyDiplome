"""TC-EDIT-05/07/08/12 — создание и редактирование новости."""

from __future__ import annotations

import allure
import pytest

from core.helpers import unique_title
from steps.app_steps import AppSteps
from utils.assertions import (
    assert_equal,
    assert_in,
    assert_not_in,
    assert_status_equals,
    assert_text_contains,
    assert_text_not_contains,
)

FEATURE = "Создание / редактирование новости"


@allure.feature(FEATURE)
@allure.story("TC-EDIT-05: успешное создание новости")
@allure.severity(allure.severity_level.CRITICAL)
@allure.testcase("Cases.csv#TC-EDIT-05")
@pytest.mark.smoke
@pytest.mark.skip(reason="Ручной регресс: список зависит от общего стенда (см. Result.md)")
def test_tc_edit_05_create(control_panel_screen: AppSteps):
    title = unique_title("Созданная новость")
    control_panel_screen.create_news_via_ui(title=title, category="Объявление")

    assert_in(title, control_panel_screen.cp.titles())
    assert_status_equals(control_panel_screen.cp.status_of(title), "ACTIVE")
    assert_equal(control_panel_screen.cp.author_of(title), "Иванов И.И.")

    control_panel_screen.verify_news_present_in_news_and_main(title)


@allure.feature(FEATURE)
@allure.story("TC-EDIT-12: редактирование новости (Control panel, News, Main)")
@allure.severity(allure.severity_level.NORMAL)
@allure.testcase("Cases.csv#TC-EDIT-12")
@pytest.mark.skip(reason="Ручной регресс: список зависит от общего стенда (см. Result.md)")
def test_tc_edit_12_edit(control_panel_with_news: tuple[AppSteps, str]):
    steps, old_title = control_panel_with_news
    new_title = unique_title("Отредактированная новость")
    new_description = "Новое описание новости"

    steps.edit_news_via_ui(
        old_title=old_title,
        new_title=new_title,
        category="Зарплата",
        description=new_description,
    )
    assert_in(new_title, steps.cp.titles(), "Новый заголовок не появился в Control panel")

    steps.verify_edited_news_in_news_and_main(new_title, new_description)


@allure.feature(FEATURE)
@allure.story("TC-EDIT-07: двойное нажатие SAVE")
@allure.severity(allure.severity_level.NORMAL)
@allure.testcase("Cases.csv#TC-EDIT-07")
@allure.issue("D-07", "Bug_report.csv#D-07")
@pytest.mark.defect
@pytest.mark.xfail(reason="D-07: двойное нажатие SAVE отправляет два POST /news", strict=True)
def test_tc_edit_07_double_save(control_panel_screen: AppSteps):
    title = unique_title("Новость для проверки двойного нажатия SAVE")
    control_panel_screen.create_news_with_double_save(title=title, category="Объявление")

    created = control_panel_screen.wait_for_api_news(title)
    assert_equal(
        len(created),
        1,
        f"Ожидался ровно один POST /news, на сервере создано объектов: {len(created)}",
    )
    assert_equal(control_panel_screen.cp.titles().count(title), 1)


@allure.feature(FEATURE)
@allure.story("TC-EDIT-08: CANCEL и диалог подтверждения выхода")
@allure.severity(allure.severity_level.NORMAL)
@allure.testcase("Cases.csv#TC-EDIT-08")
@allure.issue("D-03", "Bug_report.csv#D-03")
@pytest.mark.defect
@pytest.mark.xfail(reason="D-03: в EN-локали текст диалога содержит 'log out'", strict=True)
def test_tc_edit_08_cancel_dialog(control_panel_screen: AppSteps):
    title = unique_title("Отменяемая новость")
    control_panel_screen.start_creating_news_with_title(title)

    message = control_panel_screen.cancel_form_and_get_dialog_text()
    assert_text_contains(message, "changes won't be saved", f"Неожиданный текст диалога: {message}")
    assert_text_not_contains(message, "log out", message=f"В диалоге есть 'log out' (D-03): {message}")

    control_panel_screen.dismiss_cancel_dialog()
    assert_equal(control_panel_screen.edit.title_value(), title)

    control_panel_screen.confirm_cancel_and_return_to_control_panel()
    assert_not_in(title, control_panel_screen.cp.titles())
