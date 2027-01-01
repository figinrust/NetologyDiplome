"""Вынесенные проверки (assertions) с шагами Allure для тестовых модулей."""

from __future__ import annotations

import re
from collections.abc import Collection, Container, Iterable
from typing import TYPE_CHECKING, Any

import allure
from selenium.webdriver.remote.webelement import WebElement

from config import APP_PACKAGE

if TYPE_CHECKING:
    from pages.base_page import BasePage

DATE_DD_MM_YYYY_RE = re.compile(r"\d{2}\.\d{2}\.\d{4}")


@allure.step("Проверить равенство: ожидалось «{expected}», получено «{actual}»")
def assert_equal(actual: Any, expected: Any, message: str = "") -> None:
    error = message or f"Ожидалось {expected!r}, получено {actual!r}"
    assert actual == expected, error


@allure.step("Проверить статус новости: ожидался «{expected}», получен «{actual}»")
def assert_status_equals(actual: str, expected: str, message: str = "") -> None:
    error = message or f"Ожидался статус {expected!r}, получен {actual!r}"
    assert actual.upper() == expected.upper(), error


@allure.step("Проверить, что значение не равно None")
def assert_not_none(value: Any, message: str = "") -> None:
    error = message or "Ожидалось непустое значение (не None), получено None"
    assert value is not None, error


@allure.step("Проверить истинность условия")
def assert_true(condition: bool, message: str = "") -> None:
    error = message or "Условие должно быть истинным, но оказалось ложным"
    assert bool(condition), error


@allure.step("Проверить ложность условия")
def assert_false(condition: bool, message: str = "") -> None:
    error = message or "Условие должно быть ложным, но оказалось истинным"
    assert not bool(condition), error


@allure.step("Проверить, что коллекция пуста")
def assert_empty(items: Collection[Any], message: str = "") -> None:
    error = message or f"Ожидалась пустая коллекция, получено: {items!r}"
    assert len(items) == 0, error


@allure.step("Проверить, что коллекция не пуста")
def assert_not_empty(items: Collection[Any], message: str = "") -> None:
    error = message or "Ожидалась непустая коллекция, но она пуста"
    assert len(items) > 0, error


@allure.step("Проверить наличие элемента «{item}» в коллекции")
def assert_in(item: Any, container: Container[Any], message: str = "") -> None:
    error = message or f"Элемент {item!r} отсутствует в коллекции {container!r}"
    assert item in container, error


@allure.step("Проверить отсутствие элемента «{item}» в коллекции")
def assert_not_in(item: Any, container: Container[Any], message: str = "") -> None:
    error = message or f"Элемент {item!r} не должен присутствовать в коллекции {container!r}"
    assert item not in container, error


@allure.step("Проверить наличие всех ожидаемых элементов в коллекции")
def assert_all_in(expected_items: Iterable[Any], container: Collection[Any], message: str = "") -> None:
    missing = [item for item in expected_items if item not in container]
    error = message or f"В коллекции отсутствуют элементы {missing!r}; коллекция: {container!r}"
    assert not missing, error


@allure.step("Проверить отсутствие всех запрещённых элементов в коллекции")
def assert_none_in(forbidden_items: Iterable[Any], container: Collection[Any], message: str = "") -> None:
    present = [item for item in forbidden_items if item in container]
    error = message or f"В коллекции обнаружены лишние элементы {present!r}"
    assert not present, error


@allure.step('Проверить, что текст содержит подстроку "{substring}"')
def assert_text_contains(text: str, substring: str, message: str = "") -> None:
    error = message or f"Ожидалась подстрока {substring!r} в тексте: {text!r}"
    assert substring in text, error


@allure.step('Проверить, что текст не содержит подстроку "{substring}"')
def assert_text_not_contains(
    text: str,
    substring: str,
    *,
    case_sensitive: bool = False,
    message: str = "",
) -> None:
    haystack = text if case_sensitive else text.lower()
    needle = substring if case_sensitive else substring.lower()
    error = message or f"Подстрока {substring!r} не должна встречаться в тексте: {text!r}"
    assert needle not in haystack, error


@allure.step("Проверить видимость элемента «{resource_id}»")
def assert_element_visible(
    page: BasePage,
    resource_id: str,
    timeout: float | None = None,
    message: str = "",
) -> None:
    error = message or f"Элемент {resource_id!r} не отображается на экране"
    assert page.is_visible(resource_id, timeout=timeout), error


@allure.step("Проверить видимость набора элементов на экране")
def assert_elements_visible(
    page: BasePage,
    resource_ids: Iterable[str],
    timeout: float | None = None,
) -> None:
    for resource_id in resource_ids:
        assert_element_visible(page, resource_id, timeout=timeout)


@allure.step("Проверить отсутствие элемента «{resource_id}» на экране")
def assert_element_not_visible(
    page: BasePage,
    resource_id: str,
    timeout: float = 2,
    message: str = "",
) -> None:
    error = message or f"Элемент {resource_id!r} не должен отображаться на экране"
    assert not page.is_visible(resource_id, timeout=timeout), error


@allure.step("Проверить отсутствие набора элементов на экране")
def assert_elements_not_visible(
    page: BasePage,
    resource_ids: Iterable[str],
    timeout: float = 2,
) -> None:
    for resource_id in resource_ids:
        assert_element_not_visible(page, resource_id, timeout=timeout)


@allure.step("Проверить наличие дочерних элементов внутри карточек списка")
def assert_cards_have_children(cards: Iterable[WebElement], child_ids: Iterable[str]) -> None:
    card_list = list(cards)
    assert card_list, "Список карточек пуст"
    children = tuple(child_ids)
    for card in card_list:
        for child_id in children:
            found = card.find_elements("id", f"{APP_PACKAGE}:id/{child_id}")
            assert found, f"В карточке отсутствует дочерний элемент {child_id!r}"


@allure.step("Проверить формат дат DD.MM.YYYY")
def assert_dates_dd_mm_yyyy(dates: Iterable[str]) -> None:
    non_empty = [d for d in dates if d]
    invalid = [d for d in non_empty if not DATE_DD_MM_YYYY_RE.fullmatch(d)]
    assert not invalid, f"Даты не соответствуют формату DD.MM.YYYY: {invalid!r}"
