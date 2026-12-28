"""Составные шаги (Steps) поверх Page Objects и API-клиента."""

from __future__ import annotations

from datetime import datetime
from typing import Any

import allure
from appium.webdriver.webdriver import WebDriver
from selenium.webdriver.support.ui import WebDriverWait

from api.client import NewsApiClient
from config import ADMIN_LOGIN, ADMIN_PASSWORD, WAIT_TIMEOUT
from core.driver import set_airplane_mode
from core.helpers import unique_title
from core.waits import text_present
from pages import (
    AppBar,
    AuthPage,
    ControlPanelPage,
    EditNewsPage,
    FilterPage,
    MainPage,
    MissionPage,
    NewsPage,
    SplashPage,
)


class AppSteps:
    def __init__(self, driver: WebDriver, api: NewsApiClient):
        self.driver = driver
        self.api = api
        self.bar = AppBar(driver)
        self.splash = SplashPage(driver)
        self.auth = AuthPage(driver)
        self.main = MainPage(driver)
        self.news = NewsPage(driver)
        self.mission = MissionPage(driver)
        self.filter = FilterPage(driver)
        self.cp = ControlPanelPage(driver)
        self.edit = EditNewsPage(driver)
        self._token: str | None = None
        self._created_titles: set[str] = set()
        self._created_ids: set[int] = set()

    @property
    def token(self) -> str:
        if self._token is None:
            self._token = self.api.login(ADMIN_LOGIN, ADMIN_PASSWORD)
        return self._token

    def set_token(self, token: str) -> None:
        self._token = token

    # --- Навигация и авторизация -----------------------------------------

    @allure.step("Авторизоваться в приложении: {login}")
    def login(self, login: str, password: str, token: str | None = None) -> "AppSteps":
        if token:
            self.set_token(token)
        self.splash.wait_until_gone()
        self.auth.login(login, password)
        self.main.assert_screen()
        return self

    @allure.step("Открыть экран News через ALL NEWS")
    def open_news(self) -> "AppSteps":
        self.main.open_all_news()
        self.news.assert_screen()
        return self

    @allure.step("Открыть Control panel из News")
    def open_control_panel(self) -> "AppSteps":
        self.news.open_editor()
        self.cp.assert_screen()
        return self

    @allure.step("Открыть страницу цитат (Love is all)")
    def open_mission(self) -> "AppSteps":
        self.bar.open_mission()
        self.mission.assert_title()
        return self

    @allure.step("Открыть фильтр из Control panel")
    def open_filter_from_control_panel(self) -> "AppSteps":
        from core.helpers import by_id
        from core.waits import clickable

        clickable(self.driver, by_id("news_filter_button")).click()
        self.filter.assert_screen()
        self.filter.set_status_checkboxes(True, True)
        return self

    # --- Подготовка тестовых данных --------------------------------------

    def track(self, title: str) -> str:
        """Зарегистрировать заголовок для удаления в teardown."""
        self._created_titles.add(title)
        return title

    @allure.step("Создать новость через API: {title}")
    def create_news_via_api(self, title: str | None = None, **kwargs) -> dict[str, Any]:
        title = self.track(title or unique_title("API новость"))
        payload = self.api.news_payload(title=title, **kwargs)
        created = self.api.create_news(self.token, payload)
        if created.get("id") is not None:
            self._created_ids.add(int(created["id"]))
        return created

    def wait_for_api_news(self, title: str, timeout: float = WAIT_TIMEOUT) -> list[dict[str, Any]]:
        """Ожидать появления/обновления новости на сервере без sleep()."""
        return WebDriverWait(self.driver, timeout).until(
            lambda _: self.api.find_news(self.token, title)
        )

    @allure.step("Создать новость через UI: {title}")
    def create_news_via_ui(
        self,
        *,
        title: str,
        category: str = "Объявление",
        description: str = "Описание созданной новости",
        publish_date: tuple[int, int, int] | None = None,
        publish_time: tuple[int, int] | None = None,
    ) -> str:
        self.track(title)
        now = datetime.now()
        date = publish_date or (now.year, now.month, now.day)
        pub_time = publish_time or (now.hour, max(0, now.minute - 1))

        self.cp.add_news()
        self.edit.assert_creating()
        self.edit.select_category(category)
        self.edit.set_title(title)
        self.edit.set_publish_date(*date)
        self.edit.set_publish_time(*pub_time)
        self.edit.set_description(description)
        self.edit.save()
        text_present(self.driver, "Control panel")
        self.cp.refresh()
        return title

    @allure.step("Удалить новость «{title}» через UI")
    def delete_news_via_ui(self, title: str) -> None:
        self.cp.delete_news(title)

    @allure.step("Очистить созданные тестовые данные")
    def cleanup(self) -> None:
        set_airplane_mode(self.driver, False)
        if self._token:
            for news_id in list(self._created_ids):
                try:
                    self.api.delete_news(self._token, news_id)
                except Exception as exc:  # noqa: BLE001
                    allure.attach(f"id={news_id}: {exc}", name="ошибка очистки", attachment_type=allure.attachment_type.TEXT)
            self._created_ids.clear()
            for title in list(self._created_titles):
                try:
                    self.api.delete_by_title(self._token, title)
                except Exception as exc:  # noqa: BLE001
                    allure.attach(f"{title}: {exc}", name="ошибка очистки", attachment_type=allure.attachment_type.TEXT)
            self._created_titles.clear()
