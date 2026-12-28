"""Взаимодействие с системными DatePickerDialog и TimePickerDialog (режимы Android 16).

DatePickerDialog открывается в календарном режиме: дни — элементы с content-desc вида
«28 December 2026». TimePickerDialog — в часовом режиме: часы и минуты выбираются
нажатием на цифры циферблата (RadialPickerTouchHelper, content-desc = значение).
"""

from __future__ import annotations

import allure
from appium.webdriver.webdriver import WebDriver
from selenium.common.exceptions import NoSuchElementException
from selenium.webdriver.support.ui import WebDriverWait

from core import waits

DATE_PICKER = ("id", "android:id/datePicker")
TIME_PICKER = ("id", "android:id/timePicker")
OK_BUTTON = ("id", "android:id/button1")

MONTHS = (
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
)


def _tap_center(driver: WebDriver, element) -> None:
    rect = element.rect
    driver.tap([(rect["x"] + rect["width"] // 2, rect["y"] + rect["height"] // 2)], 100)


def _find_by_desc(driver: WebDriver, desc: str):
    return driver.find_element("xpath", f"//*[@content-desc='{desc}']")


@allure.step("Выбрать дату в DatePickerDialog")
def set_date(driver: WebDriver, year: int, month: int, day: int) -> None:
    waits.visible(driver, DATE_PICKER)
    desc = f"{day:02d} {MONTHS[month - 1]} {year}"
    try:
        cell = _find_by_desc(driver, desc)
    except NoSuchElementException as exc:
        raise AssertionError(
            f"День «{desc}» не отображён в календаре: навигация по месяцам не реализована"
        ) from exc
    cell.click()
    waits.clickable(driver, OK_BUTTON).click()
    waits.invisible(driver, DATE_PICKER)


def _tap_clock_value(driver: WebDriver, value: int) -> None:
    desc = str(value)
    cell = _find_by_desc(driver, desc)
    _tap_center(driver, cell)


@allure.step("Выбрать время в TimePickerDialog")
def set_time(driver: WebDriver, hour: int, minute: int) -> None:
    waits.visible(driver, TIME_PICKER)
    _tap_clock_value(driver, hour)
    WebDriverWait(driver, 5).until(
        lambda d: d.find_elements("xpath", "//*[@content-desc='30']")
    )
    minute_step = minute - minute % 5
    _tap_clock_value(driver, minute_step)
    waits.clickable(driver, OK_BUTTON).click()
    waits.invisible(driver, TIME_PICKER)
