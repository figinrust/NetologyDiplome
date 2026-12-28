"""TC-EDIT-05/07/08/12 — создание и редактирование новости."""

from __future__ import annotations

import allure
import pytest

from api.client import to_epoch
from core.helpers import pull_to_refresh, unique_title
from core.waits import text_present
from steps.app_steps import AppSteps

FEATURE = "Создание / редактирование новости"


@allure.feature(FEATURE)
@allure.story("TC-EDIT-05: успешное создание новости")
@allure.severity(allure.severity_level.CRITICAL)
@allure.testcase("Cases.csv#TC-EDIT-05")
@pytest.mark.smoke
@pytest.mark.skip(reason="Ручной регресс: список зависит от общего стенда (см. Result.md)")
def test_tc_edit_05_create(logged_admin: AppSteps):
    logged_admin.open_news().open_control_panel()
    title = unique_title("Созданная новость")
    logged_admin.create_news_via_ui(title=title, category="Объявление")

    assert title in logged_admin.cp.titles()
    assert logged_admin.cp.status_of(title).upper() == "ACTIVE"
    assert logged_admin.cp.author_of(title) == "Иванов И.И."

    with allure.step("Проверить отображение в News и Main"):
        logged_admin.bar.select_main_menu("News")
        pull_to_refresh(logged_admin.driver, "news_list_swipe_refresh")
        assert title in logged_admin.news.titles()
        logged_admin.bar.select_main_menu("Main")
        pull_to_refresh(logged_admin.driver, "main_swipe_refresh")
        assert title in logged_admin.main.titles()


@allure.feature(FEATURE)
@allure.story("TC-EDIT-12: редактирование новости (Control panel, News, Main)")
@allure.severity(allure.severity_level.NORMAL)
@allure.testcase("Cases.csv#TC-EDIT-12")
@pytest.mark.skip(reason="Ручной регресс: список зависит от общего стенда (см. Result.md)")
def test_tc_edit_12_edit(logged_admin: AppSteps):
    old_title = logged_admin.create_news_via_api(
        title="Новость для редактирования [метка времени]",
        category="Объявление",
        description="Описание новости в текущий день",
        publish_date=to_epoch(0, 10, 0),
    )["title"]
    new_title = unique_title("Отредактированная новость")
    logged_admin.track(new_title)
    new_description = "Новое описание новости"

    logged_admin.open_news().open_control_panel()
    logged_admin.cp.edit_news(old_title)
    logged_admin.edit.assert_editing()
    logged_admin.edit.select_category("Зарплата").set_title(new_title).set_description(new_description).save()

    text_present(logged_admin.driver, "Control panel")
    assert new_title in logged_admin.cp.titles(), "Новый заголовок не появился в Control panel"

    with allure.step("Проверить изменения в News и Main"):
        logged_admin.bar.select_main_menu("News")
        pull_to_refresh(logged_admin.driver, "news_list_swipe_refresh")
        assert new_title in logged_admin.news.titles()
        logged_admin.news.expand_card(new_title)
        assert new_description in logged_admin.news.descriptions()

        logged_admin.bar.select_main_menu("Main")
        pull_to_refresh(logged_admin.driver, "main_swipe_refresh")
        assert new_title in logged_admin.main.titles()


@allure.feature(FEATURE)
@allure.story("TC-EDIT-07: двойное нажатие SAVE")
@allure.severity(allure.severity_level.NORMAL)
@allure.testcase("Cases.csv#TC-EDIT-07")
@allure.issue("D-07", "Bug_report.csv#D-07")
@pytest.mark.defect
@pytest.mark.xfail(reason="D-07: двойное нажатие SAVE отправляет два POST /news", strict=True)
def test_tc_edit_07_double_save(logged_admin: AppSteps):
    logged_admin.open_news().open_control_panel()
    title = unique_title("Новость для проверки двойного нажатия SAVE")
    logged_admin.track(title)

    logged_admin.cp.add_news()
    logged_admin.edit.assert_creating()
    logged_admin.edit.select_category("Объявление").set_title(title).set_description("Описание")
    logged_admin.edit.double_save()

    text_present(logged_admin.driver, "Control panel")
    created = logged_admin.wait_for_api_news(title)
    assert len(created) == 1, f"Ожидался ровно один POST /news, на сервере создано объектов: {len(created)}"
    assert logged_admin.cp.titles().count(title) == 1


@allure.feature(FEATURE)
@allure.story("TC-EDIT-08: CANCEL и диалог подтверждения выхода")
@allure.severity(allure.severity_level.NORMAL)
@allure.testcase("Cases.csv#TC-EDIT-08")
@allure.issue("D-03", "Bug_report.csv#D-03")
@pytest.mark.defect
@pytest.mark.xfail(reason="D-03: в EN-локали текст диалога содержит 'log out'", strict=True)
def test_tc_edit_08_cancel_dialog(logged_admin: AppSteps):
    logged_admin.open_news().open_control_panel()
    title = logged_admin.track(unique_title("Отменяемая новость"))

    logged_admin.cp.add_news()
    logged_admin.edit.assert_creating().set_title(title)

    with allure.step("Нажать CANCEL и проверить текст диалога"):
        logged_admin.edit.cancel()
        message = logged_admin.edit.dialog_message()
        assert "changes won't be saved" in message, f"Неожиданный текст диалога: {message}"
        assert "log out" not in message.lower(), f"В диалоге есть 'log out' (D-03): {message}"

    with allure.step("Нажать Cancel — форма остаётся с введёнными данными"):
        logged_admin.edit.dialog_cancel()
        assert logged_admin.edit.text_of(logged_admin.edit.TITLE) == title

    with allure.step("Нажать CANCEL → OK — возврат без сохранения"):
        logged_admin.edit.cancel()
        logged_admin.edit.dialog_ok()
        text_present(logged_admin.driver, "Control panel")
        assert title not in logged_admin.cp.titles()
