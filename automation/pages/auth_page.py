"""Экран авторизации (fragment_auth.xml)."""

from __future__ import annotations

import allure

from core.helpers import by_id
from core.waits import WAIT_TIMEOUT, text_present, visible
from pages.base_page import BasePage

LOGIN = "login_edit_text"
PASSWORD = "password_edit_text"
SIGN_IN = "enter_button"
SIGN_IN_PROGRESS = "enter_button_progress"


class AuthPage(BasePage):
    LOGIN = LOGIN
    PASSWORD = PASSWORD
    SIGN_IN = SIGN_IN

    @allure.step("Ожидать экран Authorization")
    def wait_for_screen(self, timeout: float = WAIT_TIMEOUT):
        return text_present(self.driver, "Authorization", timeout)

    @allure.step('Заполнить поля Login="{login}", Password="*"')
    def fill(self, login: str, password: str):
        self.type_text(LOGIN, login)
        self.type_text(PASSWORD, password)
        return self

    @allure.step("Нажать SIGN IN")
    def submit(self):
        self.click(SIGN_IN)
        return self

    @allure.step("Авторизоваться: login={login}")
    def login(self, login: str, password: str):
        self.wait_for_screen()
        self.fill(login, password)
        self.submit()
        return self

    @allure.step("Получить текущее значение поля Login")
    def login_value(self) -> str:
        return self.text_of(LOGIN)

    @allure.step("Проверить отображение экрана Authorization")
    def assert_screen_visible(self, timeout: float = WAIT_TIMEOUT) -> None:
        visible(self.driver, by_id(SIGN_IN), timeout)
        text_present(self.driver, "Authorization", timeout)
