"""Взаимодействие с системными DatePickerDialog и TimePickerDialog (режимы Android 16).

DatePickerDialog открывается в календарном режиме: дни — элементы с content-desc вида
«28 December 2026», переключение месяцев — кнопки android:id/prev и android:id/next.
TimePickerDialog — в часовом режиме: часы и минуты выбираются нажатием на цифры
циферблата (RadialPickerTouchHelper, content-desc = значение).
"""

from __future__ import annotations

import allure
from appium.webdriver.webdriver import WebDriver
from selenium.common.exceptions import NoSuchElementException
from selenium.webdriver.support.ui import WebDriverWait

from core import waits

DATE_PICKER = ("id", "android:id/datePicker")
PREV_MONTH_BUTTON = ("id", "android:id/prev")
NEXT_MONTH_BUTTON = ("id", "android:id/next")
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


def _displayed_year_month(driver: WebDriver) -> tuple[int, int] | None:
    cells = driver.find_elements("xpath", "//*[starts-with(@content-desc, '15 ')]")
    for cell in cells:
        desc = cell.get_attribute("content-desc") or ""
        parts = desc.split()
        if len(parts) == 3 and parts[1] in MONTHS and parts[2].isdigit():
            return int(parts[2]), MONTHS.index(parts[1]) + 1
    return None


def _navigate_to_month(driver: WebDriver, target_year: int, target_month: int, max_steps: int = 24) -> None:
    target_total = target_year * 12 + target_month
    for _ in range(max_steps):
        current = _displayed_year_month(driver)
        if current is None or current == (target_year, target_month):
            return
        current_total = current[0] * 12 + current[1]
        button = PREV_MONTH_BUTTON if target_total < current_total else NEXT_MONTH_BUTTON
        waits.clickable(driver, button).click()


@allure.step("Выбрать дату {day}.{month}.{year} в DatePickerDialog")
def set_date(driver: WebDriver, year: int, month: int, day: int) -> None:
    waits.visible(driver, DATE_PICKER)
    desc = f"{day:02d} {MONTHS[month - 1]} {year}"
    if not driver.find_elements("xpath", f"//*[@content-desc='{desc}']"):
        _navigate_to_month(driver, year, month)
    try:
        cell = _find_by_desc(driver, desc)
    except NoSuchElementException as exc:
        raise AssertionError(f"День «{desc}» не найден в календаре DatePickerDialog") from exc
    cell.click()
    waits.clickable(driver, OK_BUTTON).click()
    waits.invisible(driver, DATE_PICKER)


def _tap_clock_value(driver: WebDriver, value: int) -> None:
    desc = str(value)
    cell = _find_by_desc(driver, desc)
    _tap_center(driver, cell)


@allure.step("Выбрать время {hour}:{minute} в TimePickerDialog")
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
