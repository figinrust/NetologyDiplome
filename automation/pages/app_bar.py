"""Общая верхняя панель (top_custom_app_bar.xml) и всплывающие меню."""

from __future__ import annotations

import allure

from pages.base_page import BasePage


class AppBar(BasePage):
    MAIN_MENU = "main_menu_image_button"
    OUR_MISSION = "our_mission_image_button"
    PROFILE = "authorization_image_button"
    TRADEMARK = "trademark_image_view"
    TITLE = "custom_app_bar_title_text_view"
    SUBTITLE = "custom_app_bar_sub_title_text_view"

    MENU_MAIN = "menu_item_main"
    MENU_NEWS = "menu_item_news"
    MENU_LOGOUT = "authorization_logout_menu_item"

    HEADER_ITEMS = (MAIN_MENU, TRADEMARK, OUR_MISSION, PROFILE)

    @allure.step("Открыть главное меню")
    def open_main_menu(self):
        self.click(self.MAIN_MENU)
        return self

    @allure.step("Перейти через главное меню: {item}")
    def select_main_menu(self, item: str):
        self.open_main_menu()
        self.click_text(item)
        return self

    @allure.step("Перейти на страницу цитат (Our Mission)")
    def open_mission(self):
        self.click(self.OUR_MISSION)
        return self

    @allure.step("Выйти из аккаунта через меню профиля")
    def logout(self):
        self.click(self.PROFILE)
        self.click(self.MENU_LOGOUT)
        return self
