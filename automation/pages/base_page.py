"""Базовый Page Object: общие операции с явными ожиданиями и шагами Allure."""

from __future__ import annotations

import allure
from appium.webdriver.webdriver import WebDriver
from selenium.common.exceptions import WebDriverException
from selenium.webdriver.remote.webelement import WebElement

from config import APP_PACKAGE
from core import waits
from core.helpers import by_id, swipe_down, swipe_up


class BasePage:
    def __init__(self, driver: WebDriver):
        self.driver = driver

    @allure.step("Найти видимый элемент «{resource_id}»")
    def el(self, resource_id: str, timeout: float | None = None) -> WebElement:
        return waits.visible(self.driver, by_id(resource_id), timeout)

    @allure.step("Найти все видимые элементы «{resource_id}»")
    def all(self, resource_id: str, timeout: float | None = None) -> list[WebElement]:
        return waits.all_visible(self.driver, by_id(resource_id), timeout)

    @allure.step("Нажать на элемент «{resource_id}»")
    def click(self, resource_id: str, timeout: float | None = None) -> None:
        waits.clickable(self.driver, by_id(resource_id), timeout).click()

    @allure.step("Ввести текст в поле «{resource_id}»")
    def type_text(self, resource_id: str, value: str, clear: bool = True) -> None:
        field = self.el(resource_id)
        if clear:
            field.clear()
        field.send_keys(value)

    @allure.step("Получить текст элемента «{resource_id}»")
    def text_of(self, resource_id: str) -> str:
        return self.el(resource_id).text

    @allure.step("Получить тексты элементов «{resource_id}»")
    def texts_of(self, resource_id: str) -> list[str]:
        return [e.text for e in self.all(resource_id)]

    @allure.step("Проверить видимость элемента «{resource_id}»")
    def is_visible(self, resource_id: str, timeout: float | None = None) -> bool:
        try:
            self.el(resource_id, timeout)
            return True
        except Exception:
            return False

    @allure.step("Проверить скрытие элемента «{resource_id}»")
    def is_gone(self, resource_id: str, timeout: float | None = None) -> bool:
        try:
            waits.invisible(self.driver, by_id(resource_id), timeout)
            return True
        except Exception:
            return False

    @allure.step('Проверить тост: "{text}"')
    def toast(self, text: str, timeout: float | None = None) -> WebElement:
        return waits.toast(self.driver, text, timeout)

    @allure.step('Проверить диалог с текстом: "{text}"')
    def dialog_text(self, text: str, timeout: float | None = None) -> WebElement:
        return waits.dialog_with_text(self.driver, text, timeout)

    @allure.step('Нажать на элемент с текстом "{text}"')
    def click_text(self, text: str, timeout: float | None = None) -> None:
        """Нажать на видимый элемент с точным текстом (диалоги, дропдауны)."""
        waits.clickable(self.driver, ("xpath", f"//*[@text='{text}']"), timeout).click()

    @allure.step('Найти элемент по content-desc "{desc}"')
    def by_desc(self, desc: str, timeout: float | None = None) -> WebElement:
        locator = ("xpath", f"//*[@content-desc='{desc}']")
        return waits.visible(self.driver, locator, timeout)

    @allure.step('Нажать на элемент по content-desc "{desc}"')
    def click_desc(self, desc: str, timeout: float | None = None) -> None:
        locator = ("xpath", f"//*[@content-desc='{desc}']")
        waits.clickable(self.driver, locator, timeout).click()

    @allure.step("Собрать заголовки карточек ({card_id}) с прокруткой")
    def titles_scrolled(self, card_id: str, title_id: str, max_swipes: int = 10) -> list[str]:
        """Заголовки карточек в порядке экрана с прокруткой вниз (RecyclerView отдаёт только видимые)."""
        result: list[str] = []
        stale = 0
        for _ in range(max_swipes):
            new = [t for t in self.texts_in(card_id, title_id) if t not in result]
            result.extend(new)
            stale = 0 if new else stale + 1
            if stale >= 3:
                break
            swipe_up(self.driver)
        return result

    @allure.step("Найти карточку с заголовком «{title}» с прокруткой")
    def find_card_scrolled(self, card_id: str, title_id: str, title: str, max_swipes: int = 12) -> WebElement:
        """Карточка с заголовком `title`, при необходимости прокручивая список."""
        for _ in range(max_swipes):
            for card in self.all(card_id):
                labels = card.find_elements("id", f"{APP_PACKAGE}:id/{title_id}")
                if labels and labels[0].text == title:
                    return card
            swipe_up(self.driver)
        raise AssertionError(f"Карточка «{title}» не найдена после прокрутки")

    @allure.step("Получить тексты элементов «{child_id}» внутри карточек «{parent_id}»")
    def texts_in(self, parent_id: str, child_id: str) -> list[str]:
        """Тексты дочерних элементов внутри всех карточек parent_id."""
        return [
            e.text
            for card in self.all(parent_id)
            for e in card.find_elements("id", f"{APP_PACKAGE}:id/{child_id}")
            if e.text
        ]

    @allure.step("Прокрутить список вниз и вверх")
    def scroll_down_and_up(self) -> "BasePage":
        swipe_up(self.driver)
        swipe_down(self.driver)
        return self

    @allure.step("Скрыть экранную клавиатуру")
    def hide_keyboard(self) -> None:
        """Скрыть экранную клавиатуру, если она открыта (без Back, чтобы не уйти с экрана)."""
        try:
            self.driver.hide_keyboard()
        except WebDriverException:
            pass

    @allure.step('Нажать "OK" в диалоге')
    def dialog_ok(self, timeout: float | None = None) -> None:
        """Нажать OK в системном AlertDialog (android:id/button1)."""
        waits.clickable(self.driver, ("id", "android:id/button1"), timeout).click()

    @allure.step('Нажать "Cancel" в диалоге')
    def dialog_cancel(self, timeout: float | None = None) -> None:
        """Нажать Cancel в системном AlertDialog (android:id/button2)."""
        waits.clickable(self.driver, ("id", "android:id/button2"), timeout).click()

    @allure.step("Получить текст сообщения диалога")
    def dialog_message(self, timeout: float | None = None) -> str:
        """Текст сообщения системного AlertDialog (android:id/message)."""
        return waits.visible(self.driver, ("id", "android:id/message"), timeout).text

    @allure.step("Проверить наличие системного диалога с сообщением")
    def has_system_dialog_message(self) -> bool:
        return bool(self.driver.find_elements("id", "android:id/message"))
