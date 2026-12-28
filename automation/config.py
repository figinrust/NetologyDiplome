"""Конфигурация автотестов: значения берутся из переменных окружения / .env."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env")


def _get(name: str, default: str = "") -> str:
    return os.environ.get(name, default).strip()


BASE_URL = _get("BASE_URL", "https://students.netoservices.ru/qamid-diplom-backend/").rstrip("/")
ADMIN_LOGIN = _get("ADMIN_LOGIN", "login2")
ADMIN_PASSWORD = _get("ADMIN_PASSWORD", "password2")
USER_LOGIN = _get("USER_LOGIN")
USER_PASSWORD = _get("USER_PASSWORD")

APPIUM_SERVER = _get("APPIUM_SERVER", "http://127.0.0.1:4723")
PLATFORM_NAME = _get("PLATFORM_NAME", "Android")
DEVICE_NAME = _get("DEVICE_NAME", "emulator-5554")
PLATFORM_VERSION = _get("PLATFORM_VERSION", "16.0")
AUTOMATION_NAME = _get("AUTOMATION_NAME", "UiAutomator2")
APP_PACKAGE = _get("APP_PACKAGE", "ru.edu.qamid")
APP_ACTIVITY = _get("APP_ACTIVITY")
APP_PATH = _get("APP_PATH")

WAIT_TIMEOUT = int(_get("WAIT_TIMEOUT", "15"))

# Локали и тестовые данные
CATEGORIES = (
    "Объявление",
    "День рождения",
    "Зарплата",
    "Профсоюз",
    "Праздник",
    "Массаж",
    "Благодарность",
    "Нужна помощь",
)

TOAST_EMPTY_FIELDS = "Login and password cannot be empty"
TOAST_WRONG_CREDENTIALS = "Wrong login or password"
TOAST_NO_INTERNET = "There is no internet connection. Check your connection and try again."
TOAST_GENERIC_ERROR = "Something went wrong. Try again later."
DIALOG_WRONG_PERIOD = "Wrong period"
