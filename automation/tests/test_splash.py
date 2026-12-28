"""TC-SPL-02, TC-SPL-03 — экран Splash."""

from __future__ import annotations

import allure
import pytest
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support.ui import WebDriverWait

from config import APP_PACKAGE
from core.driver import restart_app, set_airplane_mode
from core.helpers import by_id
from core.waits import visible
from pages.auth_page import LOGIN as AUTH_LOGIN
from pages.main_page import SWIPE_REFRESH as MAIN_REFRESH
from steps.app_steps import AppSteps

FEATURE = "Splash"


@allure.feature(FEATURE)
@allure.story("TC-SPL-02: переход на Main с сохранённым валидным токеном")
@allure.severity(allure.severity_level.NORMAL)
@allure.testcase("Cases.csv#TC-SPL-02")
def test_tc_spl_02_token_main(restarted_admin: AppSteps):
    with allure.step("Ожидать перехода на Main после перезапуска"):
        visible(restarted_admin.driver, by_id(MAIN_REFRESH))
    with allure.step("Проверить отсутствие экрана Authorization"):
        assert not restarted_admin.auth.is_visible(AUTH_LOGIN, timeout=2)
    restarted_admin.main.assert_screen()


@allure.feature(FEATURE)
@allure.story("TC-SPL-03: сохранённый токен без сети")
@allure.severity(allure.severity_level.NORMAL)
@allure.testcase("Cases.csv#TC-SPL-03")
@allure.issue("D-01", "Bug_report.csv#D-01")
@pytest.mark.defect
@pytest.mark.xfail(reason="D-01: Splash бесконечно ждёт ответ userInfo при отсутствии сети", strict=True)
def test_tc_spl_03_token_offline(logged_admin: AppSteps):
    drv = logged_admin.driver
    set_airplane_mode(drv, True)
    restart_app(drv)
    with allure.step("В течение 5 с приложение должно уйти со Splash (на Authorization или ошибку)"):
        try:
            WebDriverWait(drv, 5).until(
                lambda d: d.find_elements("id", f"{APP_PACKAGE}:id/{AUTH_LOGIN}")
                or d.find_elements("id", "android:id/message")
            )
        except TimeoutException as exc:
            raise AssertionError("Приложение зависло на Splash (D-01)") from exc
    assert logged_admin.auth.is_visible(AUTH_LOGIN) or drv.find_elements("id", "android:id/message")
