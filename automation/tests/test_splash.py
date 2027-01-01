"""TC-SPL-02, TC-SPL-03 — экран Splash."""

from __future__ import annotations

import allure
import pytest

from steps.app_steps import AppSteps
from utils.assertions import assert_element_not_visible, assert_true

FEATURE = "Splash"


@allure.feature(FEATURE)
@allure.story("TC-SPL-02: переход на Main с сохранённым валидным токеном")
@allure.severity(allure.severity_level.NORMAL)
@allure.testcase("Cases.csv#TC-SPL-02")
def test_tc_spl_02_token_main(restarted_admin: AppSteps):
    restarted_admin.main.wait_until_loaded()
    assert_element_not_visible(restarted_admin.auth, restarted_admin.auth.LOGIN, timeout=2)
    restarted_admin.main.assert_screen()


@allure.feature(FEATURE)
@allure.story("TC-SPL-03: сохранённый токен без сети")
@allure.severity(allure.severity_level.NORMAL)
@allure.testcase("Cases.csv#TC-SPL-03")
@allure.issue("D-01", "Bug_report.csv#D-01")
@pytest.mark.defect
@pytest.mark.xfail(
    reason="D-01: Splash бесконечно ждёт ответ userInfo при отсутствии сети",
    strict=True,
)
def test_tc_spl_03_token_offline(offline_restarted_admin: AppSteps):
    offline_restarted_admin.splash.wait_exit_to_auth_or_error(timeout=5)
    assert_true(
        offline_restarted_admin.splash.is_auth_or_error_displayed(),
        "Не отобразился ни экран Authorization, ни диалог ошибки",
    )
