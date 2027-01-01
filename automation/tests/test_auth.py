"""TC-AUTH-02/03/04/05/07 — авторизация."""

from __future__ import annotations

import allure
import pytest

from config import ADMIN_LOGIN, ADMIN_PASSWORD, TOAST_EMPTY_FIELDS, TOAST_GENERIC_ERROR, TOAST_NO_INTERNET
from steps.app_steps import AppSteps
from utils.assertions import assert_element_not_visible, assert_equal, assert_not_none

FEATURE = "Авторизация"


@allure.feature(FEATURE)
@allure.story("TC-AUTH-02: успешная авторизация")
@allure.severity(allure.severity_level.CRITICAL)
@allure.testcase("Cases.csv#TC-AUTH-02")
@pytest.mark.smoke
def test_tc_auth_02_success_login(steps: AppSteps, admin_token: str):
    steps.login(ADMIN_LOGIN, ADMIN_PASSWORD, admin_token)
    steps.main.assert_screen()
    assert_element_not_visible(steps.auth, steps.auth.LOGIN, timeout=2)


@allure.feature(FEATURE)
@allure.story("TC-AUTH-03: пустые поля и пробелы")
@allure.severity(allure.severity_level.NORMAL)
@allure.testcase("Cases.csv#TC-AUTH-03")
@pytest.mark.parametrize(
    ("login", "password"),
    [("", ""), ("   ", "   "), (ADMIN_LOGIN, ""), ("", ADMIN_PASSWORD)],
    ids=["both-empty", "spaces", "no-password", "no-login"],
)
def test_tc_auth_03_empty_fields(auth_screen: AppSteps, login: str, password: str):
    auth_screen.auth.fill(login, password).submit()
    auth_screen.auth.toast(TOAST_EMPTY_FIELDS)
    auth_screen.auth.assert_screen_visible()


@allure.feature(FEATURE)
@allure.story("TC-AUTH-04: неверный логин или пароль")
@allure.severity(allure.severity_level.NORMAL)
@allure.testcase("Cases.csv#TC-AUTH-04")
@pytest.mark.parametrize(
    ("login", "password"),
    [(ADMIN_LOGIN, "wrong_pass_123"), ("unknown_user", ADMIN_PASSWORD)],
    ids=["wrong-password", "unknown-user"],
)
def test_tc_auth_04_wrong_credentials(auth_screen: AppSteps, login: str, password: str):
    auth_screen.auth.fill(login, password).submit()
    auth_screen.auth.toast(TOAST_GENERIC_ERROR)
    assert_equal(auth_screen.auth.login_value(), login, "Поле Login не сохранило введённое значение")
    auth_screen.auth.assert_screen_visible()


@allure.feature(FEATURE)
@allure.story("TC-AUTH-05: нет сети при входе")
@allure.severity(allure.severity_level.NORMAL)
@allure.testcase("Cases.csv#TC-AUTH-05")
@allure.issue("D-08", "Bug_report.csv#D-08")
@pytest.mark.defect
@pytest.mark.xfail(
    reason="D-08: при офлайне показывается общий тост 'Something went wrong. Try again later.'",
    strict=True,
)
def test_tc_auth_05_no_network(auth_screen: AppSteps):
    auth_screen.set_offline(True)
    auth_screen.auth.fill(ADMIN_LOGIN, ADMIN_PASSWORD).submit()
    auth_screen.auth.toast(TOAST_NO_INTERNET)
    auth_screen.auth.assert_screen_visible()


@allure.feature(FEATURE)
@allure.story("TC-AUTH-07: обрезка пробелов в логине и пароле")
@allure.severity(allure.severity_level.MINOR)
@allure.testcase("Cases.csv#TC-AUTH-07")
def test_tc_auth_07_trim_spaces(auth_screen: AppSteps, admin_token: str):
    auth_screen.set_token(admin_token)
    auth_screen.auth.fill(f"  {ADMIN_LOGIN}  ", f"  {ADMIN_PASSWORD}  ").submit()
    auth_screen.main.assert_screen()
    assert_not_none(
        auth_screen.api.user_info(admin_token).get("id"),
        "В ответе userInfo отсутствует идентификатор пользователя",
    )
