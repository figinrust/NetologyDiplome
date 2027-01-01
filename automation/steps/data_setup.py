"""Подготовка наборов тестовых данных через API (Plan.md §5)."""

from __future__ import annotations

from datetime import datetime

import allure

from api.client import CATEGORY_IDS, to_epoch
from core.helpers import unique_title
from steps.app_steps import AppSteps

PREFIX = "AUTO"


@allure.step("Сформировать уникальный заголовок для «{name}»")
def tag(name: str) -> str:
    return unique_title(f"{PREFIX} {name}")


@allure.step("Подготовить через API стандартный набор из 6 новостей")
def setup_standard_news(steps: AppSteps) -> dict[str, str]:
    """Набор из 6 новостей для Main/News/Control panel (TC-MAIN-01, TC-NEWS-01/03, TC-CP-01)."""
    batch = unique_title("SET")
    titles = {
        "today": f"{batch} today",
        "yesterday": f"{batch} yesterday",
        "2d": f"{batch} 2d ago",
        "3d": f"{batch} 3d ago",
        "inactive": f"{batch} inactive today",
        "future": f"{batch} future tomorrow",
    }
    for key, day_offset, active in (
        ("today", 0, True),
        ("yesterday", -1, True),
        ("2d", -2, True),
        ("3d", -3, True),
        ("inactive", 0, False),
        ("future", 1, True),
    ):
        steps.create_news_via_api(
            title=titles[key],
            description=f"Описание новости {key}",
            publish_date=to_epoch(day_offset, 10, 0),
            publish_enabled=active,
        )
    return titles


@allure.step("Подготовить через API по 1 новости в каждой из 8 категорий")
def setup_eight_categories(steps: AppSteps) -> dict[str, str]:
    """По 1 активной опубликованной новости в каждой из 8 категорий (TC-FLT-03/14)."""
    batch = unique_title("CATS")
    return {
        category: steps.create_news_via_api(
            title=f"{batch} {category}",
            category=category,
            publish_date=to_epoch(0, 10, 0),
        )["title"]
        for category in CATEGORY_IDS
    }


@allure.step("Подготовить через API набор из 4 новостей с фиксированными датами периода")
def setup_period_news(steps: AppSteps) -> dict[str, str]:
    """4 активные новости с фиксированными датами из TC-FLT-09/14."""
    batch = unique_title("PERIOD")
    fixed = [
        ("10.12.2026", int(datetime(2026, 12, 10, 0, 0).timestamp())),
        ("12.12.2026", int(datetime(2026, 12, 12, 23, 59).timestamp())),
        ("09.12.2026", int(datetime(2026, 12, 9, 23, 59).timestamp())),
        ("13.12.2026", int(datetime(2026, 12, 13, 0, 0).timestamp())),
    ]
    return {
        label: steps.create_news_via_api(
            title=f"{batch} {label}",
            publish_date=epoch,
            publish_enabled=True,
        )["title"]
        for label, epoch in fixed
    }
