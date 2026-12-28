"""TC-AUTH-02/03/04/05/07 — авторизация."""

from __future__ import annotations

import allure
import pytest

from config import ADMIN_LOGIN, ADMIN_PASSWORD, TOAST_EMPTY_FIELDS, TOAST_GENERIC_ERROR, TOAST_NO_INTERNET
from core.driver import set_airplane_mode
from pages.auth_page import LOGIN as AUTH_LOGIN
from steps.app_steps import AppSteps

FEATURE = "Авторизация"


@allure.feature(FEATURE)
@allure.story("TC-AUTH-02: успешная авторизация")
@allure.severity(allure.severity_level.CRITICAL)
@allure.testcase("Cases.csv#TC-AUTH-02")
@pytest.mark.smoke
def test_tc_auth_02_success_login(steps: AppSteps, admin_token: str):
    steps.login(ADMIN_LOGIN, ADMIN_PASSWORD, admin_token)
    steps.main.assert_screen()
    assert not steps.auth.is_visible(AUTH_LOGIN, timeout=2)


@allure.feature(FEATURE)
@allure.story("TC-AUTH-03: пустые поля и пробелы")
@allure.severity(allure.severity_level.NORMAL)
@allure.testcase("Cases.csv#TC-AUTH-03")
@pytest.mark.parametrize(
    ("login", "password"),
    [("", ""), ("   ", "   "), (ADMIN_LOGIN, ""), ("", ADMIN_PASSWORD)],
    ids=["both-empty", "spaces", "no-password", "no-login"],
)
def test_tc_auth_03_empty_fields(steps: AppSteps, login: str, password: str):
    steps.splash.wait_until_gone()
    steps.auth.fill(login, password).submit()
    steps.auth.toast(TOAST_EMPTY_FIELDS)
    steps.auth.assert_screen_visible()


@allure.feature(FEATURE)
@allure.story("TC-AUTH-04: неверный логин или пароль")
@allure.severity(allure.severity_level.NORMAL)
@allure.testcase("Cases.csv#TC-AUTH-04")
@pytest.mark.parametrize(
    ("login", "password"),
    [(ADMIN_LOGIN, "wrong_pass_123"), ("unknown_user", ADMIN_PASSWORD)],
    ids=["wrong-password", "unknown-user"],
)
def test_tc_auth_04_wrong_credentials(steps: AppSteps, login: str, password: str):
    steps.splash.wait_until_gone()
    steps.auth.fill(login, password).submit()
    steps.auth.toast(TOAST_GENERIC_ERROR)
    assert steps.auth.login_value() == login
    steps.auth.assert_screen_visible()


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
def test_tc_auth_05_no_network(steps: AppSteps):
    set_airplane_mode(steps.driver, True)
    steps.splash.wait_until_gone()
    steps.auth.fill(ADMIN_LOGIN, ADMIN_PASSWORD).submit()
    steps.auth.toast(TOAST_NO_INTERNET)
    steps.auth.assert_screen_visible()


@allure.feature(FEATURE)
@allure.story("TC-AUTH-07: обрезка пробелов в логине и пароле")
@allure.severity(allure.severity_level.MINOR)
@allure.testcase("Cases.csv#TC-AUTH-07")
def test_tc_auth_07_trim_spaces(steps: AppSteps, admin_token: str):
    steps.set_token(admin_token)
    steps.splash.wait_until_gone()
    steps.auth.fill(f"  {ADMIN_LOGIN}  ", f"  {ADMIN_PASSWORD}  ").submit()
    steps.main.assert_screen()
    assert steps.api.user_info(admin_token)["id"] is not None
