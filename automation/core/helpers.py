"""Вспомогательные функции: уникальные данные, даты, жесты."""

from __future__ import annotations

from datetime import datetime, timedelta
from appium.webdriver.webdriver import WebDriver

from config import APP_PACKAGE


def rid(name: str) -> str:
    """Полный resource-id для элемента приложения."""
    return f"{APP_PACKAGE}:id/{name}"


def by_id(name: str) -> tuple[str, str]:
    """Локатор (By.ID, '<package>:id/<name>')."""
    return ("id", rid(name))


def unique_title(prefix: str) -> str:
    """Уникальный заголовок с меткой времени (Plan.md §5)."""
    return f"{prefix} [{datetime.now():%Y%m%d-%H%M%S-%f}]"


def dd_mm_yyyy(offset_days: int = 0) -> str:
    """Дата в формате DD.MM.YYYY относительно сегодняшнего дня."""
    return (datetime.now() + timedelta(days=offset_days)).strftime("%d.%m.%Y")


def swipe_up(driver: WebDriver, times: int = 1) -> None:
    size = driver.get_window_size()
    x = size["width"] // 2
    y_start = int(size["height"] * 0.8)
    y_end = int(size["height"] * 0.25)
    for _ in range(times):
        driver.swipe(x, y_start, x, y_end, 400)


def swipe_down(driver: WebDriver, times: int = 1) -> None:
    size = driver.get_window_size()
    x = size["width"] // 2
    y_start = int(size["height"] * 0.25)
    y_end = int(size["height"] * 0.8)
    for _ in range(times):
        driver.swipe(x, y_start, x, y_end, 400)


def pull_to_refresh(driver: WebDriver, container_id: str | None = None) -> None:
    """Жест pull-to-refresh: swipe вниз от верхней части списка."""
    if container_id:
        el = driver.find_element("id", rid(container_id))
        rect = el.rect
        x = rect["x"] + rect["width"] // 2
        y_start = rect["y"] + int(rect["height"] * 0.15)
        y_end = rect["y"] + int(rect["height"] * 0.65)
    else:
        size = driver.get_window_size()
        x = size["width"] // 2
        y_start = int(size["height"] * 0.25)
        y_end = int(size["height"] * 0.75)
    driver.swipe(x, y_start, x, y_end, 600)


def double_click(element) -> None:
    """Два быстрых нажатия подряд (для TC-EDIT-07)."""
    element.click()
    element.click()
