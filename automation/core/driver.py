"""Создание Appium-сессии и управление устройством через adb."""

from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

from appium import webdriver
from appium.options.android import UiAutomator2Options

from config import (
    APP_ACTIVITY,
    APP_PACKAGE,
    APP_PATH,
    APPIUM_SERVER,
    AUTOMATION_NAME,
    DEVICE_NAME,
    PLATFORM_NAME,
    PLATFORM_VERSION,
)


def adb_path() -> str:
    sdk = os.environ.get("ANDROID_HOME") or os.environ.get("ANDROID_SDK_ROOT")
    if sdk:
        exe = "adb.exe" if os.name == "nt" else "adb"
        candidate = Path(sdk) / "platform-tools" / exe
        if candidate.exists():
            return str(candidate)
    found = shutil.which("adb")
    if not found:
        raise RuntimeError("adb не найден: задайте ANDROID_HOME или добавьте platform-tools в PATH")
    return found


def adb(device_serial: str | None, *args: str, check: bool = True) -> subprocess.CompletedProcess:
    cmd = [adb_path()]
    if device_serial:
        cmd += ["-s", device_serial]
    cmd += list(args)
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", check=check)


def create_driver() -> webdriver.Remote:
    """Создать сессию UiAutomator2 для установленного приложения."""
    options = UiAutomator2Options()
    options.platform_name = PLATFORM_NAME
    options.device_name = DEVICE_NAME
    options.platform_version = PLATFORM_VERSION
    options.automation_name = AUTOMATION_NAME
    options.set_capability("appPackage", APP_PACKAGE)
    if APP_ACTIVITY:
        options.set_capability("appActivity", APP_ACTIVITY)
    if APP_PATH:
        options.set_capability("app", str(Path(APP_PATH).resolve()))
    options.set_capability("noReset", False)
    options.set_capability("fullReset", False)
    options.set_capability("autoGrantPermissions", True)
    options.set_capability("newCommandTimeout", 300)
    return webdriver.Remote(APPIUM_SERVER, options=options)


def device_serial(driver: webdriver.Remote) -> str | None:
    return driver.capabilities.get("deviceUDID") or DEVICE_NAME or None


def clear_app_data(driver: webdriver.Remote) -> None:
    """Полная очистка данных приложения (SharedPreferences 'auth' и Room)."""
    adb(device_serial(driver), "shell", "pm", "clear", APP_PACKAGE)


def terminate_app(driver: webdriver.Remote) -> None:
    driver.terminate_app(APP_PACKAGE)


def activate_app(driver: webdriver.Remote) -> None:
    driver.activate_app(APP_PACKAGE)


def restart_app(driver: webdriver.Remote) -> None:
    terminate_app(driver)
    activate_app(driver)


def set_airplane_mode(driver: webdriver.Remote, enabled: bool) -> None:
    """Включить/выключить авиарежим; для API 30+ используется `cmd connectivity`."""
    serial = device_serial(driver)
    value = "enable" if enabled else "disable"
    result = adb(serial, "shell", "cmd", "connectivity", "airplane-mode", value, check=False)
    if result.returncode != 0:
        adb(serial, "shell", "settings", "put", "global", "airplane_mode_on", "1" if enabled else "0")
        adb(
            serial,
            "shell",
            "am",
            "broadcast",
            "-a",
            "android.intent.action.AIRPLANE_MODE",
            "--es",
            "state",
            "true" if enabled else "false",
        )


def set_locale_en(driver: webdriver.Remote) -> None:
    """Установить EN-локаль приложения (Plan.md §2 — интерфейс проверяется в EN)."""
    serial = device_serial(driver)
    result = adb(
        serial, "shell", "cmd", "locale", "set-app-locales", APP_PACKAGE, "--locales", "en-US",
        check=False,
    )
    if result.returncode != 0:
        adb(serial, "shell", "cmd", "locale", "set-device-locale", "en-US")
