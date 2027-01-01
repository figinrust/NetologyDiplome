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
from core.helpers import by_id, unique_title
from core.waits import clickable, text_present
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
from utils.assertions import assert_empty, assert_in, assert_not_in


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

    @allure.step("Сохранить токен авторизации для API-клиента")
    def set_token(self, token: str) -> None:
        self._token = token

    @allure.step("Установить авиарежим на устройстве: enabled={enabled}")
    def set_offline(self, enabled: bool = True) -> "AppSteps":
        set_airplane_mode(self.driver, enabled)
        return self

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

    @allure.step("Открыть фильтр новостей с экрана News")
    def open_filter_from_news(self) -> "AppSteps":
        clickable(self.driver, by_id(self.news.FILTER)).click()
        self.filter.assert_screen()
        return self

    @allure.step("Открыть фильтр из Control panel")
    def open_filter_from_control_panel(self) -> "AppSteps":
        clickable(self.driver, by_id(self.cp.FILTER)).click()
        self.filter.assert_screen()
        self.filter.set_status_checkboxes(True, True)
        return self

    # --- Подготовка и изменение тестовых данных --------------------------

    @allure.step("Зарегистрировать заголовок «{title}» для удаления в teardown")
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

    @allure.step("Ожидать появления новости «{title}» на сервере")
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

    @allure.step("Заполнить форму Creating для «{title}» и выполнить двойное нажатие SAVE")
    def create_news_with_double_save(
        self,
        *,
        title: str,
        category: str = "Объявление",
        description: str = "Описание",
    ) -> str:
        self.track(title)
        now = datetime.now()
        self.cp.add_news()
        self.edit.assert_creating()
        self.edit.select_category(category)
        self.edit.set_title(title)
        self.edit.set_publish_date(now.year, now.month, now.day)
        self.edit.set_publish_time(now.hour, max(0, now.minute - 1))
        self.edit.set_description(description)
        self.edit.double_save()
        text_present(self.driver, "Control panel")
        return title

    @allure.step("Отредактировать новость «{old_title}» → «{new_title}» через UI")
    def edit_news_via_ui(
        self,
        *,
        old_title: str,
        new_title: str,
        category: str,
        description: str,
    ) -> str:
        self.track(new_title)
        self.cp.edit_news(old_title)
        self.edit.assert_editing()
        self.edit.select_category(category).set_title(new_title).set_description(description).save()
        text_present(self.driver, "Control panel")
        return new_title

    @allure.step("Открыть форму Creating и ввести заголовок «{title}»")
    def start_creating_news_with_title(self, title: str) -> str:
        self.track(title)
        self.cp.add_news()
        self.edit.assert_creating().set_title(title)
        return title

    @allure.step("Нажать CANCEL в форме новости и получить текст диалога подтверждения")
    def cancel_form_and_get_dialog_text(self) -> str:
        self.edit.cancel()
        return self.edit.dialog_message()

    @allure.step("Отменить закрытие формы (нажать Cancel в диалоге)")
    def dismiss_cancel_dialog(self) -> None:
        self.edit.dialog_cancel()

    @allure.step("Подтвердить выход из формы без сохранения (CANCEL → OK)")
    def confirm_cancel_and_return_to_control_panel(self) -> None:
        self.edit.cancel()
        self.edit.dialog_ok()
        text_present(self.driver, "Control panel")

    @allure.step("Удалить новость «{title}» через UI")
    def delete_news_via_ui(self, title: str) -> None:
        self.cp.delete_news(title)

    # --- Составные проверки на нескольких экранах ------------------------

    @allure.step("Проверить отображение новости «{title}» в News и Main")
    def verify_news_present_in_news_and_main(self, title: str) -> None:
        self.bar.select_main_menu("News")
        self.news.pull_to_refresh()
        assert_in(title, self.news.titles())

        self.bar.select_main_menu("Main")
        self.main.pull_to_refresh()
        assert_in(title, self.main.titles())

    @allure.step("Проверить обновлённую новость «{title}» и её описание в News и Main")
    def verify_edited_news_in_news_and_main(self, title: str, description: str) -> None:
        self.bar.select_main_menu("News")
        self.news.pull_to_refresh()
        assert_in(title, self.news.titles())
        self.news.expand_card(title)
        assert_in(description, self.news.descriptions())

        self.bar.select_main_menu("Main")
        self.main.pull_to_refresh()
        assert_in(title, self.main.titles())

    @allure.step("Проверить отсутствие новости «{title}» в News и Main")
    def verify_news_absent_in_news_and_main(self, title: str) -> None:
        self.bar.select_main_menu("News")
        self.news.pull_to_refresh()
        assert_not_in(title, self.news.titles())

        self.bar.select_main_menu("Main")
        self.main.pull_to_refresh()
        assert_not_in(title, self.main.titles())

    @allure.step("Проверить отсутствие новости «{title}» в GET /news")
    def verify_news_absent_on_server(self, title: str) -> None:
        assert_empty(
            self.api.find_news(self.token, title),
            f"Новость «{title}» осталась на сервере после удаления",
        )

    @allure.step("Очистить созданные тестовые данные")
    def cleanup(self) -> None:
        set_airplane_mode(self.driver, False)
        if self._token:
            for news_id in list(self._created_ids):
                try:
                    self.api.delete_news(self._token, news_id)
                except Exception as exc:  # noqa: BLE001
                    allure.attach(
                        f"id={news_id}: {exc}",
                        name="ошибка очистки",
                        attachment_type=allure.attachment_type.TEXT,
                    )
            self._created_ids.clear()
            for title in list(self._created_titles):
                try:
                    self.api.delete_by_title(self._token, title)
                except Exception as exc:  # noqa: BLE001
                    allure.attach(
                        f"{title}: {exc}",
                        name="ошибка очистки",
                        attachment_type=allure.attachment_type.TEXT,
                    )
            self._created_titles.clear()
