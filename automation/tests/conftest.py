"""Фикстуры pytest: изоляция приложения, API-клиент, авторизация и подготовка экранов/данных."""

from __future__ import annotations

from pathlib import Path

import pytest
import requests

from api.client import NewsApiClient, to_epoch
from config import ADMIN_LOGIN, ADMIN_PASSWORD, APPIUM_SERVER, BASE_URL
from core.driver import (
    activate_app,
    clear_app_data,
    create_driver,
    restart_app,
    set_airplane_mode,
    set_locale_en,
)
from core.helpers import unique_title
from steps.app_steps import AppSteps
from steps.data_setup import setup_eight_categories, setup_period_news, setup_standard_news


@pytest.fixture(scope="session")
def api() -> NewsApiClient:
    """Клиент API для setup/teardown тестовых данных."""
    return NewsApiClient(BASE_URL)


@pytest.fixture(scope="session", autouse=True)
def appium_preflight():
    """Ранняя проверка доступности Appium: не маскировать ошибку под xfail."""
    try:
        requests.get(f"{APPIUM_SERVER}/status", timeout=3).raise_for_status()
    except requests.RequestException as exc:
        pytest.exit(
            f"Appium недоступен по {APPIUM_SERVER} ({exc}). "
            "Запустите сервер командой `appium` и убедитесь, что эмулятор/устройство подключено.",
            returncode=1,
        )


@pytest.fixture(scope="session")
def driver():
    """Единая сессия Appium на прогон; состояние приложения сбрасывается в каждом тесте."""
    drv = create_driver()
    set_locale_en(drv)
    set_airplane_mode(drv, False)
    yield drv
    set_airplane_mode(drv, False)
    drv.quit()


@pytest.fixture
def app(driver):
    """Изолированное состояние приложения: нет токенов, нет кэша Room, сеть включена."""
    set_airplane_mode(driver, False)
    clear_app_data(driver)
    activate_app(driver)
    yield driver
    set_airplane_mode(driver, False)
    clear_app_data(driver)


@pytest.fixture
def steps(app, api) -> AppSteps:
    """Высокоуровневые шаги взаимодействия с приложением и API."""
    helper = AppSteps(app, api)
    yield helper
    helper.cleanup()


@pytest.fixture
def admin_token(api) -> str:
    """Токен администратора для подготовки данных через API."""
    return api.login(ADMIN_LOGIN, ADMIN_PASSWORD)


@pytest.fixture
def auth_screen(steps: AppSteps) -> AppSteps:
    """Открытый экран Authorization после завершения Splash."""
    steps.splash.wait_until_gone()
    steps.auth.wait_for_screen()
    return steps


@pytest.fixture
def logged_admin(steps: AppSteps, admin_token: str) -> AppSteps:
    """Приложение с выполненным входом под администратором."""
    steps.login(ADMIN_LOGIN, ADMIN_PASSWORD, admin_token)
    return steps


@pytest.fixture
def restarted_admin(logged_admin: AppSteps) -> AppSteps:
    """Авторизованное приложение, принудительно перезапущенное при доступной сети (TC-SPL-02)."""
    restart_app(logged_admin.driver)
    return logged_admin


@pytest.fixture
def offline_restarted_admin(logged_admin: AppSteps) -> AppSteps:
    """Авторизованное приложение, перезапущенное в авиарежиме без сети (TC-SPL-03)."""
    logged_admin.set_offline(True)
    restart_app(logged_admin.driver)
    return logged_admin


@pytest.fixture
def main_with_standard_data(logged_admin: AppSteps) -> tuple[AppSteps, dict[str, str]]:
    """Главный экран Main со стандартным набором из 6 новостей и выполненным обновлением."""
    titles = setup_standard_news(logged_admin)
    activate_app(logged_admin.driver)
    logged_admin.main.pull_to_refresh()
    return logged_admin, titles


@pytest.fixture
def news_with_standard_data(logged_admin: AppSteps) -> tuple[AppSteps, dict[str, str]]:
    """Экран News со стандартным набором из 6 новостей и выполненным pull-to-refresh."""
    titles = setup_standard_news(logged_admin)
    logged_admin.open_news()
    logged_admin.news.pull_to_refresh()
    return logged_admin, titles


@pytest.fixture
def news_with_period_data(logged_admin: AppSteps) -> tuple[AppSteps, dict[str, str]]:
    """Экран News с подготовленным набором из 4 новостей с фиксированными датами периода."""
    titles = setup_period_news(logged_admin)
    logged_admin.open_news()
    return logged_admin, titles


@pytest.fixture
def filter_with_categories(logged_admin: AppSteps) -> tuple[AppSteps, dict[str, str]]:
    """Открытый экран Filter news (из News) с новостями во всех 8 категориях."""
    by_category = setup_eight_categories(logged_admin)
    logged_admin.open_news().open_filter_from_news()
    return logged_admin, by_category


@pytest.fixture
def filter_with_categories_and_period(logged_admin: AppSteps) -> AppSteps:
    """Открытый экран Filter news (из News) с новостями по 8 категориям и датам периода."""
    setup_eight_categories(logged_admin)
    setup_period_news(logged_admin)
    logged_admin.open_news().open_filter_from_news()
    return logged_admin


@pytest.fixture
def control_panel_screen(logged_admin: AppSteps) -> AppSteps:
    """Открытый экран Control panel под администратором."""
    logged_admin.open_news().open_control_panel()
    return logged_admin


@pytest.fixture
def control_panel_with_standard_data(logged_admin: AppSteps) -> tuple[AppSteps, dict[str, str]]:
    """Открытый экран Control panel со стандартным набором из 6 новостей."""
    titles = setup_standard_news(logged_admin)
    logged_admin.open_news().open_control_panel()
    return logged_admin, titles


@pytest.fixture
def control_panel_with_news(logged_admin: AppSteps) -> tuple[AppSteps, str]:
    """Открытый экран Control panel с одной активной новостью текущего дня, созданной через API."""
    created = logged_admin.create_news_via_api(
        title=unique_title("Новость API"),
        category="Объявление",
        description="Описание новости в текущий день",
        publish_date=to_epoch(0, 10, 0),
    )
    logged_admin.open_news().open_control_panel()
    return logged_admin, created["title"]


@pytest.fixture
def mission_screen(logged_admin: AppSteps) -> AppSteps:
    """Открытая страница цитат «Love is all»."""
    return logged_admin.open_mission()


def pytest_sessionfinish(session, exitstatus):
    """Записать environment.properties для Allure-отчёта."""
    results_dir = Path(session.config.getoption("--alluredir", default=None) or "allure-results")
    results_dir.mkdir(parents=True, exist_ok=True)
    (results_dir / "environment.properties").write_text(
        f"base_url={BASE_URL}\nplatform=Android\nautomation=Appium UiAutomator2 + pytest\n",
        encoding="utf-8",
    )
