"""HTTP-клиент API приложения для подготовки и очистки тестовых данных.

Формат запросов/ответов соответствует DTO Android-проекта:
- LoginData / AuthState: `dto/AuthState.kt`
- News / NewsResponse: `dto/News.kt`
- Authorization header передаётся «сырым» accessToken, без префикса Bearer
  (`api/AuthInterceptor.kt`).
"""

from __future__ import annotations

import time
from datetime import datetime, timedelta
from typing import Any

import requests

CATEGORY_IDS = {
    "Объявление": 1,
    "День рождения": 2,
    "Зарплата": 3,
    "Профсоюз": 4,
    "Праздник": 5,
    "Массаж": 6,
    "Благодарность": 7,
    "Нужна помощь": 8,
}


def to_epoch(day_offset: int = 0, hour: int = 10, minute: int = 0) -> int:
    """Epoch seconds для локальной даты (publishDate в API — секунды)."""
    dt = (datetime.now() + timedelta(days=day_offset)).replace(
        hour=hour, minute=minute, second=0, microsecond=0
    )
    return int(dt.timestamp())


class NewsApiClient:
    def __init__(self, base_url: str, timeout: int = 20):
        self.base_url = base_url.rstrip("/") + "/"
        self.timeout = timeout
        self.session = requests.Session()

    @staticmethod
    def _auth_headers(token: str) -> dict[str, str]:
        return {"Authorization": token, "Content-Type": "application/json"}

    def _request(self, method: str, path: str, **kwargs) -> requests.Response:
        url = self.base_url + path.lstrip("/")
        response = self.session.request(method, url, timeout=self.timeout, **kwargs)
        response.raise_for_status()
        return response

    # --- Аутентификация ---------------------------------------------------

    def login(self, login: str, password: str) -> str:
        """POST authentication/login → accessToken."""
        resp = self._request("POST", "authentication/login", json={"login": login, "password": password})
        data = resp.json()
        token = data.get("accessToken")
        if not token:
            raise RuntimeError(f"В ответе логина нет accessToken: {data}")
        return token

    def user_info(self, token: str) -> dict[str, Any]:
        """GET authentication/userInfo."""
        return self._request("GET", "authentication/userInfo", headers=self._auth_headers(token)).json()

    # --- Новости ----------------------------------------------------------

    def get_news_page(self, token: str, page: int = 1) -> dict[str, Any]:
        """GET news?pages=<page>&publishDate=false."""
        resp = self._request(
            "GET",
            "news",
            headers=self._auth_headers(token),
            params={"pages": page, "publishDate": "false"},
        )
        return resp.json()

    def get_all_news(self, token: str, max_pages: int = 10) -> list[dict[str, Any]]:
        """Собрать все страницы ответа GET news."""
        elements: list[dict[str, Any]] = []
        for page in range(1, max_pages + 1):
            data = self.get_news_page(token, page)
            batch = data.get("elements", [])
            elements.extend(batch)
            total_pages = int(data.get("pages", 1))
            if page >= total_pages or not batch:
                break
        return elements

    def find_news(self, token: str, title: str) -> list[dict[str, Any]]:
        return [item for item in self.get_all_news(token) if item.get("title") == title]

    @staticmethod
    def news_payload(
        *,
        title: str,
        description: str = "Описание новости",
        category: str = "Объявление",
        publish_date: int | None = None,
        create_date: int | None = None,
        creator_id: int = 1,
        creator_name: str = "Иванов Иван Иванович",
        publish_enabled: bool = True,
        is_open: bool = False,
        news_id: int | None = None,
    ) -> dict[str, Any]:
        """Сформировать тело News в регистре полей, ожидаемом сервером."""
        now = int(time.time())
        payload: dict[str, Any] = {
            "newsCategoryId": CATEGORY_IDS[category],
            "title": title,
            "description": description,
            "creatorId": creator_id,
            "creatorName": creator_name,
            "createDate": create_date if create_date is not None else now,
            "publishDate": publish_date if publish_date is not None else now,
            "publishEnabled": publish_enabled,
            "isOpen": is_open,
        }
        if news_id is not None:
            payload["id"] = news_id
        return payload

    def create_news(self, token: str, payload: dict[str, Any]) -> dict[str, Any]:
        """POST news → созданный объект News (с id)."""
        return self._request("POST", "news", headers=self._auth_headers(token), json=payload).json()

    def update_news(self, token: str, payload: dict[str, Any]) -> dict[str, Any]:
        """PUT news → обновлённый объект News."""
        return self._request("PUT", "news", headers=self._auth_headers(token), json=payload).json()

    def delete_news(self, token: str, news_id: int) -> None:
        """DELETE news/{id}."""
        self._request("DELETE", f"news/{news_id}", headers=self._auth_headers(token))

    def delete_by_title(self, token: str, title: str) -> int:
        """Удалить все новости с указанным заголовком; вернуть количество удалённых."""
        found = self.find_news(token, title)
        for item in found:
            if item.get("id") is not None:
                self.delete_news(token, int(item["id"]))
        return len(found)
