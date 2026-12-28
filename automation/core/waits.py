"""Явные ожидания без sleep(): все ожидания через WebDriverWait."""

from __future__ import annotations

from typing import Callable, TypeVar

from appium.webdriver.webdriver import WebDriver
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from config import WAIT_TIMEOUT

T = TypeVar("T")

TOAST_XPATH = "//*[contains(@class, 'Toast') or @class='android.widget.Toast']"


def wait(driver: WebDriver, timeout: float | None = None) -> WebDriverWait:
    return WebDriverWait(driver, timeout if timeout is not None else WAIT_TIMEOUT)


def wait_until(driver: WebDriver, condition: Callable[[WebDriver], T], timeout: float | None = None) -> T:
    return wait(driver, timeout).until(condition)


def visible(driver: WebDriver, locator: tuple[str, str], timeout: float | None = None) -> WebElement:
    return wait(driver, timeout).until(EC.visibility_of_element_located(locator))


def all_visible(driver: WebDriver, locator: tuple[str, str], timeout: float | None = None) -> list[WebElement]:
    return wait(driver, timeout).until(EC.visibility_of_all_elements_located(locator))


def clickable(driver: WebDriver, locator: tuple[str, str], timeout: float | None = None) -> WebElement:
    return wait(driver, timeout).until(EC.element_to_be_clickable(locator))


def invisible(driver: WebDriver, locator: tuple[str, str], timeout: float | None = None) -> bool:
    return wait(driver, timeout).until(EC.invisibility_of_element_located(locator))


def text_present(driver: WebDriver, text: str, timeout: float | None = None) -> WebElement:
    """Любой видимый элемент с точным текстом (включая тосты и диалоги)."""
    locator = (By.XPATH, f"//*[@text='{text}']")
    return visible(driver, locator, timeout)


def toast(driver: WebDriver, text: str, timeout: float | None = None) -> WebElement:
    """Ожидать появления тоста с подстрокой `text` (toast живёт ~2-3 с)."""
    locator = (By.XPATH, f"//*[contains(@text, '{text}')]")
    return wait(driver, timeout or 10).until(EC.presence_of_element_located(locator))


def dialog_with_text(driver: WebDriver, text: str, timeout: float | None = None) -> WebElement:
    """Ожидать видимое сообщение диалога с подстрокой `text`."""

    def _match(drv: WebDriver):
        for el in drv.find_elements("id", "android:id/message"):
            if el.is_displayed() and text in el.text:
                return el
        for el in drv.find_elements(By.XPATH, f"//*[contains(@text, '{text}')]"):
            if el.is_displayed():
                return el
        return False

    return wait(driver, timeout).until(_match)
