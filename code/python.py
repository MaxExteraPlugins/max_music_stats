def to_signed(val):
    val = int(val) & 0xFFFFFFFF
    return val if val <= 0x7FFFFFFF else val - 0x100000000

# -*- coding: utf-8 -*-
from typing import Any, List, Optional, Dict, Tuple, Set, Union, Callable
import base64
import os
import traceback
import zlib
import threading

from java import jclass, jint, dynamic_proxy
from android.os import Bundle
from org.telegram.messenger import ApplicationLoader, LocaleController, UserConfig, FileLoader, AndroidUtilities
from org.telegram.ui.ActionBar import Theme

from base_plugin import BasePlugin, MethodHook
from client_utils import get_last_fragment, send_document
from android_utils import run_on_ui_thread
from ui.alert import AlertDialogBuilder
from ui.bulletin import BulletinHelper
try:
    from ui.settings import Custom, SimpleSettingFactory
    HAS_CUSTOM_SETTING = True
except Exception:
    HAS_CUSTOM_SETTING = False

import io
import json
import ssl
import time
import urllib.parse
import urllib.request
import hashlib
import re
from datetime import datetime, timedelta, timezone
from java.net import URL, HttpURLConnection

from ui.settings import (
    Input,
    Divider,
    Header,
    Switch,
    Text,
    Selector,
)

__id__ = "max_music_stats"
__name__ = "Max Music Stats"
__description__ = (
    "[RU]: Подробная статистика прослушивания музыки в Telegram: общее время, количество треков, "
    "графики активности за неделю, месяц и год, рекорды и топ песен дня.\n\n"
    "[EN]: Detailed music playback statistics in Telegram: total listening time, track count, "
    "activity charts for week, month, and year, records, and top songs of the day."
)
__author__ = "@itNotMax - @MaxExteraPlugins"
__version__ = "1.4.2"
__icon__ = "MaxExteraPluginsStickers/33"
__min_version__ = "12.10.6"
__app_version__ = ">=12.10.6"

ENTRY_CLASS = "com.exteraplugins.music_stats.Main"
API_BASE = "https://api.music.yandex.net"
DEX_BEGIN = "__DEX_BEGIN__"
DEX_END = "__DEX_END__"


class L:
    app_language: int = 0  # 0=auto, 1=ru, 2=en
    _T = {

        "spotify_title": {
            "ru": "Spotify",
            "en": "Spotify",
        },
        "spotify_status_connected": {
            "ru": "● Подключено",
            "en": "● Connected",
        },
        "status_disabled": {
            "ru": "● Отключено",
            "en": "● Disabled",
        },
        "spotify_status_not_connected": {
            "ru": "● Не подключено",
            "en": "● Not connected",
        },
        "spotify_connected_sub": {
            "ru": "Аккаунт подключен. Синхронизация недавних прослушиваний",
            "en": "Account connected. Syncing recent listening history",
        },
        "spotify_not_connected_sub": {
            "ru": "Войдите в аккаунт Spotify в браузере для синхронизации",
            "en": "Log in to Spotify in browser to sync listening history",
        },
        "spotify_login_btn": {
            "ru": "Войти в Spotify",
            "en": "Log in to Spotify",
        },
        "spotify_login_title": {
            "ru": "Вход в Spotify",
            "en": "Spotify Login",
        },
        "spotify_login_success": {
            "ru": "Spotify успешно подключен!",
            "en": "Spotify connected successfully!",
        },
        "spotify_sync_history_btn": {
            "ru": "Синхронизировать",
            "en": "Sync",
        },
        "spotify_switch_account": {
            "ru": "Сменить",
            "en": "Switch",
        },
        "spotify_sync_startup_label": {
            "ru": "Синхронизировать при запуске",
            "en": "Sync on startup",
        },
        "spotify_sync_title": {
            "ru": "Синхронизация Spotify",
            "en": "Spotify Sync",
        },
        "spotify_no_tracks": {
            "ru": "Недавних треков в Spotify не найдено",
            "en": "No recent tracks found in Spotify",
        },
        "spotify_sync_done": {
            "ru": "Spotify: синхронизировано {0} треков",
            "en": "Spotify: synced {0} tracks",
        },
        "spotify_logout_title": {
            "ru": "Отключить Spotify?",
            "en": "Disconnect Spotify?",
        },
        "spotify_logout_confirm": {
            "ru": "Вы уверены, что хотите удалить токен и отключить Spotify?",
            "en": "Are you sure you want to disconnect Spotify?",
        },
        "spotify_logged_out": {
            "ru": "Spotify отключен",
            "en": "Spotify disconnected",
        },
        "spotify_switch_confirm_title": {
            "ru": "Сменить аккаунт Spotify?",
            "en": "Switch Spotify account?",
        },
        "spotify_switch_confirm_msg": {
            "ru": "Текущая сессия Spotify будет сброшена. Продолжить?",
            "en": "Current Spotify session will be reset. Continue?",
        },
        "spotify_disconnect": {
            "ru": "Отключить",
            "en": "Disconnect",
        },
        "language_title": {
            "ru": "Язык интерфейса",
            "en": "Interface Language",
        },
        "lang_auto": {
            "ru": "Авто",
            "en": "Auto",
        },
        "lang_ru": {
            "ru": "Русский",
            "en": "Russian",
        },
        "lang_en": {
            "ru": "English",
            "en": "English",
        },
        "external_platforms_section": {
            "ru": "Синхронизация",
            "en": "Synchronization",
        },
        "external_platforms_title": {
            "ru": "Сторонние площадки",
            "en": "External Platforms",
        },
        "external_platforms_sub": {
            "ru": "Яндекс Музыка, YouTube Music, Spotify",
            "en": "Yandex Music, YouTube Music, Spotify",
        },
        "external_platforms_desc": {
            "ru": "Подключение и синхронизация истории прослушиваний со сторонних сервисов",
            "en": "Connect and sync listening history from third-party services",
        },
        
        "ym_token_info": {
            "ru": "Токен: {0} (синхронизация за последнюю неделю)",
            "en": "Token: {0} (sync for the last week)",
        },
        "ym_not_connected_sub": {
            "ru": "Подключите токен Яндекс Музыки для синхронизации прослушиваний",
            "en": "Connect Yandex Music token to sync listening history",
        },
        "ytm_connected_sub": {
            "ru": "Аккаунт подключен. Полная история прослушиваний без ограничений",
            "en": "Account connected. Full listening history without limits",
        },
        "ytm_not_connected_sub": {
            "ru": "Войдите в Google аккаунт для синхронизации всей истории YouTube Music",
            "en": "Sign in with Google account to sync all YouTube Music history",
        },
"ym_title": {
            "ru": "Яндекс Музыка",
            "en": "Yandex Music",
        },
        "ym_status_connected": {
            "ru": "● Подключено",
            "en": "● Connected",
        },
        "ym_status_not_connected": {
            "ru": "● Не подключено",
            "en": "● Not connected",
        },
        "ym_token_input_title": {
            "ru": "Токен Яндекс Музыки",
            "en": "Yandex Music Token",
        },
        "ym_token_input_hint": {
            "ru": "Вставьте токен доступа...",
            "en": "Paste access token...",
        },
        "ym_token_saved": {
            "ru": "Токен Яндекс Музыки сохранен",
            "en": "Yandex Music token saved",
        },
        "ym_token_cleared": {
            "ru": "Аккаунт Яндекс Музыки отключен",
            "en": "Yandex Music disconnected",
        },
        "ym_sync_history_btn": {
            "ru": "Синхронизировать",
            "en": "Sync",
        },
        "ytm_title": {
            "ru": "YouTube Music",
            "en": "YouTube Music",
        },
        "ytm_status_connected": {
            "ru": "● Подключено",
            "en": "● Connected",
        },
        "ytm_status_not_connected": {
            "ru": "● Не подключено",
            "en": "● Not connected",
        },
        "ytm_login_btn": {
            "ru": "Войти через Google",
            "en": "Sign in with Google",
        },
        "ytm_switch_account": {
            "ru": "Сменить аккаунт",
            "en": "Switch Account",
        },
        "ytm_logout": {
            "ru": "Выйти",
            "en": "Logout",
        },
        "ytm_logout_confirm": {
            "ru": "Вы уверены, что хотите выйти из YouTube Music?",
            "en": "Are you sure you want to log out of YouTube Music?",
        },
        "ytm_logged_out": {
            "ru": "Сессия YouTube Music завершена",
            "en": "YouTube Music logged out",
        },
        "ytm_sync_history_btn": {
            "ru": "Синхронизировать",
            "en": "Sync",
        },
        "ytm_login_title": {
            "ru": "Авторизация YouTube Music",
            "en": "YouTube Music Login",
        },
        "ytm_login_success": {
            "ru": "YouTube Music успешно подключен!",
            "en": "YouTube Music connected successfully!",
        },
        "ytm_not_authorized_yet": {
            "ru": "Вход еще не выполнен. Завершите авторизацию в окне.",
            "en": "Not signed in yet. Complete authorization in the window.",
        },
        "check_login_done": {
            "ru": "Готово",
            "en": "Done",
        },
        "close": {
            "ru": "Закрыть",
            "en": "Close",
        },
        "save": {
            "ru": "Сохранить",
            "en": "Save",
        },
        "sync_startup_label": {
            "ru": "Синхронизировать при запуске",
            "en": "Sync on startup",
        },
        "sync_finished_ytm": {
            "ru": "Синхронизация YouTube Music завершена!",
            "en": "YouTube Music sync finished!",
        },
        "sync_starting_ytm": {
            "ru": "Загрузка истории YouTube Music...",
            "en": "Loading YouTube Music history...",
        },
        "enter_token": {
            "ru": "Ввести токен",
            "en": "Enter token",
        },
        "change_token": {
            "ru": "Сменить токен",
            "en": "Change token",
        },
        "disconnect": {
            "ru": "Отключить",
            "en": "Disconnect",
        },
        "disconnect_confirm": {
            "ru": "Отключить аккаунт Яндекс Музыки?",
            "en": "Disconnect Yandex Music account?",
        },
        "stats_section": {
            "ru": "Статистика музыки",
            "en": "Music Statistics",
        },
        "open_stats": {
            "ru": "Открыть экран статистики",
            "en": "Open Statistics Screen",
        },
        "open_stats_sub": {
            "ru": "Ударный режим, графики активности, любимые исполнители и рекорды",
            "en": "Streak, activity charts, favorite artists, and records",
        },
        "settings_section": {
            "ru": "Настройки отображения",
            "en": "Display Settings",
        },
        "ui_style_title": {
            "ru": "Стиль дизайна",
            "en": "Design style",
        },
        "ui_style_standard": {
            "ru": "Стандарт",
            "en": "Standard",
        },
        "ui_style_modern": {
            "ru": "Современный",
            "en": "Modern",
        },
        "ignore_accounts": {
            "ru": "Игнорировать аккаунты",
            "en": "Ignore accounts",
        },
        "ignore_accounts_sub": {
            "ru": "Вкл: общая статистика на весь клиент; Выкл: раздельная статистика для каждого аккаунта",
            "en": "On: shared stats for the whole client; Off: separate stats for each account",
        },
        "merge_accounts_title": {
            "ru": "Объединение статистики",
            "en": "Merge Statistics",
        },
        "merge_accounts_msg": {
            "ru": "Вы включили режим единой статистики на весь клиент.\n\nОбъединить ранее собранную статистику со всех ваших аккаунтов в одну общую?",
            "en": "You enabled unified statistics for the entire client.\n\nMerge previously collected statistics from all your accounts into one shared history?",
        },
        "merge_accounts_btn": {
            "ru": "Объединить",
            "en": "Merge",
        },
        "merge_accounts_skip": {
            "ru": "Не объединять",
            "en": "Don't merge",
        },
        "accounts_merged_done": {
            "ru": "Статистика аккаунтов успешно объединена!",
            "en": "Account statistics merged successfully!",
        },
        "show_in_settings": {
            "ru": "Кнопка в меню настроек тг",
            "en": "Button in TG Settings menu",
        },
        "show_in_settings_sub": {
            "ru": "Отображать кнопку «Max Music Stats» на главной странице Telegram",
            "en": "Show 'Max Music Stats' button in the Telegram settings tab",
        },
        "notifications_section": {
            "ru": "Уведомления и события",
            "en": "Notifications & Events",
        },
        "notify_streak": {
            "ru": "Уведомлять об ударном режиме",
            "en": "Notify about streak milestones",
        },
        "notify_streak_sub": {
            "ru": "Анимация и карточка серии при первом запуске музыки за день",
            "en": "Animation and card when streak advances on first play of the day",
        },
        "notify_year_review": {
            "ru": "Уведомлять об итогах года",
            "en": "Notify about Year in Review",
        },
        "notify_year_review_sub": {
            "ru": "Напоминать о доступности персональных итогов прошедшего года",
            "en": "Remind when past year in music review is ready",
        },
        "show_in_settings_restart": {
            "ru": "Перезайдите во вкладку настроек, чтобы увидеть изменения",
            "en": "Reopen settings to see the changes",
        },
        "backup_section": {
            "ru": "Резервная копия",
            "en": "Backup",
        },
        "export_stats": {
            "ru": "Экспорт статистики",
            "en": "Export Statistics",
        },
        "export_stats_sub": {
            "ru": "Сохранить историю в .ms_backup файл",
            "en": "Save stats to .ms_backup file",
        },
        "export_title": {
            "ru": "Экспорт статистики",
            "en": "Export Statistics",
        },
        "export_to_saved": {
            "ru": "В Избранное",
            "en": "Saved Messages",
        },
        "export_to_chat": {
            "ru": "Выбрать чат...",
            "en": "Choose chat...",
        },
        "export_done": {
            "ru": "Файл бэкапа успешно отправлен!",
            "en": "Backup file sent successfully!",
        },
        "export_error": {
            "ru": "Ошибка при экспорте статистики",
            "en": "Error exporting statistics",
        },
        "import_title": {
            "ru": "Импорт статистики",
            "en": "Import Statistics",
        },
        "import_confirm": {
            "ru": "Восстановить историю прослушиваний и рекорды из этого файла? Текущие данные будут объединены.",
            "en": "Restore listening history and records from this file? Current data will be merged.",
        },
        "import_btn": {
            "ru": "Применить",
            "en": "Apply",
        },
        "import_done": {
            "ru": "Статистика успешно восстановлена!",
            "en": "Statistics restored successfully!",
        },
        "import_error": {
            "ru": "Ошибка при чтении или импорте бэкапа",
            "en": "Error reading or importing backup",
        },
        "downloading_file": {
            "ru": "Загрузка файла бэкапа... попробуйте снова",
            "en": "Downloading backup file... try again",
        },
        "actions_section": {
            "ru": "Действия",
            "en": "Actions",
        },
        "reset_stats": {
            "ru": "Сбросить всю статистику",
            "en": "Reset all statistics",
        },
        "reset_stats_sub": {
            "ru": "Очистить накопленную историю прослушиваний и рекорды",
            "en": "Clear all accumulated listening history and records",
        },
        "reset_title": {
            "ru": "Сброс статистики",
            "en": "Reset Statistics",
        },
        "reset_confirm": {
            "ru": "Вы действительно хотите удалить всю историю прослушиваний и рекорды? Это действие нельзя отменить.",
            "en": "Are you sure you want to delete all listening history and records? This action cannot be undone.",
        },
        "reset_btn": {
            "ru": "Сбросить",
            "en": "Reset",
        },
        "cancel": {
            "ru": "Отмена",
            "en": "Cancel",
        },
        "stats_reset_done": {
            "ru": "Статистика музыки успешно сброшена",
            "en": "Music statistics successfully reset",
        },
        "ym_section": {
            "ru": "Яндекс Музыка",
            "en": "Yandex Music",
        },
        "token_label": {
            "ru": "Токен Яндекс Музыки",
            "en": "Yandex Music Token",
        },
        "token_sub": {
            "ru": "OAuth-токен вашего аккаунта Яндекс",
            "en": "OAuth token of your Yandex account",
        },
        "token_not_set": {
            "ru": "Токен не указан",
            "en": "Token is not set",
        },
        "token_saved": {
            "ru": "Токен сохранен ({0})",
            "en": "Token saved ({0})",
        },
        "check_token": {
            "ru": "Проверить токен",
            "en": "Check token",
        },
        "checking_token": {
            "ru": "Проверка токена...",
            "en": "Checking token...",
        },
        "token_valid": {
            "ru": "Токен действителен: {0}",
            "en": "Token is valid: {0}",
        },
        "token_invalid": {
            "ru": "Недействительный токен",
            "en": "Invalid token",
        },
        "token_how_to": {
            "ru": "Как получить токен?",
            "en": "How to get token?",
        },
        "token_get_button": {
            "ru": "Получить токен (ym.marshal.dev)",
            "en": "Get token (ym.marshal.dev)",
        },
        "token_guide_title": {
            "ru": "Получение токена Яндекс Музыки",
            "en": "How to get Yandex Music token",
        },
        "token_guide_text": {
            "ru": "1. Перейдите на сайт https://ym.marshal.dev/token\n2. Войдите в свой Яндекс аккаунт и скопируйте полученный OAuth-токен\n3. Вставьте его в поле настройки токена.",
            "en": "1. Open https://ym.marshal.dev/token\n2. Log into your Yandex account and copy the OAuth token\n3. Paste it into the token field in plugin settings.",
        },
        "open_guide_link": {
            "ru": "Открыть страницу получения токена",
            "en": "Open token webpage",
        },
        "sync_on_startup": {
            "ru": "Синхронизировать при запуске клиента",
            "en": "Sync on client startup",
        },
        "sync_on_startup_sub": {
            "ru": "Собирать новые прослушивания из Яндекс Музыки при каждом запуске",
            "en": "Collect listening data from Yandex Music every time Telegram starts",
        },
        "sync_old_history": {
            "ru": "Синхронизировать старую статистику",
            "en": "Sync old statistics",
        },
        "sync_old_history_sub": {
            "ru": "Разовая загрузка истории (ограничение Яндекса: только за последнюю неделю)",
            "en": "One-time history import (Yandex restriction: last week only)",
        },
        "sync_dialog_title": {
            "ru": "Синхронизация старой статистики",
            "en": "Sync Old Statistics",
        },
        "sync_dialog_msg": {
            "ru": "Найдена история прослушиваний в Яндекс Музыке:\n\n📅 Период: с {0} по {1} ({2} дн.)\n🎵 Доступно треков: ~{3}\n\n⚠️ Ограничение Яндекса: API отдаёт историю только за последнюю неделю (до 7 дней).\n\nСинхронизировать статистику в Max Music Stats?\n(Ранее добавленные треки не будут дублироваться)",
            "en": "Found listening history in Yandex Music:\n\n📅 Period: from {0} to {1} ({2} days)\n🎵 Available tracks: ~{3}\n\n⚠️ Yandex restriction: API only provides history for the last week (up to 7 days).\n\nSync statistics to Max Music Stats?\n(Already imported tracks will not be duplicated)",
        },
        "sync_start_btn": {
            "ru": "Начать синхронизацию",
            "en": "Start Sync",
        },
        "sync_loading": {
            "ru": "Загрузка истории Яндекс Музыки...",
            "en": "Loading Yandex Music history...",
        },
        "sync_empty": {
            "ru": "История прослушиваний в Яндекс Музыке пуста (Яндекс хранит только за последнюю неделю)",
            "en": "Listening history in Yandex Music is empty (Yandex only stores the last week)",
        },
        "sync_finished": {
            "ru": "Синхронизация успешно завершена!",
            "en": "Sync completed successfully!",
        },
        "ym_sync_startup_done": {
            "ru": "Яндекс Музыка: синхронизировано {0} треков",
            "en": "Yandex Music: synced {0} tracks",
        },
        "unknown_artist": {
            "ru": "Неизвестный исполнитель",
            "en": "Unknown Artist",
        },
        "close": {
            "ru": "Закрыть",
            "en": "Close",
        },
        "cancel": {
            "ru": "Отмена",
            "en": "Cancel",
        },
    }

    @classmethod
    def g(cls, key: str, *args) -> str:
        if cls.app_language == 1:
            is_ru = True
        elif cls.app_language == 2:
            is_ru = False
        else:
            try:
                lang = LocaleController.getInstance().getCurrentLocale().getLanguage()
            except Exception:
                lang = "ru"
            is_ru = lang.startswith("ru")
        entry = cls._T.get(key)
        if not entry:
            return key
        val = entry.get("ru", entry.get("en", key)) if is_ru else entry.get("en", key)
        if args:
            try:
                return val.format(*args)
            except Exception:
                return val
        return val


class Dex:
    def __init__(self, ec: str):
        self.ec = ec
        self.clazz = None
        self.loaded = False
        self.loading = False
        self._m = {}

    def load(self):
        if self.loaded or self.loading:
            return
        self.loading = True
        try:
            if self.clazz is None:
                ctx = ApplicationLoader.applicationContext
                if not ctx:
                    raise RuntimeError("Application context is null")
                raw = self._read_payload()
                loader_cls = jclass("dalvik.system.InMemoryDexClassLoader")
                loader = loader_cls(jclass("java.nio.ByteBuffer").wrap(raw), ctx.getClassLoader())
                clazz = loader.loadClass(self.ec)
                self.clazz = clazz
                self._m = {}
                for m in self.clazz.getDeclaredMethods():
                    m.setAccessible(True)
                    name = str(m.getName())
                    if name not in self._m:
                        self._m[name] = []
                    self._m[name].append(m)
            if "load" in self._m:
                self._invoke_best("load")
            self.loaded = True
            self.loading = False
        except Exception:
            self.loading = False
            traceback.print_exc()

    def unload(self):
        try:
            if self.loaded and "unload" in self._m:
                self._invoke_best("unload")
        except Exception:
            traceback.print_exc()
        self.loaded = False

    def call(self, name: str, *args):
        try:
            if not self.loaded:
                self.load()
            if self.loaded and name in self._m:
                return self._invoke_best(name, *args)
        except Exception:
            traceback.print_exc()
        return None

    def _invoke_best(self, name: str, *args):
        methods = self._m.get(name, [])
        for m in methods:
            if len(m.getParameterTypes()) == len(args):
                try:
                    return m.invoke(None, *args)
                except TypeError:
                    return m.invoke(None, list(args))
        if methods:
            try:
                return methods[0].invoke(None, *args)
            except TypeError:
                return methods[0].invoke(None, list(args))
        return None

    def _read_payload(self) -> bytes:
        _dex_b64 = globals().get("_DEX_PAYLOAD")
        if _dex_b64:
            import base64, zlib
            return zlib.decompress(base64.b64decode(_dex_b64))
        with open(__file__, "r", encoding="utf-8") as f:
            t = f.read()
        if "# " + DEX_BEGIN not in t or "# " + DEX_END not in t:
            raise RuntimeError("DEX markers missing in plugin file")
        b = t.split("# " + DEX_BEGIN, 1)[1].split("# " + DEX_END, 1)[0]
        p = "".join(l.strip()[1:].strip() for l in b.splitlines() if l.strip().startswith("#"))
        if not p:
            raise RuntimeError("DEX payload empty")
        return zlib.decompress(base64.b64decode(p))



# ============================================================
# MaxExteraPlugins Shared Author & Channel Subscription Module
# ============================================================
class AuthorChannelHelper:
    CONFIG_URL = "https://raw.githubusercontent.com/MaxExteraPlugins/config/main/links.json"
    GLOBAL_PREFS_NAME = "max_extera_plugins_global"
    HINT_TAG = "mep_sub_hint_cell"

    DEFAULT_LINKS = {
        "channel_username": "MaxExteraPlugins",
        "channel_url": "https://t.me/MaxExteraPlugins",
        "header": {"ru": "MaxExteraPlugins", "en": "MaxExteraPlugins"},
        "buttons": [
            {"title": {"ru": "Канал автора", "en": "Author's Channel"}, "icon": "msg_channel", "url": "https://t.me/MaxExteraPlugins"},
            {"title": {"ru": "Сообщить о баге", "en": "Report a bug"}, "icon": "msg_help", "url": "https://t.me/MaxExteraBot"}
        ]
    }

    _TEXTS = {
        "hint_title": {"ru": "MaxExteraPlugins", "en": "MaxExteraPlugins"},
        "hint_subtitle": {
            "ru": "Вы используете наши плагины — будем рады подписке!",
            "en": "You use our plugins — we'd appreciate your subscription!"
        },
        "settings_channel": {"ru": "Канал автора", "en": "Author's Channel"},
        "settings_bug_report": {"ru": "Сообщить о баге", "en": "Report a bug"}
    }

    @classmethod
    def is_ru(cls) -> bool:
        try:
            from org.telegram.messenger import LocaleController
            lang = str(LocaleController.getInstance().getCurrentLocale().getLanguage() or "").lower()
            return lang in ("ru", "be", "uk", "kk")
        except Exception:
            return True

    @classmethod
    def tr(cls, key: str) -> str:
        entry = cls._TEXTS.get(key, {})
        return entry.get("ru" if cls.is_ru() else "en", entry.get("en", key))

    def __init__(self, plugin, icon_sticker=None):
        self.plugin = plugin
        self.icon_sticker = icon_sticker or getattr(plugin, "__icon__", "MaxExteraPluginsStickers/1")
        self._stopped = False
        self._not_sub_verified = False
        self._recheck_on_resume = False
        self._dialogs_hooks = []

    def _get_global_prefs(self):
        try:
            from org.telegram.messenger import ApplicationLoader
            ctx = ApplicationLoader.applicationContext
            if ctx is not None:
                return ctx.getSharedPreferences(self.GLOBAL_PREFS_NAME, 0)
        except Exception:
            pass
        return None

    def _get_g_bool(self, key: str, default: bool = False) -> bool:
        try:
            prefs = self._get_global_prefs()
            if prefs is not None:
                return bool(prefs.getBoolean(key, default))
        except Exception:
            pass
        return default

    def _set_g_bool(self, key: str, val: bool):
        try:
            prefs = self._get_global_prefs()
            if prefs is not None:
                prefs.edit().putBoolean(key, bool(val)).apply()
        except Exception:
            pass

    def _get_g_long(self, key: str, default: int = 0) -> int:
        try:
            prefs = self._get_global_prefs()
            if prefs is not None:
                return int(prefs.getLong(key, int(default)))
        except Exception:
            pass
        return int(default)

    def _set_g_long(self, key: str, val: int):
        try:
            prefs = self._get_global_prefs()
            if prefs is not None:
                prefs.edit().putLong(key, int(val)).apply()
        except Exception:
            pass

    def _get_g_str(self, key: str, default=None):
        try:
            prefs = self._get_global_prefs()
            if prefs is not None:
                return prefs.getString(key, default)
        except Exception:
            pass
        return default

    def _set_g_str(self, key: str, val: str):
        try:
            prefs = self._get_global_prefs()
            if prefs is not None:
                prefs.edit().putString(key, str(val)).apply()
        except Exception:
            pass

    def _is_globally_dismissed(self) -> bool:
        if self._get_g_bool("sub_card_dismissed", False):
            return True
        try:
            if bool(self.plugin.get_setting("never_show_sub_prompt", False)):
                self._set_g_bool("sub_card_dismissed", True)
                return True
        except Exception:
            pass
        return False

    def _is_globally_subscribed(self) -> bool:
        if self._get_g_bool("sub_was_subscribed", False):
            return True
        try:
            if bool(self.plugin.get_setting("was_subscribed", False)):
                self._set_g_bool("sub_was_subscribed", True)
                return True
        except Exception:
            pass
        return False

    def on_load(self):
        self._stopped = False
        self._not_sub_verified = False
        self._recheck_on_resume = False
        self._load_remote_links_async()
        if not self._is_globally_dismissed() and not self._is_globally_subscribed():
            self._install_dialogs_hooks()
            self._check_initial_subscription_flow()

    def on_event(self, event_type):
        try:
            if self._stopped or not self._recheck_on_resume:
                return
            if self._is_globally_dismissed() or self._is_globally_subscribed():
                self._recheck_on_resume = False
                self._hide_hint_now()
                return
            name = str(event_type).upper()
            if name.endswith("START") or name.endswith("RESUME"):
                self._recheck_on_resume = False
                def _bg_check():
                    try:
                        if self._stopped:
                            return
                        if self.is_subscribed():
                            self._set_g_bool("sub_was_subscribed", True)
                            try:
                                self.plugin.set_setting("was_subscribed", True)
                            except Exception:
                                pass
                            self._not_sub_verified = False
                            self._hide_hint_now()
                    except Exception:
                        pass
                from client_utils import run_on_queue, EXTERNAL_NETWORK_QUEUE
                run_on_queue(_bg_check, EXTERNAL_NETWORK_QUEUE)
        except Exception:
            pass

    def on_unload(self):
        self._stopped = True
        self._unhook_dialogs()

    def is_allowed(self) -> bool:
        return True

    def _get_links(self) -> dict:
        import json
        raw = self._get_g_str("remote_links_cache", None)
        if not raw:
            raw = self.plugin.get_setting("remote_links_cache", None)
        if raw:
            try:
                data = json.loads(str(raw))
                if isinstance(data, dict):
                    return data
            except Exception:
                pass
        return self.DEFAULT_LINKS

    def _load_remote_links_async(self):
        def worker():
            try:
                if self._stopped:
                    return
                import time, urllib.request, json
                now = int(time.time())
                last_ts = self._get_g_long("remote_links_cache_ts", 0)
                if not last_ts:
                    last_ts = int(self.plugin.get_setting("remote_links_cache_ts", 0) or 0)
                cached = self._get_g_str("remote_links_cache", None) or self.plugin.get_setting("remote_links_cache", None)
                if now - last_ts < 21600 and cached:
                    cid = self._get_g_long("resolved_channel_id", 0) or int(self.plugin.get_setting("resolved_channel_id", 0) or 0)
                    if not cid:
                        links = self._get_links()
                        self._resolve_channel_in_telegram(links.get("channel_username", "MaxExteraPlugins"))
                    return
                req = urllib.request.Request(self.CONFIG_URL, headers={"User-Agent": "MaxExteraPlugins"})
                with urllib.request.urlopen(req, timeout=4) as resp:
                    if resp.status == 200 and not self._stopped:
                        data = json.loads(resp.read().decode("utf-8"))
                        if isinstance(data, dict):
                            raw_str = json.dumps(data)
                            self._set_g_str("remote_links_cache", raw_str)
                            self._set_g_long("remote_links_cache_ts", now)
                            try:
                                self.plugin.set_setting("remote_links_cache", raw_str)
                                self.plugin.set_setting("remote_links_cache_ts", now)
                            except Exception:
                                pass
                            self._resolve_channel_in_telegram(data.get("channel_username", "MaxExteraPlugins"))
            except Exception:
                pass
        from client_utils import run_on_queue, EXTERNAL_NETWORK_QUEUE
        run_on_queue(worker, EXTERNAL_NETWORK_QUEUE)

    def _open_url(self, url: str, view=None):
        try:
            from org.telegram.messenger.browser import Browser
            from org.telegram.messenger import ApplicationLoader
            from client_utils import get_last_fragment
            ctx = None
            if view is not None:
                ctx = view.getContext()
            if ctx is None:
                frag = get_last_fragment()
                if frag is not None:
                    ctx = frag.getParentActivity()
            if ctx is None:
                ctx = ApplicationLoader.applicationContext
            Browser.openUrl(ctx, url)
        except Exception:
            pass

    def _resolve_channel_in_telegram(self, username: str):
        try:
            from org.telegram.messenger import UserConfig, MessagesController
            from org.telegram.tgnet import TLRPC, ConnectionsManager
            from client_utils import RequestCallback
            clean_user = str(username or "").lstrip("@")
            if not clean_user:
                return
            acc = int(UserConfig.selectedAccount)
            mc = MessagesController.getInstance(acc)
            if not mc:
                return
            req = TLRPC.TL_contacts_resolveUsername()
            req.username = clean_user
            helper_ref = self
            def _on_resolved(response, error):
                try:
                    if helper_ref._stopped or error is not None or response is None:
                        return
                    chats = getattr(response, "chats", None)
                    if chats is not None and chats.size() > 0:
                        try:
                            MessagesController.getInstance(acc).putChats(chats, False)
                        except Exception:
                            pass
                        c = chats.get(0)
                        cid = int(getattr(c, "id", 0) or 0)
                        if cid > 0:
                            helper_ref._set_g_long("resolved_channel_id", cid)
                            try:
                                helper_ref.plugin.set_setting("resolved_channel_id", cid)
                            except Exception:
                                pass
                except Exception:
                    pass
            ConnectionsManager.getInstance(acc).sendRequest(req, RequestCallback(_on_resolved, acc))
        except Exception:
            pass

    def is_subscribed(self) -> bool:
        try:
            from org.telegram.messenger import UserConfig, MessagesController, MessagesStorage
            from java.lang import Long as JLong
            links = self._get_links()
            target = str(links.get("channel_username", "MaxExteraPlugins") or "MaxExteraPlugins").lower().lstrip("@")
            saved_cid = self._get_g_long("resolved_channel_id", 0) or int(self.plugin.get_setting("resolved_channel_id", 0) or 0)

            for acc in range(UserConfig.MAX_ACCOUNT_COUNT):
                try:
                    uconf = UserConfig.getInstance(acc)
                    if not uconf.isClientActivated():
                        continue

                    mc = MessagesController.getInstance(acc)
                    storage = MessagesStorage.getInstance(acc)

                    # 1. In-memory check by resolved_channel_id
                    if saved_cid and mc is not None:
                        try:
                            c = mc.getChat(JLong(saved_cid))
                            if c is not None:
                                left = bool(getattr(c, "left", True))
                                kicked = bool(getattr(c, "kicked", False))
                                if not left and not kicked:
                                    return True
                        except Exception:
                            pass

                    # 2. In-memory check by username
                    if mc is not None:
                        try:
                            chat = mc.getUserOrChat(target)
                            if chat is not None:
                                cid = int(getattr(chat, "id", 0) or 0)
                                if cid and not saved_cid:
                                    saved_cid = cid
                                    self._set_g_long("resolved_channel_id", cid)
                                    try:
                                        self.plugin.set_setting("resolved_channel_id", cid)
                                    except Exception:
                                        pass
                                left = bool(getattr(chat, "left", True))
                                kicked = bool(getattr(chat, "kicked", False))
                                if not left and not kicked:
                                    return True
                        except Exception:
                            pass

                    # 3. In-memory dialogs check
                    if mc is not None:
                        try:
                            dialog_lists = []
                            d_chan = getattr(mc, "dialogsChannelsOnly", None)
                            if d_chan is not None and d_chan.size() > 0:
                                dialog_lists.append(d_chan)
                            d_all = mc.getAllDialogs() if hasattr(mc, "getAllDialogs") else getattr(mc, "allDialogs", None)
                            if d_all is not None and d_all.size() > 0:
                                dialog_lists.append(d_all)

                            for d_list in dialog_lists:
                                limit = min(d_list.size(), 300)
                                for i in range(limit):
                                    d = d_list.get(i)
                                    did = getattr(d, "id", 0)
                                    if did < 0:
                                        cid = -did
                                        if saved_cid and cid == saved_cid:
                                            c = mc.getChat(JLong(cid))
                                            if c is not None:
                                                left = bool(getattr(c, "left", True))
                                                kicked = bool(getattr(c, "kicked", False))
                                                if not left and not kicked:
                                                    return True
                                        else:
                                            c = mc.getChat(JLong(cid))
                                            if c is not None:
                                                uname = str(getattr(c, "username", "") or "").lower()
                                                if uname == target:
                                                    if not saved_cid:
                                                        saved_cid = cid
                                                        self._set_g_long("resolved_channel_id", cid)
                                                        try:
                                                            self.plugin.set_setting("resolved_channel_id", cid)
                                                        except Exception:
                                                            pass
                                                    left = bool(getattr(c, "left", True))
                                                    kicked = bool(getattr(c, "kicked", False))
                                                    if not left and not kicked:
                                                        return True
                        except Exception:
                            pass

                    # 4. Storage check (SQLite on disk)
                    if storage is not None and saved_cid:
                        try:
                            if storage.containsLocalDialog(JLong(-saved_cid)):
                                c_sync = storage.getChatSync(JLong(saved_cid))
                                if c_sync is not None:
                                    left = bool(getattr(c_sync, "left", True))
                                    kicked = bool(getattr(c_sync, "kicked", False))
                                    if not left and not kicked:
                                        return True
                                else:
                                    return True
                        except Exception:
                            pass

                        try:
                            db = storage.getDatabase()
                            if db is not None:
                                cur = db.queryFinalized("SELECT did FROM dialogs WHERE did = ?", [JLong(-saved_cid)])
                                if cur is not None:
                                    has_row = bool(cur.next())
                                    cur.dispose()
                                    if has_row:
                                        return True
                        except Exception:
                            pass
                except Exception:
                    pass
        except Exception:
            pass
        return False

    def _build_author_items(self):
        from ui.settings import Header, Text
        links = self._get_links()
        buttons_config = links.get("buttons")

        author_items = []
        if isinstance(buttons_config, list):
            for btn in buttons_config:
                if not isinstance(btn, dict):
                    continue
                raw_url = btn.get("url")
                if isinstance(raw_url, dict):
                    keys = [
                        getattr(self.plugin, "id", None),
                        globals().get("__id__", None),
                        globals().get("__name__", None),
                        self.plugin.__class__.__name__
                    ]
                    keys += [k.lower() for k in keys if isinstance(k, str)]
                    resolved_url = ""
                    for k in keys:
                        if k and k in raw_url:
                            resolved_url = str(raw_url[k] or "").strip()
                            if resolved_url:
                                break
                    url = resolved_url
                elif isinstance(raw_url, str):
                    url = raw_url.strip()
                else:
                    url = ""

                if not url:
                    continue

                title_data = btn.get("title")
                if isinstance(title_data, dict):
                    title = title_data.get("ru" if self.is_ru() else "en") or title_data.get("en") or title_data.get("ru") or ""
                elif isinstance(title_data, str) and title_data:
                    title = title_data
                else:
                    title = btn.get("title_ru" if self.is_ru() else "title_en") or btn.get("title_ru") or btn.get("title_en") or ""

                if not title:
                    continue
                icon = str(btn.get("icon") or "msg_channel").strip()

                def make_click(u):
                    return lambda v=None: self._open_url(u, v)

                author_items.append(Text(text=title, icon=icon, on_click=make_click(url)))
        else:
            for k, text_key, icon_name in [
                ("channel_url", "settings_channel", "msg_channel"),
                ("bug_report_url", "settings_bug_report", "msg_help")
            ]:
                u = str(links.get(k) or "").strip()
                if u:
                    author_items.append(Text(text=self.tr(text_key), icon=icon_name, on_click=lambda v=None, target_u=u: self._open_url(target_u, v)))

        hdr = links.get("header") or "MaxExteraPlugins"
        if isinstance(hdr, dict):
            hdr_text = hdr.get("ru" if self.is_ru() else "en") or hdr.get("ru") or hdr.get("en") or "MaxExteraPlugins"
        else:
            hdr_text = str(hdr)
        return hdr_text, author_items

    def append_settings(self, original_items=None) -> list:
        from ui.settings import Header, Divider

        if original_items and any(getattr(x, "text", "") == "MaxExteraPlugins" for x in original_items if type(x).__name__ == "Header"):
            return original_items

        hdr_text, author_items = self._build_author_items()
        res = list(original_items) if original_items else []
        if author_items:
            if res and type(res[-1]).__name__ != "Divider":
                res.append(Divider())
            res.append(Header(text=hdr_text))
            res.extend(author_items)
        return res

    def prepend_settings(self, original_items=None) -> list:
        return self.append_settings(original_items)

    def _is_main_dialogs_screen(self, fragment) -> bool:
        try:
            if fragment is None:
                return False
            if str(fragment.getClass().getName()) != "org.telegram.ui.DialogsActivity":
                return False
            from hook_utils import get_private_field
            try:
                fid = get_private_field(fragment, "folderId")
                if fid is not None and int(fid) != 0:
                    return False
            except Exception:
                pass
            try:
                only_sel = get_private_field(fragment, "onlySelect")
                if bool(only_sel):
                    return False
            except Exception:
                pass
            return True
        except Exception:
            return False

    def _get_current_dialogs_fragment(self):
        try:
            from java import jclass
            LaunchActivity = jclass("org.telegram.ui.LaunchActivity")
            if hasattr(LaunchActivity, "getLastFragmentIncludeMainTabs"):
                f = LaunchActivity.getLastFragmentIncludeMainTabs()
                if f is not None and self._is_main_dialogs_screen(f):
                    return f
        except Exception:
            pass
        try:
            from client_utils import get_last_fragment
            f = get_last_fragment()
            if f is not None and self._is_main_dialogs_screen(f):
                return f
        except Exception:
            pass
        return None

    def _install_dialogs_hooks(self):
        if self._dialogs_hooks:
            return
        try:
            from hook_utils import find_class
            from base_plugin import MethodHook
            hook_all = getattr(self.plugin, "hook_all_methods", None)
            if hook_all is None:
                return
            dialogs_clazz = find_class("org.telegram.ui.DialogsActivity")
            if dialogs_clazz is None:
                return
            helper_ref = self

            class _MepDialogsHook(MethodHook):
                def after_hooked_method(self, param):
                    try:
                        if helper_ref._stopped or not helper_ref._not_sub_verified:
                            return
                        if helper_ref._is_globally_dismissed() or helper_ref._is_globally_subscribed():
                            helper_ref._hide_hint_on_fragment(param.thisObject)
                            return
                        helper_ref._show_hint_on_fragment(param.thisObject)
                    except Exception:
                        pass

            h_cls = _MepDialogsHook()
            for mname in ("onResume", "onBecomeFullyVisible"):
                try:
                    uh = hook_all(dialogs_clazz, mname, h_cls)
                    if uh is not None:
                        if isinstance(uh, (list, tuple, set)):
                            self._dialogs_hooks.extend([h for h in uh if h is not None])
                        else:
                            self._dialogs_hooks.append(uh)
                except Exception:
                    pass
        except Exception:
            pass

    def _unhook_dialogs(self):
        unhook = getattr(self.plugin, "unhook_method", None)
        if unhook is not None:
            for h in self._dialogs_hooks:
                try:
                    unhook(h)
                except Exception:
                    pass
        self._dialogs_hooks = []

    def _dismiss_hint_forever(self, top_panel, cell):
        self._set_g_bool("sub_card_dismissed", True)
        self._not_sub_verified = False
        self._recheck_on_resume = False
        self._unhook_dialogs()
        try:
            from android.view import View
            if top_panel is not None and cell is not None:
                if hasattr(top_panel, "setViewVisible"):
                    top_panel.setViewVisible(cell, False)
                else:
                    cell.setVisibility(View.GONE)
        except Exception:
            pass

    def _hide_hint_on_fragment(self, fragment):
        try:
            if fragment is None:
                return
            from hook_utils import get_private_field
            from android.view import View
            top_panel = get_private_field(fragment, "topPanelLayout")
            if top_panel is None:
                return
            cell = top_panel.findViewWithTag(self.HINT_TAG)
            if cell is not None:
                if hasattr(top_panel, "setViewVisible"):
                    top_panel.setViewVisible(cell, False)
                else:
                    cell.setVisibility(View.GONE)
        except Exception:
            pass

    def _hide_hint_now(self):
        def _ui():
            try:
                self._hide_hint_on_fragment(self._get_current_dialogs_fragment())
            except Exception:
                pass
        try:
            from android_utils import run_on_ui_thread
            run_on_ui_thread(_ui)
        except Exception:
            pass

    def _show_hint_on_fragment(self, fragment):
        try:
            if self._stopped or not self._is_main_dialogs_screen(fragment):
                return
            if self._is_globally_dismissed() or self._is_globally_subscribed():
                self._hide_hint_on_fragment(fragment)
                return
            from hook_utils import get_private_field
            from android.view import View
            top_panel = get_private_field(fragment, "topPanelLayout")
            if top_panel is None:
                return

            cell = None
            try:
                cell = top_panel.findViewWithTag(self.HINT_TAG)
            except Exception:
                cell = None

            if cell is not None:
                try:
                    if cell.getVisibility() == View.VISIBLE:
                        return
                except Exception:
                    pass

            if cell is None:
                from hook_utils import find_class
                from android_utils import OnClickListener
                hint_cls = find_class("org.telegram.ui.Cells.DialogsHintCell")
                if hint_cls is None:
                    return
                ctx = top_panel.getContext()
                if ctx is None:
                    return
                cell = hint_cls(ctx)
                try:
                    cell.setTag(self.HINT_TAG)
                except Exception:
                    pass
                try:
                    from org.telegram.ui.ActionBar import Theme
                    cell.setBackground(Theme.getSelectorDrawable(False))
                except Exception:
                    pass
                top_panel.addView(cell)

            title = self.tr("hint_title")
            sub = self.tr("hint_subtitle")
            try:
                cell.setText(title, sub, False, False)
            except Exception:
                try:
                    cell.setText(title, sub)
                except Exception:
                    pass

            from android_utils import OnClickListener
            links = self._get_links()
            url = str(links.get("channel_url") or "https://t.me/MaxExteraPlugins")

            def _on_click(v):
                self._recheck_on_resume = True
                self._open_url(url, v)

            def _on_close(v):
                self._dismiss_hint_forever(top_panel, cell)

            cell.setOnClickListener(OnClickListener(_on_click))
            try:
                cell.setOnCloseListener(OnClickListener(_on_close))
            except Exception:
                pass
            try:
                cell.updateColors()
            except Exception:
                pass
            try:
                if hasattr(top_panel, "setViewVisible"):
                    top_panel.setViewVisible(cell, True)
                else:
                    cell.setVisibility(View.VISIBLE)
            except Exception:
                pass
        except Exception:
            pass

    def _check_initial_subscription_flow(self):
        def flow():
            try:
                if self._stopped or self._is_globally_dismissed() or self._is_globally_subscribed():
                    return
                if self.is_subscribed():
                    self._set_g_bool("sub_was_subscribed", True)
                    try:
                        self.plugin.set_setting("was_subscribed", True)
                    except Exception:
                        pass
                    self._unhook_dialogs()
                    return
                if self._stopped or self._is_globally_dismissed():
                    return
                self._not_sub_verified = True
                def _ui():
                    try:
                        if self._stopped or self._is_globally_dismissed() or self._is_globally_subscribed():
                            return
                        frag = self._get_current_dialogs_fragment()
                        if frag is not None:
                            self._show_hint_on_fragment(frag)
                    except Exception:
                        pass
                from android_utils import run_on_ui_thread
                run_on_ui_thread(_ui)
            except Exception:
                pass
        from client_utils import run_on_queue, EXTERNAL_NETWORK_QUEUE
        run_on_queue(flow, EXTERNAL_NETWORK_QUEUE, 1500)



class _OrderedIdSet:
    """Thread-safe insertion-ordered set for synced track/play IDs."""

    def __init__(self, initial=None):
        self._lock = threading.RLock()
        self._data = {}
        if initial:
            for item in initial:
                self._data[item] = None

    def __contains__(self, item):
        with self._lock:
            return item in self._data

    def __len__(self):
        with self._lock:
            return len(self._data)

    def __bool__(self):
        with self._lock:
            return bool(self._data)

    def __iter__(self):
        with self._lock:
            return iter(list(self._data.keys()))

    def add(self, item):
        with self._lock:
            self._data[item] = None

    def update(self, items):
        with self._lock:
            for item in items:
                self._data[item] = None

    def clear(self):
        with self._lock:
            self._data.clear()

    def snapshot(self) -> list:
        with self._lock:
            return list(self._data.keys())


class MusicStats(BasePlugin):

    def on_app_event(self, event_type):
        if hasattr(self, "_author_helper"):
            self._author_helper.on_event(event_type)

    def __init__(self):
        super().__init__()
        self.dex = Dex(ENTRY_CLASS)
        self._unhooks = []
        self._synced_ids_lock = threading.RLock()
        self._ym_synced_ids = _OrderedIdSet()
        self._synced_track_ids = self._ym_synced_ids

    def on_plugin_load(self):
        self._author_helper = AuthorChannelHelper(self, icon_sticker=globals().get("__icon__", "MaxExteraPluginsStickers/1"))
        self._author_helper.on_load()
        self._unloaded = False
        self._init_stop = threading.Event()
        self.log("music_stats: plugin loaded (deferred init)")
        threading.Thread(target=self._deferred_init, name="MS-init", daemon=True).start()

    def _deferred_init(self):
        if self._init_stop.is_set() or getattr(self, "_unloaded", False):
            return
        try:
            self.dex.load()
        except Exception as e:
            self.log(f"DEX load error: {e}")
        if self._init_stop.is_set() or getattr(self, "_unloaded", False):
            return
        with self._synced_ids_lock:
            self._ym_synced_ids = self._load_synced_ids()
            self._synced_track_ids = self._ym_synced_ids
        self._update_service_sync_prefs()
        try:
            Runnable = jclass("java.lang.Runnable")
            plugin = self
            class SyncAllProxy(dynamic_proxy(Runnable)):
                def run(self):
                    plugin._run_force_sync_all()
            self.dex.call("pyRegisterSyncAllCallback", SyncAllProxy())
        except Exception as e:
            self.log(f"Register sync all callback error: {e}")
        try:
            Runnable = jclass("java.lang.Runnable")
            plugin = self
            class OpenPlatformsProxy(dynamic_proxy(Runnable)):
                def run(self):
                    plugin._open_external_platforms_dialog()
            self.dex.call("pyRegisterOpenExternalPlatformsCallback", OpenPlatformsProxy())
        except Exception as e:
            self.log(f"Register open platforms callback error: {e}")
        self._schedule_startup_ym_sync()
        self._schedule_startup_ytm_sync()
        self._schedule_startup_spotify_sync()
        self._install_open_hook()
        try:
            self.dex.call("pySetNotifyStreak", bool(self.get_setting("notify_streak", True)))
            self.dex.call("pySetNotifyYearReview", bool(self.get_setting("notify_year_review", True)))
            ign = self.get_setting("ignore_accounts", None)
            if ign is None:
                old_sep = self.get_setting("separate_accounts", None)
                if old_sep is not None:
                    ign = not bool(old_sep)
                    self.set_setting("ignore_accounts", ign)
                else:
                    ign = True
                    self.set_setting("ignore_accounts", True)
            self.dex.call("pySetIgnoreAccounts", bool(ign))
            self.dex.call("pySetUiStyle", jint(int(self.get_setting("ui_style", 0) or 0)))
            lang_val = int(self.get_setting("app_language", 0) or 0)
            L.app_language = lang_val
            try:
                from org.telegram.messenger import ApplicationLoader
                if ApplicationLoader.applicationContext:
                    ApplicationLoader.applicationContext.getSharedPreferences("music_stats_prefs", 0).edit().putInt("app_language", lang_val).apply()
            except Exception:
                pass
            self.dex.call("pySetLanguage", jint(lang_val))
        except Exception as e:
            self.log(f"Sync settings error: {e}")
        try:
            timer = threading.Timer(4.0, lambda: run_on_ui_thread(self._check_year_review_startup_popup) if not getattr(self, "_unloaded", False) else None)
            timer.daemon = True
            timer.start()
        except Exception as e:
            self.log(f"Timer error: {e}")

    def on_plugin_unload(self):
        self._unloaded = True
        if hasattr(self, "_init_stop") and self._init_stop is not None:
            self._init_stop.set()
        if hasattr(self, "_author_helper"):
            self._author_helper.on_unload()
        self.log("music_stats: plugin unloaded")
        for u in self._unhooks:
            try:
                u.unhook()
            except Exception:
                pass
        self._unhooks.clear()
        self.dex.unload()

    def _install_open_hook(self):
        plugin = self
        class OpenForViewHook(MethodHook):
            def before_hooked_method(hook_self, param):
                try:
                    args = param.args
                    if args is None or len(args) == 0:
                        return
                    arg0 = args[0]
                    if arg0 is None:
                        return
                    cls_name = str(arg0.getClass().getName())
                    if "MessageObject" in cls_name:
                        fn = str(arg0.getFileName())
                        if fn.endswith(".ms_backup"):
                            param.setResult(True)
                            run_on_ui_thread(lambda: plugin._handle_backup_file(arg0))
                            return
                    elif "File" in cls_name:
                        fn = str(arg0.getName())
                        if fn.endswith(".ms_backup"):
                            param.setResult(True)
                            run_on_ui_thread(lambda: plugin._handle_backup_file_from_path(str(arg0.getAbsolutePath())))
                            return
                except Exception as ex:
                    plugin.log(f"openForView hook error: {ex}")

        try:
            AU_cls = jclass("org.telegram.messenger.AndroidUtilities").getClass()
            for m in AU_cls.getDeclaredMethods():
                if str(m.getName()) == "openForView":
                    m.setAccessible(True)
                    u = self.hook_method(m, OpenForViewHook())
                    if u:
                        self._unhooks.append(u)
        except Exception as e:
            self.log(f"openForView hook install error: {e}")

    def _handle_backup_file_from_path(self, fpath: str):
        try:
            with open(fpath, "r", encoding="utf-8") as bf:
                content = bf.read()
            if not content:
                BulletinHelper.show_error(L.g("import_error"))
                return
            self._show_import_confirm(content)
        except Exception as e:
            self.log(f"handle_backup_file_from_path error: {e}")
            BulletinHelper.show_error(L.g("import_error"))

    def _handle_backup_file(self, message):
        try:
            doc = message.getDocument()
            if doc is None:
                return
            acc = int(UserConfig.selectedAccount)
            fl = FileLoader.getInstance(acc)
            f = fl.getPathToAttach(doc)
            if f is None or not f.exists():
                try:
                    f = fl.getPathToMessage(message.messageOwner)
                except Exception:
                    f = None
            if f is None or not f.exists():
                fl.loadFile(doc, message, 1, 0)
                BulletinHelper.show_info(L.g("downloading_file"))
                return

            with open(str(f.getAbsolutePath()), "r", encoding="utf-8") as bf:
                content = bf.read()
            if not content:
                BulletinHelper.show_error(L.g("import_error"))
                return

            self._show_import_confirm(content)
        except Exception as e:
            self.log(f"handle_backup_file error: {e}\n{traceback.format_exc()}")
            BulletinHelper.show_error(L.g("import_error"))

    def _show_import_confirm(self, content: str):
        act = None
        try:
            frag = get_last_fragment()
            if frag:
                act = frag.getParentActivity()
        except Exception:
            pass
        if not act:
            try:
                from org.telegram.ui import LaunchActivity
                act = LaunchActivity.instance
            except Exception:
                pass
        if not act:
            return

        def on_apply(dlg, which):
            try:
                dlg.dismiss()
            except Exception:
                pass
            try:
                ok = self.dex.call("pyImportStats", content)
                if ok:
                    BulletinHelper.show_success(L.g("import_done"))
                else:
                    BulletinHelper.show_error(L.g("import_error"))
            except Exception as ex:
                self.log(f"Import error: {ex}")
                BulletinHelper.show_error(L.g("import_error"))

        def on_cancel(dlg, which):
            try:
                dlg.dismiss()
            except Exception:
                pass

        builder = AlertDialogBuilder(act)
        builder.set_title(L.g("import_title"))
        builder.set_message(L.g("import_confirm"))
        builder.set_positive_button(L.g("import_btn"), on_apply)
        builder.set_negative_button(L.g("cancel"), on_cancel)
        builder.show()

    def _export_to_peer(self, peer_id: int):
        def _bg():
            try:
                data_json = self.dex.call("pyExportStats")
                if not data_json:
                    self.log("pyExportStats returned null or empty")
                    run_on_ui_thread(lambda: BulletinHelper.show_error(L.g("export_error")))
                    return
                cache_dir = str(ApplicationLoader.applicationContext.getCacheDir().getAbsolutePath())
                export_dir = os.path.join(cache_dir, "music_stats_export")
                os.makedirs(export_dir, exist_ok=True)
                import datetime
                dt_str = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
                file_path = os.path.join(export_dir, f"music_stats_{dt_str}.ms_backup")
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(str(data_json))
                send_document(int(peer_id), file_path)
                run_on_ui_thread(lambda: BulletinHelper.show_success(L.g("export_done")))
            except Exception as e:
                self.log(f"Export error: {e}\n{traceback.format_exc()}")
                run_on_ui_thread(lambda: BulletinHelper.show_error(L.g("export_error")))
        threading.Thread(target=_bg, daemon=True).start()

    def _open_chat_picker(self):
        try:
            frag = get_last_fragment()
            if not frag:
                return

            DA = jclass("org.telegram.ui.DialogsActivity")
            DelCls = jclass("org.telegram.ui.DialogsActivity$DialogsActivityDelegate")

            args = Bundle()
            args.putBoolean("onlySelect", True)
            args.putBoolean("canSelectTopics", True)
            args.putBoolean("checkCanWrite", True)
            args.putBoolean("resetDelegate", True)
            act = DA(args)

            plugin = self

            class PickerDelegate(dynamic_proxy(DelCls)):
                def didSelectDialogs(s_self, dialogs_act, dids, message, b1, b2, i1, i2, topics_frag):
                    try:
                        if dids and dids.size() > 0:
                            first = dids.get(0)
                            if hasattr(first, "dialogId"):
                                chosen_id = int(first.dialogId)
                            else:
                                chosen_id = int(first)
                            run_on_ui_thread(lambda: plugin._export_to_peer(chosen_id))
                    except Exception as e:
                        plugin.log(f"didSelectDialogs error: {e}")
                    finally:
                        try:
                            if topics_frag is not None:
                                topics_frag.finishFragment()
                        except Exception:
                            pass
                        try:
                            if dialogs_act is not None:
                                dialogs_act.finishFragment()
                        except Exception:
                            pass
                    return True

                def canSelectStories(s_self):
                    return False

                def didSelectStories(s_self, fragment):
                    return False

            act.setDelegate(PickerDelegate())
            frag.presentFragment(act)
        except Exception as e:
            self.log(f"open_chat_picker error: {e}\n{traceback.format_exc()}")

    def _on_export_click(self, view=None, *args, **kwargs):
        act = None
        if view is not None:
            try:
                act = view.getContext()
            except Exception:
                pass
        if not act:
            try:
                frag = get_last_fragment()
                if frag:
                    act = frag.getParentActivity()
            except Exception:
                pass
        if not act:
            return

        def on_saved(dlg, which):
            try:
                dlg.dismiss()
            except Exception:
                pass
            try:
                acc = int(UserConfig.selectedAccount)
                my_id = int(UserConfig.getInstance(acc).getClientUserId())
                self._export_to_peer(my_id)
            except Exception as e:
                self.log(f"Saved messages export error: {e}")

        def on_choose_chat(dlg, which):
            try:
                dlg.dismiss()
            except Exception:
                pass
            self._open_chat_picker()

        builder = AlertDialogBuilder(act)
        builder.set_title(L.g("export_title"))
        builder.set_positive_button(L.g("export_to_saved"), on_saved)
        builder.set_negative_button(L.g("export_to_chat"), on_choose_chat)
        builder.show()

    def _on_ui_style_change(self, val):
        try:
            style_idx = int(val) if val is not None else 0
            self.dex.call("pySetUiStyle", jint(style_idx))
            self.set_setting("ui_style", style_idx)
        except Exception as e:
            self.log(f"UI style change error: {e}")

    def _on_ignore_accounts_change(self, value: bool):
        plugin = self
        val = bool(value)
        if val:
            has_data = False
            try:
                has_data = bool(self.dex.call("pyHasSeparateAccountData"))
            except Exception as e:
                self.log(f"Check separate data error: {e}")

            if has_data:
                def _do_merge(*a, **k):
                    try:
                        plugin.dex.call("pyMergeAllAccountsData")
                        plugin.dex.call("pySetIgnoreAccounts", True)
                        plugin.set_setting("ignore_accounts", True)
                        run_on_ui_thread(lambda: BulletinHelper.show_info(L.g("accounts_merged_done")))
                    except Exception as ex:
                        plugin.log(f"Merge accounts error: {ex}")
                        run_on_ui_thread(lambda: BulletinHelper.show_error(str(ex)))

                def _do_skip(*a, **k):
                    try:
                        plugin.dex.call("pySetIgnoreAccounts", True)
                        plugin.set_setting("ignore_accounts", True)
                    except Exception as ex:
                        plugin.log(f"Set ignore accounts error: {ex}")

                def _do_cancel(*a, **k):
                    plugin.set_setting("ignore_accounts", False)
                    try:
                        frag = get_last_fragment()
                        if frag and hasattr(frag, "getListView"):
                            lv = frag.getListView()
                            if lv and lv.getAdapter():
                                lv.getAdapter().notifyDataSetChanged()
                    except Exception:
                        pass

                run_on_ui_thread(lambda: self._show_merge_confirm_dialog(_do_merge, _do_skip, _do_cancel))
                return

        try:
            self.dex.call("pySetIgnoreAccounts", val)
            self.set_setting("ignore_accounts", val)
        except Exception as e:
            self.log(f"ignore accounts change error: {e}")

    def _show_merge_confirm_dialog(self, on_merge, on_skip, on_cancel):
        try:
            act = None
            last_frag = get_last_fragment()
            if last_frag:
                act = last_frag.getParentActivity()
            builder = AlertDialogBuilder(act) if act else AlertDialogBuilder()
            builder.set_title(L.g("merge_accounts_title"))
            builder.set_message(L.g("merge_accounts_msg"))
            builder.set_positive_button(L.g("merge_accounts_btn"), on_merge)
            builder.set_negative_button(L.g("merge_accounts_skip"), on_skip)
            builder.show()
        except Exception as e:
            self.log(f"Show merge dialog error: {e}")
            if on_skip:
                on_skip()

    def create_settings(self):
        try:
            items = self._inner_create_settings()
        except Exception:
            items = []
        if hasattr(self, '_author_helper'):
            return self._author_helper.append_settings(items)
        return items

    def _inner_create_settings(self):
        items: List[Any] = []

        # Section 0: Channel Card at the very top
        if HAS_CUSTOM_SETTING:
            items.append(self._get_channel_card_factory())
        else:
            items.append(
                Text(
                    text="Max Extera Plugins",
                    subtext="@MaxExteraPlugins",
                    icon="msg_channel",
                    on_click=lambda view=None, *a, **k: self._open_channel(view),
                )
            )

        # Section 1: Music Statistics Screen
        items.append(Header(text=L.g("stats_section")))
        items.append(
            Text(
                text=L.g("open_stats"),
                icon="msg_voice_unmuted",
                on_click=lambda view=None, *a, **k: self._open_stats(view),
            )
        )

        items.append(Divider())

        # Section 2: Display & Account Settings
        items.append(Header(text=L.g("settings_section")))
        items.append(
            Selector(
                key="app_language",
                text=L.g("language_title"),
                default=0,
                items=[L.g("lang_auto"), L.g("lang_ru"), L.g("lang_en")],
                icon="msg_language",
                on_change=lambda v: self._on_app_language_change(v),
            )
        )
        items.append(
            Switch(
                key="ignore_accounts",
                text=L.g("ignore_accounts"),
                default=True,
                subtext=L.g("ignore_accounts_sub"),
                icon="msg_contacts",
                on_change=lambda v: self._on_ignore_accounts_change(v),
            )
        )
        items.append(
            Switch(
                key="show_in_settings",
                text=L.g("show_in_settings"),
                default=True,
                subtext=L.g("show_in_settings_sub"),
                on_change=lambda v: self._on_show_in_settings_change(v),
            )
        )

        items.append(Divider())

        # Section 3: Notifications & Events
        items.append(Header(text=L.g("notifications_section")))
        items.append(
            Switch(
                key="notify_streak",
                text=L.g("notify_streak"),
                default=True,
                subtext=L.g("notify_streak_sub"),
                icon="msg_reactions2",
                on_change=lambda v: self._on_notify_streak_change(v),
            )
        )
        items.append(
            Switch(
                key="notify_year_review",
                text=L.g("notify_year_review"),
                default=True,
                subtext=L.g("notify_year_review_sub"),
                icon="msg_voice_unmuted",
                on_change=lambda v: self._on_notify_year_review_change(v),
            )
        )


        items.append(Divider())

        # Section: External Platforms
        items.append(Header(text=L.g("external_platforms_section")))
        items.append(
            Text(
                text=L.g("external_platforms_title"),
                subtext=L.g("external_platforms_sub"),
                icon="msg_retry",
                on_click=lambda view=None, *a, **k: self._open_external_platforms_dialog(view),
            )
        )

        items.append(Divider())

        # Section 3: Backup & Export
        items.append(Header(text=L.g("backup_section")))
        items.append(
            Text(
                text=L.g("export_stats"),
                subtext=L.g("export_stats_sub"),
                icon="msg_saved",
                on_click=lambda view=None, *a, **k: self._on_export_click(view),
            )
        )

        items.append(Divider())

        # Section 4: Actions
        items.append(Header(text=L.g("actions_section")))
        items.append(
            Text(
                text=L.g("reset_stats"),
                subtext=L.g("reset_stats_sub"),
                icon="msg_delete",
                red=True,
                on_click=lambda view=None, *a, **k: self._confirm_reset_stats(view),
            )
        )

        if hasattr(self, "_author_helper"):


            return self._author_helper.append_settings(items)


        return items

    def _open_channel(self, view=None):
        try:
            from org.telegram.messenger.browser import Browser
            from org.telegram.messenger import ApplicationLoader
            ctx = view.getContext() if view is not None else ApplicationLoader.applicationContext
            Browser.openUrl(ctx, "https://t.me/MaxExteraPlugins")
        except Exception as e:
            self.log(f"Failed to open channel: {e}")

    def _get_channel_card_factory(self):
        plugin = self

        def _create_view(context, list_view=None, current_account=None, class_guid=None, resources_provider=None):
            from android.widget import LinearLayout, FrameLayout, TextView
            from android.view import Gravity
            from android.graphics import Typeface
            from android_utils import OnClickListener
            from org.telegram.messenger import AndroidUtilities
            from org.telegram.ui.ActionBar import Theme
            from android.graphics.drawable import GradientDrawable

            def dp(px):
                return AndroidUtilities.dp(float(px))

            def _round_bg(color, radius_px):
                gd = GradientDrawable()
                gd.setColor(color)
                gd.setCornerRadius(float(radius_px))
                return gd

            root = LinearLayout(context)
            root.setOrientation(LinearLayout.VERTICAL)
            root.setPadding(dp(14), dp(8), dp(14), dp(4))

            card = LinearLayout(context)
            card.setOrientation(LinearLayout.HORIZONTAL)
            card.setGravity(Gravity.CENTER_VERTICAL)
            card.setPadding(dp(16), dp(14), dp(16), dp(14))
            card.setBackground(_round_bg(Theme.getColor(Theme.key_windowBackgroundWhite), dp(22)))

            icon_box = FrameLayout(context)
            accent_col = Theme.getColor(Theme.key_featuredStickers_addButton)
            icon_box.setBackground(_round_bg(accent_col, dp(16)))

            icon_tv = TextView(context)
            icon_tv.setText("📢")
            icon_tv.setTextSize(20.0)
            icon_tv.setGravity(Gravity.CENTER)
            icon_box.addView(icon_tv, FrameLayout.LayoutParams(-1, -1))
            card.addView(icon_box, LinearLayout.LayoutParams(dp(44), dp(44)))

            col = LinearLayout(context)
            col.setOrientation(LinearLayout.VERTICAL)
            lp_col = LinearLayout.LayoutParams(0, -2, 1.0)
            lp_col.setMargins(dp(12), 0, 0, 0)
            card.addView(col, lp_col)

            title_tv = TextView(context)
            title_tv.setText("Max Extera Plugins")
            title_tv.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteBlackText))
            title_tv.setTextSize(15.0)
            title_tv.setTypeface(None, Typeface.BOLD)
            col.addView(title_tv)

            sub_tv = TextView(context)
            sub_tv.setText("@MaxExteraPlugins")
            sub_tv.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteGrayText))
            sub_tv.setTextSize(13.0)
            col.addView(sub_tv)

            arrow = TextView(context)
            arrow.setText("›")
            arrow.setTextSize(24.0)
            arrow.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteGrayText))
            card.addView(arrow, LinearLayout.LayoutParams(-2, -2))

            root.addView(card, LinearLayout.LayoutParams(-1, -2))
            card.setOnClickListener(OnClickListener(lambda v: plugin._open_channel(v)))
            return root

        def _bind_view(view, item=None, divider=None, adapter=None, list_view=None):
            pass

        return SimpleSettingFactory(_create_view, _bind_view, is_clickable=False, is_shadow=False)

    def _check_year_review_startup_popup(self):
        try:
            self.dex.call("pyCheckYearReviewStartupPopup")
        except Exception as e:
            self.log(f"checkYearReviewStartupPopup error: {e}")


    def _on_notify_streak_change(self, value: bool):
        try:
            self.dex.call("pySetNotifyStreak", bool(value))
        except Exception as e:
            self.log(f"notify streak change error: {e}")

    def _on_notify_year_review_change(self, value: bool):
        try:
            self.dex.call("pySetNotifyYearReview", bool(value))
        except Exception as e:
            self.log(f"notify year review change error: {e}")


    def _open_stats(self, view=None, *args, **kwargs):
        self.log(f"music_stats: _open_stats called with view={view}")
        try:
            if view is not None:
                self.dex.call("pyOpenStats", view)
            else:
                self.dex.call("pyOpenStats")
        except Exception as e:
            self.log(f"open stats error: {e}\n{traceback.format_exc()}")

    def _on_show_in_settings_change(self, value: bool):
        try:
            self.dex.call("pySetShowInSettings", bool(value))
            BulletinHelper.show_info(L.g("show_in_settings_restart"))
        except Exception as e:
            self.log(f"show in settings change error: {e}")

    def _resolve_activity(self, view=None):
        act = None
        if view is not None:
            try:
                from android.app import Activity
                from android.content import ContextWrapper
                cur = view
                if hasattr(cur, "getContext"):
                    cur = cur.getContext()
                while cur is not None:
                    if isinstance(cur, Activity):
                        act = cur
                        break
                    if isinstance(cur, ContextWrapper):
                        cur = cur.getBaseContext()
                    else:
                        break
                if not act and view is not None:
                    if hasattr(view, "getContext"):
                        act = view.getContext()
                    else:
                        act = view
            except Exception as e:
                self.log(f"_resolve_activity from view error: {e}")

        if not act:
            try:
                from client_utils import get_last_fragment
                frag = get_last_fragment()
                if frag:
                    act = frag.getParentActivity()
            except Exception as e:
                self.log(f"_resolve_activity from frag error: {e}")

        if not act:
            try:
                from org.telegram.ui import LaunchActivity
                if LaunchActivity.instance is not None:
                    act = LaunchActivity.instance
            except Exception as e:
                self.log(f"_resolve_activity from LaunchActivity error: {e}")

        return act

    def _confirm_reset_stats(self, view=None, *args, **kwargs):
        self.log(f"music_stats: _confirm_reset_stats called with view={view}")
        act = self._resolve_activity(view)
        if not act:
            self.log("Cannot show dialog: activity is null")
            return

        def on_reset(dialog, which):
            try:
                dialog.dismiss()
            except Exception:
                pass
            self.dex.call("pyResetStats")
            self._ym_synced_ids.clear()
            self.set_setting("ym_synced_ids_v2", [])
            self.set_setting("ym_duplicates_cleaned_v1", False)
            try:
                p = self._get_synced_ids_path()
                if p and os.path.exists(p):
                    os.remove(p)
            except Exception:
                pass
            try:
                BulletinHelper.show_success(L.g("stats_reset_done"))
            except Exception:
                pass

        def on_cancel(dialog, which):
            try:
                dialog.dismiss()
            except Exception:
                pass

        try:
            builder = AlertDialogBuilder(act)
            builder.set_title(L.g("reset_title"))
            builder.set_message(L.g("reset_confirm"))
            builder.set_positive_button(L.g("reset_btn"), on_reset)
            builder.set_negative_button(L.g("cancel"), on_cancel)
            builder.show()
        except Exception as e:
            self.log(f"dialog error: {e}\n{traceback.format_exc()}")



    # ------------------------------------------------------------------
    # Yandex Music Sync & Network Methods
    # ------------------------------------------------------------------

    def _get_synced_ids_path(self) -> str:
        ctx = ApplicationLoader.applicationContext
        if not ctx:
            try:
                frag = get_last_fragment()
                if frag and frag.getParentActivity():
                    ctx = frag.getParentActivity().getApplicationContext()
            except Exception:
                pass
        if ctx:
            try:
                files_dir = ctx.getFilesDir()
                if files_dir:
                    return os.path.join(files_dir.getAbsolutePath(), "ym_synced_ids.json")
            except Exception:
                pass
        return ""

    def _load_synced_ids(self):
        s = _OrderedIdSet()
        try:
            stored = self.get_setting("ym_synced_ids_v2", None)
            if isinstance(stored, list):
                s.update(stored)
        except Exception as e:
            self.log(f"Error loading ym_synced_ids from settings: {e}")

        try:
            p = self._get_synced_ids_path()
            if p and os.path.exists(p):
                with open(p, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if isinstance(data, list):
                        s.update(data)
        except Exception as e:
            self.log(f"Error loading ym_synced_ids from file: {e}")
        return s

    def _save_synced_ids(self):
        with self._synced_ids_lock:
            ids_list = self._ym_synced_ids.snapshot() if hasattr(self._ym_synced_ids, "snapshot") else list(self._ym_synced_ids)
        try:
            self.set_setting("ym_synced_ids_v2", ids_list[-2000:] if len(ids_list) > 2000 else ids_list)
        except Exception as e:
            self.log(f"Error saving ym_synced_ids to settings: {e}")

        try:
            p = self._get_synced_ids_path()
            if p:
                with open(p, "w", encoding="utf-8") as f:
                    json.dump(ids_list, f)
        except Exception as e:
            self.log(f"Error saving ym_synced_ids to file: {e}")

    def _get_api_headers(self, token: str = "") -> dict:
        headers = {
            "User-Agent": "YandexMusic/2024.08.1 (Android; Pixel 7)",
            "Accept": "application/json",
        }
        clean = (token or "").strip()
        if clean:
            if not clean.lower().startswith("oauth "):
                clean = f"OAuth {clean}"
            headers["Authorization"] = clean
        return headers

    def _is_network_error(self, e: Exception) -> bool:
        if not e:
            return False
        msg = (str(e) + " " + getattr(e, "__class__", type(e)).__name__).lower()
        keywords = (
            "unknownhost", "no address associated", "unable to resolve host",
            "gaierror", "eai_nodata", "timed out", "timeout",
            "network is unreachable", "connection refused", "connect failed",
            "failed to connect", "route to host", "broken pipe"
        )
        return any(kw in msg for kw in keywords)

    def _fetch_bytes(self, url: str, headers: Optional[dict] = None, data: Optional[bytes] = None, timeout: int = 15) -> bytes:
        try:
            req = urllib.request.Request(url, data=data, headers=headers or {})
            ctx = ssl.create_default_context()
            with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
                return resp.read()
        except Exception as e_urllib:
            try:
                j_url = URL(url)
                conn = j_url.openConnection()
                conn.setConnectTimeout(timeout * 1000)
                conn.setReadTimeout(timeout * 1000)
                conn.setInstanceFollowRedirects(True)
                if data:
                    conn.setDoOutput(True)
                    conn.setRequestMethod("POST")
                if headers:
                    for k, v in headers.items():
                        conn.setRequestProperty(str(k), str(v))
                if data:
                    os_stream = conn.getOutputStream()
                    os_stream.write(data)
                    os_stream.flush()
                    os_stream.close()
                else:
                    conn.connect()
                stream = conn.getInputStream()
                baos = io.BytesIO()
                buf = bytearray(32 * 1024)
                while True:
                    n = stream.read(buf)
                    if n <= 0:
                        break
                    baos.write(buf[:n])
                stream.close()
                conn.disconnect()
                return baos.getvalue()
            except Exception as e_java:
                if self._is_network_error(e_urllib) or self._is_network_error(e_java):
                    self.log(f"_fetch_bytes network error for {url[:60]}: host unreachable / offline")
                else:
                    self.log(f"_fetch_bytes failed for {url[:60]}: urllib={e_urllib}, java={e_java}")
                raise e_urllib

    def _verify_token(self, token: str):
        url = f"{API_BASE}/account/status"
        try:
            data = json.loads(self._fetch_bytes(url, headers=self._get_api_headers(token), timeout=10))
            res = data.get("result", {})
            acc = res.get("account", {})
            name = acc.get("displayName") or acc.get("fullName") or acc.get("login") or "User"
            has_plus = bool(res.get("plus", {}).get("hasPlus", False))
            plus_str = " (Plus: OK)" if has_plus else " (No Plus)"
            return True, f"{name}{plus_str}"
        except Exception as e:
            return False, str(e)

    def _fetch_tracks_info(self, track_ids: List[str], token: str) -> Dict[str, Dict[str, Any]]:
        result = {}
        if not track_ids:
            return result
        headers = self._get_api_headers(token)
        chunk_size = 50
        for i in range(0, len(track_ids), chunk_size):
            chunk = track_ids[i:i + chunk_size]
            encoded_ids = urllib.parse.quote(",".join(chunk))
            url = f"{API_BASE}/tracks?track-ids={encoded_ids}"
            try:
                resp_bytes = self._fetch_bytes(url, headers=headers, timeout=15)
                data = json.loads(resp_bytes.decode("utf-8", errors="ignore"))
                items = data.get("result", []) or []
                for item in items:
                    if not isinstance(item, dict):
                        continue
                    t_id = str(item.get("id") or "")
                    title = str(item.get("title") or "")
                    artists_list = item.get("artists", []) or []
                    artists = ", ".join([
                        str(a.get("name", "")) for a in artists_list
                        if isinstance(a, dict) and a.get("name")
                    ]) or L.g("unknown_artist")
                    dur_ms = item.get("durationMs") or item.get("duration_ms") or 0
                    try:
                        dur_sec = max(0, int(dur_ms) // 1000)
                    except Exception:
                        dur_sec = 0
                    result[t_id] = {
                        "id": t_id,
                        "title": title,
                        "artist": artists,
                        "duration_sec": dur_sec,
                    }
            except Exception as e:
                self.log(f"Error batch fetching tracks: {e}")
        return result

    def _fetch_all_history(self, token: str) -> List[Dict[str, Any]]:
        url = f"{API_BASE}/music-history?fullModelsCount=100"
        resp_bytes = self._fetch_bytes(url, headers=self._get_api_headers(token), timeout=20)
        data = json.loads(resp_bytes.decode("utf-8", errors="ignore"))
        res = data.get("result", {})
        return res.get("historyTabs", []) or []

    def _make_play_id(self, tab_date: str, item: dict, idx: int, t_id: str) -> str:
        data_obj = item.get("data") if isinstance(item.get("data"), dict) else {}
        ts = (
            item.get("timestamp")
            or item.get("playedAt")
            or item.get("time")
            or data_obj.get("timestamp")
            or data_obj.get("playedAt")
            or data_obj.get("time")
        )
        item_id = item.get("id") or data_obj.get("id")
        if ts:
            return f"ym_{tab_date}_{t_id}_{ts}"
        if item_id:
            return f"ym_{tab_date}_{t_id}_{item_id}"
        return f"ym_{tab_date}_{t_id}_{idx}"

    def _extract_tab_tracks(self, tab: dict, token: str) -> List[Dict[str, Any]]:
        tab_date = str(tab.get("date") or "")
        groups = tab.get("items", []) or []
        tracks = []
        missing_ids = []
        raw_items_all = []

        for g in groups:
            if not isinstance(g, dict):
                continue
            group_tracks = g.get("tracks")
            raw_items = group_tracks if isinstance(group_tracks, list) else [g]
            for it in raw_items:
                if isinstance(it, dict):
                    raw_items_all.append(it)

        total_items = len(raw_items_all)
        for i, item in enumerate(raw_items_all):
            stable_idx = (total_items - 1) - i
            data_obj = item.get("data", {}) if isinstance(item.get("data"), dict) else {}
            item_id_obj = data_obj.get("itemId") or data_obj.get("item_id") or {}
            t_id = ""
            if isinstance(item_id_obj, dict):
                t_id = str(item_id_obj.get("trackId") or item_id_obj.get("track_id") or item_id_obj.get("id") or "")

            full_model = data_obj.get("fullModel") or data_obj.get("full_model") or {}
            if not t_id and isinstance(full_model, dict):
                t_id = str(full_model.get("id") or "")

            play_id = self._make_play_id(tab_date, item, stable_idx, t_id)

            if isinstance(full_model, dict) and full_model.get("title"):
                title = str(full_model.get("title") or "")
                artists_list = full_model.get("artists", []) or []
                artists = ", ".join([
                    str(a.get("name", "")) for a in artists_list
                    if isinstance(a, dict) and a.get("name")
                ]) or L.g("unknown_artist")
                dur_ms = full_model.get("durationMs") or full_model.get("duration_ms") or 0
                try:
                    dur_sec = max(0, int(dur_ms) // 1000)
                except Exception:
                    dur_sec = 0
                tracks.append({
                    "play_id": play_id,
                    "date": tab_date,
                    "id": play_id,
                    "track_id": t_id or str(full_model.get("id") or ""),
                    "title": title,
                    "artist": artists,
                    "duration": dur_sec,
                })
            elif t_id:
                missing_ids.append(t_id)
                tracks.append({
                    "play_id": play_id,
                    "date": tab_date,
                    "id": play_id,
                    "track_id": t_id,
                    "title": "",
                    "artist": "",
                    "duration": 0,
                })

        if missing_ids:
            batch_map = self._fetch_tracks_info(missing_ids, token)
            for t in tracks:
                if not t["title"] and t["track_id"] in batch_map:
                    info = batch_map[t["track_id"]]
                    t["title"] = info.get("title", "")
                    t["artist"] = info.get("artist", "")
                    t["duration"] = info.get("duration_sec", 0)

        return [t for t in tracks if t.get("title")]

    def _update_service_sync_prefs(self):
        try:
            from org.telegram.messenger import ApplicationLoader
            if not ApplicationLoader.applicationContext:
                return
            prefs = ApplicationLoader.applicationContext.getSharedPreferences("music_stats_prefs", 0)
            editor = prefs.edit()
            ym_token = str(self.get_setting("yandex_token", "") or "").strip()
            ym_enabled = bool(self.get_setting("yandex_enabled", True)) and bool(ym_token)
            sp_token = str(self.get_setting("spotify_token", "") or "").strip()
            sp_dc = str(self.get_setting("spotify_sp_dc", "") or "").strip()
            sp_enabled = bool(self.get_setting("spotify_enabled", True)) and (bool(sp_token) or bool(sp_dc))
            ytm_cookie = str(self.get_setting("ytm_cookie", "") or "").strip()
            ytm_enabled = bool(self.get_setting("ytm_enabled", True)) and bool(ytm_cookie)

            editor.putBoolean("sync_ym_connected", ym_enabled)
            editor.putString("yandex_token", ym_token)
            editor.putBoolean("sync_spotify_connected", sp_enabled)
            editor.putString("spotify_token", sp_token)
            editor.putString("spotify_sp_dc", sp_dc)
            editor.putBoolean("sync_ytm_connected", ytm_enabled)
            editor.putString("ytm_cookie", ytm_cookie)
            editor.apply()
        except Exception as e:
            self.log(f"update_service_sync_prefs error: {e}")

    def _record_sync_time(self, pref_key: str):
        try:
            from org.telegram.messenger import ApplicationLoader
            import time
            if not ApplicationLoader.applicationContext:
                return
            millis = int(time.time() * 1000)
            prefs = ApplicationLoader.applicationContext.getSharedPreferences("music_stats_prefs", 0)
            prefs.edit().putLong(pref_key, millis).apply()
        except Exception as e:
            self.log(f"record_sync_time {pref_key} error: {e}")

    def _run_force_sync_all(self):
        plugin = self
        def _bg():
            try:
                plugin.log("Force sync all services started")
                # 1. Yandex Music
                if plugin.get_setting("yandex_enabled", True):
                    token = str(plugin.get_setting("yandex_token", "") or "").strip()
                    if token:
                        try:
                            plugin._run_startup_ym_sync(token)
                        except Exception as e:
                            plugin.log(f"Force sync YM error: {e}")

                # 2. Spotify
                if plugin.get_setting("spotify_enabled", True):
                    sp_token = str(plugin.get_setting("spotify_token", "") or "").strip()
                    if not sp_token:
                        sp_token = plugin._silent_refresh_spotify()
                    if sp_token:
                        try:
                            tracks, _ = plugin._fetch_spotify_history(sp_token, days=7)
                            if tracks:
                                all_new = []
                                for t in tracks:
                                    tid = f"sp_{t['id']}_{t['date']}"
                                    if tid not in plugin._ym_synced_ids:
                                        all_new.append({
                                            "id": tid,
                                            "title": t["title"],
                                            "artist": t["artist"],
                                            "duration": t["duration_sec"],
                                            "date": t["date"],
                                            "track_url": f"https://open.spotify.com/track/{t['id']}" if t.get("id") else ""
                                        })
                                        plugin._ym_synced_ids.add(tid)
                                if all_new:
                                    plugin.dex.call("pyImportYmTracks", json.dumps(all_new))
                                    plugin._save_synced_ids()
                            plugin._record_sync_time("sync_spotify_last_time")
                        except Exception as e:
                            plugin.log(f"Force sync Spotify error: {e}")

                # 3. YouTube Music
                if plugin.get_setting("ytm_enabled", True):
                    cookie = str(plugin.get_setting("ytm_cookie", "") or "").strip()
                    if cookie:
                        try:
                            tracks, _ = plugin._fetch_ytm_all_history(cookie)
                            if tracks:
                                new_tracks = []
                                for t in tracks:
                                    pid = t.get("play_id")
                                    if pid and pid in plugin._ym_synced_ids:
                                        continue
                                    if pid:
                                        plugin._ym_synced_ids.add(pid)
                                    new_tracks.append({
                                        "id": pid,
                                        "play_id": pid,
                                        "date": t["date"],
                                        "title": t["title"],
                                        "artist": t["artist"],
                                        "duration": t["duration"],
                                        "track_url": f"https://music.youtube.com/watch?v={t['video_id']}" if t.get("video_id") else "",
                                    })
                                if new_tracks:
                                    plugin.dex.call("pyImportYmTracks", json.dumps(new_tracks))
                                    plugin._save_synced_ids()
                            plugin._record_sync_time("sync_ytm_last_time")
                        except Exception as e:
                            plugin.log(f"Force sync YTM error: {e}")

                plugin._update_service_sync_prefs()
                try:
                    plugin.dex.call("pyOnStatsDataChanged")
                except Exception:
                    pass
                plugin.log("Force sync all services finished")
            except Exception as e:
                plugin.log(f"Force sync all error: {e}\n{traceback.format_exc()}")

        threading.Thread(target=_bg, daemon=True).start()

    def _schedule_startup_ym_sync(self):
        if not self.get_setting("yandex_enabled", True):
            return
        token = str(self.get_setting("yandex_token", "") or "").strip()
        if not token:
            return

        plugin = self
        def _bg():
            for delay in (12.0, 24.0):
                time.sleep(delay)
                try:
                    plugin._run_startup_ym_sync(token)
                    break
                except Exception as e:
                    if plugin._is_network_error(e):
                        plugin.log(f"YM startup sync: offline / DNS not ready ({e}), retrying...")
                        continue
                    else:
                        plugin.log(f"YM startup sync error: {e}")
                        break

        threading.Thread(target=_bg, daemon=True).start()

    def _rollback_fake_ym_duplicates_if_needed(self, token: str):
        if self.get_setting("ym_duplicates_cleaned_v1", False):
            return
        try:
            self.log("YM cleanup: checking for duplicate fake tracks to rollback...")
            tabs = self._fetch_all_history(token)
            if not tabs:
                return

            total_rolled_back_sec = 0
            for tab in tabs:
                tab_date = str(tab.get("date") or "")
                if not tab_date:
                    continue
                tracks = self._extract_tab_tracks(tab, token)
                if not tracks:
                    continue

                for t in tracks:
                    pid = t.get("play_id")
                    if pid:
                        self._ym_synced_ids.add(pid)

                tracks_data = [
                    {
                        "title": t["title"],
                        "artist": t["artist"],
                        "duration": t["duration"]
                    }
                    for t in tracks
                ]
                sec = self.dex.call("pyRollbackYmDuplicates", tab_date, json.dumps(tracks_data))
                if sec and int(sec) > 0:
                    total_rolled_back_sec += int(sec)
                    self.log(f"YM cleanup: rolled back {sec} fake duplicate seconds for {tab_date}")

            self._save_synced_ids()
            self.set_setting("ym_duplicates_cleaned_v1", True)

            if total_rolled_back_sec > 0:
                hours = round(total_rolled_back_sec / 3600.0, 1)
                msg = f"Откачено {hours} ч повторно синхронизированных треков"
                self.log(msg)
                run_on_ui_thread(lambda: BulletinHelper.show_success(msg))
        except Exception as e:
            self.log(f"Rollback duplicate YM tracks error: {e}\n{traceback.format_exc()}")

    def _run_startup_ym_sync(self, token: str):
        try:
            self.log("YM startup sync: checking history...")
            if not self._ym_synced_ids:
                self._ym_synced_ids = self._load_synced_ids()

            self._rollback_fake_ym_duplicates_if_needed(token)

            install_date = str(self.get_setting("ym_install_date", "") or "").strip()
            if not install_date:
                try:
                    earliest = self.dex.call("pyGetEarliestDate")
                    if earliest:
                        install_date = str(earliest).strip()
                except Exception:
                    pass
                if not install_date:
                    install_date = datetime.now().strftime("%Y-%m-%d")
                self.set_setting("ym_install_date", install_date)

            history_tabs = self._fetch_all_history(token)
            if not history_tabs:
                self.log("YM startup sync: no history tabs found")
                return

            eligible_tabs = [
                t for t in history_tabs
                if str(t.get("date") or "") >= install_date
            ]
            self.log(f"YM startup sync: found {len(eligible_tabs)} tabs since {install_date}")
            if not eligible_tabs:
                return

            all_new_tracks = []
            for tab in eligible_tabs:
                tracks = self._extract_tab_tracks(tab, token)
                for t in tracks:
                    pid = t.get("play_id")
                    if pid and pid not in self._ym_synced_ids:
                        self._ym_synced_ids.add(pid)
                        all_new_tracks.append({
                            "id": pid,
                            "play_id": pid,
                            "date": t["date"],
                            "title": t["title"],
                            "artist": t["artist"],
                            "duration": t["duration"],
                        })

            if all_new_tracks:
                imported_cnt = self.dex.call("pyImportYmTracks", json.dumps(all_new_tracks))
                self._save_synced_ids()
                self.log(f"YM startup sync: imported {imported_cnt} tracks from {install_date}")
            else:
                self.log(f"YM startup sync: all up to date")
            self._record_sync_time("sync_ym_last_time")
            try:
                self.dex.call("pyOnStatsDataChanged")
            except Exception:
                pass
        except Exception as e:
            self.log(f"YM startup sync error: {e}\n{traceback.format_exc()}")

    def _get_token_display(self) -> str:
        token = str(self.get_setting("yandex_token", "") or "").strip()
        if not token:
            return L.g("token_not_set")
        masked = token[:4] + "..." + token[-4:] if len(token) > 8 else "***"
        return L.g("token_saved", masked)

    def _open_url(self, url: str):
        try:
            from android.content import Intent
            from android.net import Uri
            intent = Intent(Intent.ACTION_VIEW, Uri.parse(url))
            intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
            ApplicationLoader.applicationContext.startActivity(intent)
        except Exception as e:
            self.log(f"open_url error: {e}")

    def _on_check_token_click(self, view=None, *args, **kwargs):
        token = str(self.get_setting("yandex_token", "") or "").strip()
        if not token:
            BulletinHelper.show_error(L.g("token_not_set"))
            return

        plugin = self
        BulletinHelper.show_info(L.g("checking_token"))

        def _bg():
            try:
                ok, user_info = plugin._verify_token(token)
                if ok:
                    run_on_ui_thread(lambda: BulletinHelper.show_info(L.g("token_valid", user_info)))
                else:
                    run_on_ui_thread(lambda: BulletinHelper.show_error(L.g("token_invalid")))
            except Exception as e:
                run_on_ui_thread(lambda: BulletinHelper.show_error(str(e)))

        threading.Thread(target=_bg, daemon=True).start()

    def _on_get_token_click(self, view=None, *args, **kwargs):
        try:
            from org.telegram.messenger.browser import Browser
            ctx = (view.getContext() if (view and hasattr(view, "getContext")) else None) or ApplicationLoader.applicationContext
            Browser.openUrl(ctx, "https://ym.marshal.dev/token/")
        except Exception as e:
            self.log(f"open token url error: {e}")
            self._open_url("https://ym.marshal.dev/token/")

    def _on_how_to_token_click(self, view=None, *args, **kwargs):
        try:
            act = None
            last_frag = get_last_fragment()
            if last_frag:
                act = last_frag.getParentActivity()
            builder = AlertDialogBuilder(act) if act else AlertDialogBuilder()
            builder.set_title(L.g("token_guide_title"))
            builder.set_message(L.g("token_guide_text"))
            builder.set_positive_button(
                L.g("open_guide_link"),
                lambda *a, **k: self._open_url("https://ym.marshal.dev/token")
            )
            builder.set_negative_button(L.g("close"), None)
            builder.show()
        except Exception as e:
            self.log(f"how to token click error: {e}")

    def _on_sync_old_history_click(self, view=None, *args, **kwargs):
        token = str(self.get_setting("yandex_token", "") or "").strip()
        if not token:
            BulletinHelper.show_error(L.g("token_not_set"))
            return

        BulletinHelper.show_info(L.g("sync_loading"))

        def _bg_fetch():
            try:
                tabs = self._fetch_all_history(token)
                if not tabs:
                    run_on_ui_thread(lambda: BulletinHelper.show_info(L.g("sync_empty")))
                    return

                dated_tabs = [t for t in tabs if t.get("date")]
                if not dated_tabs:
                    run_on_ui_thread(lambda: BulletinHelper.show_info(L.g("sync_empty")))
                    return

                dated_tabs.sort(key=lambda t: str(t.get("date") or ""))
                dates = [str(t.get("date")) for t in dated_tabs]
                min_date = dates[0]
                max_date = dates[-1]

                def _fmt_date(d_str):
                    p = d_str.split("-")
                    return f"{p[2]}.{p[1]}.{p[0]}" if len(p) == 3 else d_str

                min_fmt = _fmt_date(min_date)
                max_fmt = _fmt_date(max_date)

                total_est_tracks = 0
                for t in dated_tabs:
                    groups = t.get("items", []) or []
                    for g in groups:
                        if isinstance(g, dict):
                            tr = g.get("tracks")
                            total_est_tracks += len(tr) if isinstance(tr, list) else 1

                def _show_confirm():
                    try:
                        act = None
                        last_frag = get_last_fragment()
                        if last_frag:
                            act = last_frag.getParentActivity()
                        builder = AlertDialogBuilder(act) if act else AlertDialogBuilder()
                        builder.set_title(L.g("sync_dialog_title"))
                        msg = L.g("sync_dialog_msg", min_fmt, max_fmt, len(dated_tabs), total_est_tracks)
                        builder.set_message(msg)
                        builder.set_positive_button(
                            L.g("sync_start_btn"),
                            lambda *a, **k: self._start_full_ym_sync(dated_tabs, token, f"{min_fmt} — {max_fmt}")
                        )
                        builder.set_negative_button(L.g("cancel"), None)
                        builder.show()
                    except Exception as e_dlg:
                        self.log(f"Confirm dialog error: {e_dlg}")

                run_on_ui_thread(_show_confirm)
            except Exception as e:
                self.log(f"Fetch old history error: {e}\n{traceback.format_exc()}")
                run_on_ui_thread(lambda: BulletinHelper.show_error(str(e)))

        threading.Thread(target=_bg_fetch, daemon=True).start()

    def _start_full_ym_sync(self, dated_tabs: list, token: str, period_str: str):
        self.log(f"YM sync: starting full sync for {len(dated_tabs)} tabs ({period_str})")
        self.dex.call("pyShowYmProgress", period_str)

        def _bg_sync():
            total_tabs = len(dated_tabs)
            total_added = 0
            total_skipped = 0

            def _fmt_date(d_str):
                p = d_str.split("-")
                return f"{p[2]}.{p[1]}.{p[0]}" if len(p) == 3 else d_str

            try:
                for i, tab in enumerate(dated_tabs):
                    tab_date = str(tab.get("date") or "")
                    tab_fmt = _fmt_date(tab_date)
                    self.log(f"YM sync: processing tab {i+1}/{total_tabs} ({tab_date})")

                    cur_pct = int((i * 100) / total_tabs)
                    step_status = f"День {i + 1} из {total_tabs} ({tab_fmt})..."
                    self.dex.call("pyUpdateYmProgress", json.dumps({
                        "percent": cur_pct,
                        "status": step_status,
                        "added": total_added,
                        "skipped": total_skipped
                    }))

                    tracks = self._extract_tab_tracks(tab, token)
                    tab_new = []
                    for t in tracks:
                        pid = t.get("play_id")
                        if pid and pid in self._ym_synced_ids:
                            total_skipped += 1
                        else:
                            if pid:
                                self._ym_synced_ids.add(pid)
                            total_added += 1
                            tab_new.append({
                                "id": pid,
                                "play_id": pid,
                                "date": t["date"],
                                "title": t["title"],
                                "artist": t["artist"],
                                "duration": t["duration"],
                            })

                    if tab_new:
                        self.dex.call("pyImportYmTracks", json.dumps(tab_new))

                    percent = int(((i + 1) * 100) / total_tabs)
                    status_str = f"День {i + 1} из {total_tabs} ({tab_fmt})"
                    self.dex.call("pyUpdateYmProgress", json.dumps({
                        "percent": percent,
                        "status": status_str,
                        "added": total_added,
                        "skipped": total_skipped
                    }))

                self._save_synced_ids()
                self._record_sync_time("sync_ym_last_time")
                try:
                    self.dex.call("pyOnStatsDataChanged")
                except Exception:
                    pass
                self.log(f"YM sync: finished successfully. Added: {total_added}, Skipped: {total_skipped}")
                self.dex.call("pyFinishYmProgress", json.dumps({
                    "summary": L.g("sync_finished"),
                    "added": total_added,
                    "skipped": total_skipped
                }))
            except Exception as e:
                self.log(f"YM sync fatal error: {e}\n{traceback.format_exc()}")
                err_summary = f"Ошибка: {e}"
                self.dex.call("pyFinishYmProgress", json.dumps({
                    "summary": err_summary,
                    "added": total_added,
                    "skipped": total_skipped
                }))

        threading.Thread(target=_bg_sync, daemon=True).start()


    def _on_app_language_change(self, val):
        v = int(val)
        self.set_setting("app_language", v, reload_settings=True)
        L.app_language = v
        try:
            from org.telegram.messenger import ApplicationLoader
            if ApplicationLoader.applicationContext:
                ApplicationLoader.applicationContext.getSharedPreferences("music_stats_prefs", 0).edit().putInt("app_language", v).apply()
        except Exception as ex:
            self.log(f"SharedPreferences language write error: {ex}")
        try:
            self.dex.call("pySetLanguage", jint(v))
        except Exception as e:
            self.log(f"SetLanguage error: {e}")


    # ------------------------------------------------------------------
    # Spotify API & Auth
    # ------------------------------------------------------------------

    SPOTIFY_OAUTH_CLIENT_ID = "cfe923b2d660439caf2b557b21f31221"
    SPOTIFY_OAUTH_REDIRECT = "https://developer.spotify.com"
    SPOTIFY_OAUTH_SCOPES = (
        "email openid profile user-self-provisioning playlist-modify-private "
        "playlist-modify-public playlist-read-collaborative playlist-read-private "
        "ugc-image-upload user-follow-modify user-follow-read user-library-modify "
        "user-library-read user-modify-playback-state user-read-currently-playing "
        "user-read-email user-read-playback-position user-read-playback-state "
        "user-read-private user-read-recently-played user-top-read user-personalized"
    )

    def _exchange_sp_dc_for_token(self, sp_dc: str) -> Tuple[Optional[str], Optional[str]]:
        clean_sp_dc = (sp_dc or "").strip()
        if not clean_sp_dc:
            return None, "empty sp_dc"
        try:
            code_verifier = base64.urlsafe_b64encode(os.urandom(64)).rstrip(b"=").decode("utf-8")
            code_challenge = base64.urlsafe_b64encode(hashlib.sha256(code_verifier.encode("utf-8")).digest()).rstrip(b"=").decode("utf-8")

            params = {
                "response_type": "code",
                "client_id": self.SPOTIFY_OAUTH_CLIENT_ID,
                "scope": self.SPOTIFY_OAUTH_SCOPES,
                "redirect_uri": self.SPOTIFY_OAUTH_REDIRECT,
                "code_challenge": code_challenge,
                "code_challenge_method": "S256",
                "state": "x1X0-Qo96pi118lEr8s0MZlVQ_lgVfCW",
                "response_mode": "web_message",
                "prompt": "none",
            }
            auth_url = "https://accounts.spotify.com/oauth2/v2/auth?" + urllib.parse.urlencode(params)
            headers = {
                "Cookie": f"sp_dc={clean_sp_dc}",
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            }
            self.log("Requesting Spotify OAuth code via sp_dc...")
            auth_body = self._fetch_bytes(auth_url, headers=headers, timeout=12).decode("utf-8", errors="ignore")

            if '"error": "login_required"' in auth_body or ('"error"' in auth_body and '"code"' not in auth_body):
                self.log(f"Spotify auth returned error: login_required")
                return None, "login_required"

            match = re.search(r'"code"\s*:\s*"([^"]+)"', auth_body)
            if not match:
                self.log(f"Spotify auth response missing code: {auth_body[:200]}")
                return None, "no code in response"

            code = match.group(1)
            self.log(f"Spotify auth code received (len={len(code)}), exchanging for token...")

            token_url = "https://accounts.spotify.com/api/token"
            payload = urllib.parse.urlencode({
                "client_id": self.SPOTIFY_OAUTH_CLIENT_ID,
                "grant_type": "authorization_code",
                "code": code,
                "redirect_uri": self.SPOTIFY_OAUTH_REDIRECT,
                "code_verifier": code_verifier,
            }).encode("utf-8")

            token_headers = {
                "Content-Type": "application/x-www-form-urlencoded",
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            }
            token_resp = self._fetch_bytes(token_url, headers=token_headers, data=payload, timeout=12)
            token_data = json.loads(token_resp.decode("utf-8", errors="ignore"))

            access_token = token_data.get("access_token")
            if not access_token:
                err = token_data.get("error_description") or token_data.get("error") or "no token"
                self.log(f"Token exchange failed: {err}")
                return None, err

            self.log(f"Successfully obtained Spotify access_token (len={len(access_token)})")
            return access_token, None
        except Exception as e:
            self.log(f"exchange_sp_dc_for_token exception: {e}")
            return None, str(e)

    def _verify_spotify_token(self, token: str) -> Tuple[bool, str]:
        clean_token = (token or "").strip()
        if clean_token.lower().startswith("bearer "):
            clean_token = clean_token[7:].strip()
        headers = {
            "Authorization": f"Bearer {clean_token}",
            "Accept": "application/json",
            "User-Agent": "Mozilla/5.0",
        }
        try:
            raw = self._fetch_bytes("https://api.spotify.com/v1/me", headers=headers, timeout=10)
            data = json.loads(raw.decode("utf-8", errors="ignore"))
            if "error" in data:
                return False, data["error"].get("message", "Error")
            name = data.get("display_name") or data.get("id") or "User"
            email = data.get("email") or ""
            info = f"{name} ({email})" if email else name
            return True, info
        except Exception as e:
            return False, str(e)

    def _silent_refresh_spotify(self) -> Optional[str]:
        saved_sp_dc = str(self.get_setting("spotify_sp_dc", "") or "").strip()
        if not saved_sp_dc:
            try:
                from android.webkit import CookieManager
                cm = CookieManager.getInstance()
                for dom in ["https://open.spotify.com", "https://spotify.com", "https://accounts.spotify.com"]:
                    raw = cm.getCookie(dom) or ""
                    if "sp_dc=" in raw:
                        for part in raw.split(";"):
                            if "=" in part:
                                k, v = part.strip().split("=", 1)
                                if k.strip() == "sp_dc":
                                    saved_sp_dc = v.strip()
                                    break
                    if saved_sp_dc:
                        break
            except Exception:
                pass

        if not saved_sp_dc:
            self.log("Silent refresh: no sp_dc cookie available")
            return None

        self.log(f"Silent refresh: exchanging sp_dc (len={len(saved_sp_dc)})...")
        tok, err = self._exchange_sp_dc_for_token(saved_sp_dc)
        if tok:
            self.set_setting("spotify_token", tok, reload_settings=False)
            self.set_setting("spotify_sp_dc", saved_sp_dc, reload_settings=False)
            self.log(f"Silent refresh succeeded with token len={len(tok)}")
            return tok
        else:
            self.log(f"Silent refresh failed: {err}")
            return None

    def _clear_spotify_session(self):
        self.set_setting("spotify_token", "", reload_settings=False)
        self.set_setting("spotify_user_name", "", reload_settings=False)
        self.set_setting("spotify_sp_dc", "", reload_settings=True)
        try:
            from android.webkit import CookieManager
            cm = CookieManager.getInstance()
            try:
                cm.removeAllCookies(None)
            except Exception:
                try:
                    cm.removeAllCookie()
                except Exception:
                    pass
            for u in [
                "https://spotify.com",
                "https://accounts.spotify.com",
                "https://open.spotify.com",
                "https://api.spotify.com",
                "https://developer.spotify.com",
            ]:
                raw = cm.getCookie(u)
                if raw:
                    for pair in str(raw).split(";"):
                        if "=" in pair:
                            k = pair.split("=", 1)[0].strip()
                            if k:
                                cm.setCookie(u, f"{k}=; Expires=Thu, 01 Jan 1970 00:00:00 GMT; Path=/; Domain=.spotify.com")
            cm.flush()
            self.log("Spotify session cleared and cookies removed")
        except Exception as e:
            self.log(f"clear spotify session error: {e}")


    def _show_webview_error_dialog(self, act, on_manual=None):
        if not act:
            return
        b = AlertDialogBuilder(act)
        b.set_title("Ошибка WebView")
        b.set_message(
            "Не удалось запустить Android System WebView на вашем устройстве.\n\n"
            "Возможные причины:\n"
            "• Компонент 'Android System WebView' отключен или обновляется в Google Play\n"
            "• В системе отключен Google Chrome\n\n"
            "Обновите или включите WebView в Google Play либо введите токен вручную."
        )
        if on_manual:
            b.set_positive_button("Ввести вручную", lambda d, *a: (d.dismiss(), on_manual()))
            b.set_negative_button("Закрыть", lambda d, *a: d.dismiss())
        else:
            b.set_positive_button("Понятно", lambda d, *a: d.dismiss())
        b.show()

    def _open_spotify_token_input_dialog(self, act=None, on_done=None):
        plugin = self
        act = self._resolve_activity(act)
        if not act:
            return

        from org.telegram.ui.ActionBar import Theme
        from android.widget import LinearLayout, EditText, TextView
        from org.telegram.messenger import AndroidUtilities

        b = AlertDialogBuilder(act)
        b.set_title(L.g("spotify_login_title"))
        container = LinearLayout(act)
        container.setOrientation(LinearLayout.VERTICAL)
        container.setPadding(AndroidUtilities.dp(20), AndroidUtilities.dp(12), AndroidUtilities.dp(20), AndroidUtilities.dp(8))

        hint_tv = TextView(act)
        hint_tv.setText("Вставьте OAuth токен Spotify или значение cookie sp_dc:")
        hint_tv.setTextSize(13)
        hint_tv.setTextColor(Theme.getColor(Theme.key_dialogTextGray))
        container.addView(hint_tv)

        et = EditText(act)
        cur_tok = str(plugin.get_setting("spotify_token", "") or "")
        cur_sp = str(plugin.get_setting("spotify_sp_dc", "") or "")
        et.setText(cur_sp if cur_sp else cur_tok)
        et.setTextColor(Theme.getColor(Theme.key_dialogTextBlack))
        et.setHintTextColor(Theme.getColor(Theme.key_dialogTextHint))
        et.setHint("sp_dc или access_token")
        container.addView(et, LinearLayout.LayoutParams(-1, -2))

        b.set_view(container)

        def _on_save(d, *a):
            val = str(et.getText().toString() or "").strip()
            if not val:
                BulletinHelper.show_error("Поле не может быть пустым")
                return
            d.dismiss()
            BulletinHelper.show_info("Проверка токена...")

            def _bg():
                try:
                    tok = val
                    if not tok.lower().startswith("bearer ") and not tok.startswith("BQ") and len(tok) > 40 and "=" not in tok:
                        ex_tok, err = plugin._exchange_sp_dc_for_token(val)
                        if ex_tok:
                            tok = ex_tok
                            plugin.set_setting("spotify_sp_dc", val, reload_settings=False)
                    elif tok.lower().startswith("bearer "):
                        tok = tok[7:].strip()

                    ok, name = plugin._verify_spotify_token(tok)
                    if ok:
                        plugin.set_setting("spotify_token", tok, reload_settings=True)
                        plugin.set_setting("spotify_enabled", True)
                        msg = L.g("spotify_login_success")
                        if name:
                            msg += f" ({name})"
                        run_on_ui_thread(lambda: BulletinHelper.show_success(msg))
                        if on_done:
                            run_on_ui_thread(on_done)
                    else:
                        run_on_ui_thread(lambda: BulletinHelper.show_error(f"Не удалось войти: {name}"))
                except Exception as ex:
                    run_on_ui_thread(lambda: BulletinHelper.show_error(str(ex)))

            threading.Thread(target=_bg, daemon=True).start()

        b.set_positive_button("Сохранить", _on_save)
        b.set_negative_button("Отмена", lambda d, *a: d.dismiss())
        b.show()

    def _open_ym_auth(self, view=None, on_success=None, *args, **kwargs):
        plugin = self
        act_hint = self._resolve_activity(view)

        def _ui():
            try:
                from org.telegram.ui.ActionBar import Theme
                from android.webkit import CookieManager, WebView, WebViewClient
                from android.widget import LinearLayout, EditText
                from android.view import View, WindowManager
                from android.content import DialogInterface
                from org.telegram.messenger import AndroidUtilities

                act = plugin._resolve_activity(act_hint or view)
                if not act:
                    plugin.log("YM auth: could not resolve activity")
                    return

                try:
                    wv = WebView(act)
                except (Exception, BaseException) as e_wv:
                    plugin.log(f"YM auth WebView creation failed: {e_wv}")
                    plugin._show_webview_error_dialog(
                        act,
                        on_manual=lambda: plugin._open_ym_token_input_dialog(act, on_done=on_success)
                    )
                    return

                is_closed = [False]
                dlg_ref = [None]
                real_dialog_ref = [None]
                token_found = [False]

                builder = AlertDialogBuilder(act)
                builder.set_title("Вход в Яндекс")

                container = LinearLayout(act)
                container.setOrientation(LinearLayout.VERTICAL)

                try:
                    dummy_et = EditText(act)
                    dummy_et.setVisibility(View.GONE)
                    container.addView(dummy_et)
                except Exception:
                    pass

                wv.setFocusable(True)
                wv.setFocusableInTouchMode(True)
                wv.requestFocus(View.FOCUS_DOWN)

                try:
                    class WVTouchListener(dynamic_proxy(View.OnTouchListener)):
                        def onTouch(self, v, event):
                            action = event.getAction()
                            if action in (0, 1):
                                if not v.hasFocus():
                                    v.requestFocus()
                                    v.requestFocusFromTouch()
                            return False

                    wv.setOnTouchListener(WVTouchListener())
                except Exception as e:
                    plugin.log(f"setOnTouchListener error: {e}")

                ws = wv.getSettings()
                ws.setJavaScriptEnabled(True)
                ws.setDomStorageEnabled(True)
                ws.setUserAgentString("Mozilla/5.0 (Linux; Android 13; SM-S918B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Mobile Safari/537.36")

                cm = CookieManager.getInstance()
                cm.setAcceptCookie(True)
                try:
                    cm.setAcceptThirdPartyCookies(wv, True)
                except Exception:
                    pass

                def _cleanup_webview():
                    try:
                        wv.stopLoading()
                        wv.loadUrl("about:blank")
                        wv.clearHistory()
                        p = wv.getParent()
                        if p:
                            p.removeView(wv)
                        wv.destroy()
                    except Exception:
                        pass

                def _dismiss_dialog():
                    try:
                        d = dlg_ref[0]
                        if d is not None and hasattr(d, "dismiss"):
                            d.dismiss()
                    except Exception:
                        pass
                    try:
                        rd = real_dialog_ref[0]
                        if rd is not None and hasattr(rd, "dismiss"):
                            rd.dismiss()
                    except Exception:
                        pass
                    _cleanup_webview()

                def _on_token_detected(token_str):
                    if token_found[0] or is_closed[0]:
                        return
                    token_found[0] = True
                    is_closed[0] = True
                    plugin.log("Yandex access_token detected, verifying...")

                    def _bg():
                        try:
                            ok, user_info = plugin._verify_token(token_str)
                            if not ok:
                                plugin.log(f"Yandex token verify failed: {user_info}")
                                token_found[0] = False
                                is_closed[0] = False
                                return

                            plugin.set_setting("yandex_token", token_str, reload_settings=True)
                            plugin.set_setting("yandex_enabled", True)
                            plugin.log(f"Yandex token saved successfully ({user_info})")

                            def _done_ui():
                                _dismiss_dialog()
                                BulletinHelper.show_success(L.g("token_saved", user_info))
                                if on_success:
                                    try:
                                        on_success()
                                    except Exception as ex_cb:
                                        plugin.log(f"on_success callback error: {ex_cb}")

                            run_on_ui_thread(_done_ui)
                        except Exception as ex:
                            plugin.log(f"Yandex auth verification error: {ex}")
                            token_found[0] = False
                            is_closed[0] = False

                    threading.Thread(target=_bg, daemon=True).start()

                def _check_url_for_token(url_val):
                    if not url_val or token_found[0]:
                        return False
                    url_str = str(url_val)
                    if "access_token=" in url_str:
                        m = re.search(r"access_token=([a-zA-Z0-9_\-\.]+)", url_str)
                        if m:
                            _on_token_detected(m.group(1).strip())
                            return True
                    return False

                wv.setWebViewClient(WebViewClient())

                params = LinearLayout.LayoutParams(-1, AndroidUtilities.dp(500))
                container.addView(wv, params)
                builder.set_view(container)

                def _on_close_clicked(d, *a):
                    is_closed[0] = True
                    try:
                        d.dismiss()
                    except Exception:
                        pass
                    _cleanup_webview()

                builder.set_negative_button(L.g("close"), _on_close_clicked)
                dlg = builder.create()
                dlg_ref[0] = dlg
                plugin._active_platforms_dialog = dlg
                dlg.show()

                real_dialog = None
                for obj in (dlg, builder):
                    if hasattr(obj, "get_dialog"):
                        try:
                            real_dialog = obj.get_dialog()
                            if real_dialog is not None:
                                break
                        except Exception:
                            pass
                    if hasattr(obj, "_dialog"):
                        try:
                            real_dialog = getattr(obj, "_dialog")
                            if real_dialog is not None:
                                break
                        except Exception:
                            pass

                if real_dialog is None:
                    real_dialog = dlg
                real_dialog_ref[0] = real_dialog

                try:
                    if hasattr(real_dialog, "setFocusable"):
                        real_dialog.setFocusable(True)
                except Exception as e:
                    plugin.log(f"setFocusable error: {e}")

                try:
                    win = None
                    if hasattr(real_dialog, "getWindow"):
                        win = real_dialog.getWindow()
                    elif hasattr(dlg, "getWindow"):
                        win = dlg.getWindow()

                    if win is not None:
                        win.clearFlags(
                            WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE
                            | WindowManager.LayoutParams.FLAG_ALT_FOCUSABLE_IM
                        )
                        win.setSoftInputMode(WindowManager.LayoutParams.SOFT_INPUT_ADJUST_RESIZE)
                except Exception as e:
                    plugin.log(f"window flags error: {e}")

                try:
                    class DismissProxy(dynamic_proxy(DialogInterface.OnDismissListener)):
                        def onDismiss(self, dialog):
                            is_closed[0] = True
                            _cleanup_webview()

                    if hasattr(real_dialog, "setOnDismissListener"):
                        real_dialog.setOnDismissListener(DismissProxy())
                except Exception as e:
                    plugin.log(f"setOnDismissListener error: {e}")

                auth_url = "https://oauth.yandex.ru/authorize?response_type=token&client_id=23cabbbdc6cd418abb4b39c32c41195d"
                plugin.log(f"Loading Yandex OAuth URL: {auth_url}")
                wv.loadUrl(auth_url)

                def _poll():
                    try:
                        for _ in range(600):
                            time.sleep(0.5)
                            if is_closed[0] or token_found[0]:
                                break
                            def _step():
                                try:
                                    u = wv.getUrl()
                                    if u:
                                        _check_url_for_token(u)
                                except Exception:
                                    pass
                            run_on_ui_thread(_step)
                    except Exception as e:
                        plugin.log(f"YM auth poll exception: {e}")

                threading.Thread(target=_poll, daemon=True).start()

            except Exception as e:
                plugin.log(f"YM auth open error: {e}")
                BulletinHelper.show_error(str(e))

        run_on_ui_thread(_ui)

    def _open_spotify_auth(self, view=None, switch_account: bool = False, on_success=None, *args, **kwargs):
        plugin = self
        act_hint = self._resolve_activity(view)

        def _ui():
            try:
                from org.telegram.ui.ActionBar import Theme
                from android.webkit import CookieManager, WebView, WebViewClient
                from android.widget import LinearLayout, EditText
                from android.view import View, WindowManager
                from android.content import DialogInterface

                act = plugin._resolve_activity(act_hint or view)
                if not act:
                    plugin.log("Spotify auth: could not resolve activity")
                    return

                is_closed = [False]
                dlg_ref = [None]
                real_dialog_ref = [None]
                exchanging = [False]

                builder = AlertDialogBuilder(act)
                builder.set_title(L.g("spotify_login_title"))

                container = LinearLayout(act)
                container.setOrientation(LinearLayout.VERTICAL)

                try:
                    dummy_et = EditText(act)
                    dummy_et.setVisibility(View.GONE)
                    container.addView(dummy_et)
                except Exception:
                    pass

                try:
                    wv = WebView(act)
                except (Exception, BaseException) as e_wv:
                    plugin.log(f"Spotify auth WebView creation failed: {e_wv}")
                    plugin._show_webview_error_dialog(
                        act,
                        on_manual=lambda: plugin._open_spotify_token_input_dialog(act, on_done=on_success)
                    )
                    return
                wv.setFocusable(True)
                wv.setFocusableInTouchMode(True)
                wv.requestFocus(View.FOCUS_DOWN)
                wv.setWebViewClient(WebViewClient())

                try:
                    class WVTouchListener(dynamic_proxy(View.OnTouchListener)):
                        def onTouch(self, v, event):
                            action = event.getAction()
                            if action in (0, 1):
                                if not v.hasFocus():
                                    v.requestFocus()
                                    v.requestFocusFromTouch()
                            return False

                    wv.setOnTouchListener(WVTouchListener())
                except Exception as e:
                    plugin.log(f"setOnTouchListener error: {e}")

                ws = wv.getSettings()
                ws.setJavaScriptEnabled(True)
                ws.setDomStorageEnabled(True)
                ws.setUserAgentString("Mozilla/5.0 (Linux; Android 13; SM-S918B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Mobile Safari/537.36")

                cm = CookieManager.getInstance()
                cm.setAcceptCookie(True)
                try:
                    cm.setAcceptThirdPartyCookies(wv, True)
                except Exception:
                    pass

                params = LinearLayout.LayoutParams(-1, AndroidUtilities.dp(500))
                container.addView(wv, params)
                builder.set_view(container)

                def _cleanup_webview():
                    try:
                        wv.stopLoading()
                        wv.loadUrl("about:blank")
                        wv.clearHistory()
                        p = wv.getParent()
                        if p:
                            p.removeView(wv)
                        wv.destroy()
                    except Exception:
                        pass

                def _dismiss_dialog():
                    d = dlg_ref[0]
                    rd = real_dialog_ref[0]
                    try:
                        if d is not None and hasattr(d, "dismiss"):
                            d.dismiss()
                    except Exception:
                        pass
                    try:
                        if rd is not None and hasattr(rd, "dismiss"):
                            rd.dismiss()
                    except Exception:
                        pass
                    _cleanup_webview()

                def _find_sp_dc():
                    try:
                        cm_inst = CookieManager.getInstance()
                        cm_inst.flush()
                        for u in ["https://open.spotify.com", "https://spotify.com", "https://accounts.spotify.com"]:
                            raw = cm_inst.getCookie(u) or ""
                            if "sp_dc=" in raw:
                                for pair in raw.split(";"):
                                    if "=" in pair:
                                        k, v = pair.strip().split("=", 1)
                                        if k.strip() == "sp_dc":
                                            return v.strip()
                    except Exception as e:
                        plugin.log(f"find_sp_dc error: {e}")
                    return None

                def _try_auth_with_sp_dc(sp_dc_val):
                    if exchanging[0] or is_closed[0]:
                        return
                    exchanging[0] = True
                    plugin.log(f"Found sp_dc cookie (len={len(sp_dc_val)}), exchanging for token...")

                    def _bg():
                        try:
                            token, err = plugin._exchange_sp_dc_for_token(sp_dc_val)
                            if not token:
                                plugin.log(f"Exchange failed: {err}")
                                exchanging[0] = False
                                return

                            ok, name = plugin._verify_spotify_token(token)
                            if not ok:
                                plugin.log(f"Token verification failed: {name}")
                                exchanging[0] = False
                                return

                            is_closed[0] = True
                            plugin.set_setting("spotify_token", token, reload_settings=False)
                            plugin.set_setting("spotify_sp_dc", sp_dc_val, reload_settings=False)
                            if name:
                                pass
                            if name:
                                plugin.set_setting("spotify_user_name", name, reload_settings=True)
                            else:
                                plugin.set_setting("spotify_token", token, reload_settings=True)
                            if hasattr(plugin, "reload_settings"):
                                try:
                                    plugin.reload_settings()
                                except Exception:
                                    pass

                            def _done_ui():
                                _dismiss_dialog()
                                msg = L.g("spotify_login_success")
                                if name:
                                    msg += f" ({name})"
                                BulletinHelper.show_success(msg)
                                if on_success:
                                    try:
                                        on_success()
                                    except Exception as ex_cb:
                                        plugin.log(f"on_success callback error: {ex_cb}")

                            run_on_ui_thread(_done_ui)
                        except Exception as ex:
                            plugin.log(f"try_auth_with_sp_dc exception: {ex}")
                            exchanging[0] = False

                    threading.Thread(target=_bg, daemon=True).start()

                def _check_cookies():
                    if is_closed[0] or exchanging[0]:
                        return
                    sp_dc = _find_sp_dc()
                    if sp_dc:
                        _try_auth_with_sp_dc(sp_dc)

                def _on_done_clicked(d, *a):
                    try:
                        plugin.log("Done clicked on Spotify auth dialog")
                        sp_dc = _find_sp_dc()
                        if sp_dc:
                            BulletinHelper.show_info(L.g("checking_spotify_token") if hasattr(L, "g") else "Проверка...")
                            _try_auth_with_sp_dc(sp_dc)
                        else:
                            BulletinHelper.show_error(L.g("spotify_status_not_connected"))
                    except Exception as ex:
                        plugin.log(f"spotify on_done_clicked error: {ex}")
                        BulletinHelper.show_error(str(ex))

                def _on_logout_clicked(d, *a):
                    try:
                        plugin._clear_spotify_session()
                        wv.loadUrl("https://accounts.spotify.com/en/logout")
                        BulletinHelper.show_info(L.g("spotify_logged_out"))
                    except Exception as ex:
                        plugin.log(f"spotify on_logout_clicked error: {ex}")

                def _on_close_clicked(d, *a):
                    is_closed[0] = True
                    try:
                        d.dismiss()
                    except Exception:
                        pass
                    _cleanup_webview()

                builder.set_positive_button(L.g("check_login_done") if hasattr(L, "g") else "Готово", _on_done_clicked)
                builder.set_neutral_button(L.g("logout") if hasattr(L, "g") else "Выйти", _on_logout_clicked)
                builder.set_negative_button(L.g("close"), _on_close_clicked)

                dlg = builder.create()
                dlg_ref[0] = dlg
                plugin._active_platforms_dialog = dlg
                dlg.show()

                real_dialog = None
                for obj in (dlg, builder):
                    if hasattr(obj, "get_dialog"):
                        try:
                            real_dialog = obj.get_dialog()
                            if real_dialog is not None:
                                break
                        except Exception:
                            pass
                    if hasattr(obj, "_dialog"):
                        try:
                            real_dialog = getattr(obj, "_dialog")
                            if real_dialog is not None:
                                break
                        except Exception:
                            pass

                if real_dialog is None:
                    real_dialog = dlg
                real_dialog_ref[0] = real_dialog

                try:
                    if hasattr(real_dialog, "setFocusable"):
                        real_dialog.setFocusable(True)
                except Exception as e:
                    plugin.log(f"setFocusable error: {e}")

                try:
                    win = None
                    if hasattr(real_dialog, "getWindow"):
                        win = real_dialog.getWindow()
                    elif hasattr(dlg, "getWindow"):
                        win = dlg.getWindow()

                    if win is not None:
                        win.clearFlags(
                            WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE
                            | WindowManager.LayoutParams.FLAG_ALT_FOCUSABLE_IM
                        )
                        win.setSoftInputMode(WindowManager.LayoutParams.SOFT_INPUT_ADJUST_RESIZE)
                except Exception as e:
                    plugin.log(f"window flags error: {e}")

                try:
                    class DismissProxy(dynamic_proxy(DialogInterface.OnDismissListener)):
                        def onDismiss(self, dialog):
                            is_closed[0] = True
                            _cleanup_webview()

                    if hasattr(real_dialog, "setOnDismissListener"):
                        real_dialog.setOnDismissListener(DismissProxy())
                except Exception as e:
                    plugin.log(f"setOnDismissListener error: {e}")

                login_url = "https://accounts.spotify.com/en/login?continue=https%3A%2F%2Fopen.spotify.com%2F"
                plugin.log(f"Loading Spotify login URL: {login_url}")
                wv.loadUrl(login_url)

                def _is_dlg_showing():
                    if is_closed[0]:
                        return False
                    for target in (real_dialog_ref[0], dlg_ref[0]):
                        if target is not None and hasattr(target, "isShowing"):
                            try:
                                return bool(target.isShowing())
                            except Exception:
                                pass
                    return True

                def _poll():
                    try:
                        for _ in range(300):
                            time.sleep(1)
                            if is_closed[0] or exchanging[0]:
                                break
                            if not _is_dlg_showing():
                                break
                            def _step():
                                _check_cookies()
                            run_on_ui_thread(_step)
                    except Exception as e:
                        plugin.log(f"spotify auth poll exception: {e}")

                threading.Thread(target=_poll, daemon=True).start()

            except Exception as e:
                plugin.log(f"spotify auth open error: {e}")
                BulletinHelper.show_error(str(e))

        run_on_ui_thread(_ui)

    def _fetch_spotify_history(self, token: str, days: int = 7) -> Tuple[List[Dict[str, Any]], str]:
        self.log(f"Fetching Spotify history: days={days}")
        clean_token = (token or "").strip()
        if not clean_token:
            clean_token = str(self.get_setting("spotify_token", "") or "").strip()
        if clean_token.lower().startswith("bearer "):
            clean_token = clean_token[7:].strip()

        if not clean_token:
            refreshed = self._silent_refresh_spotify()
            if refreshed:
                clean_token = refreshed
            else:
                raise ValueError("Spotify token not set")

        headers = {
            "Authorization": f"Bearer {clean_token}",
            "Accept": "application/json",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        }

        now_dt = datetime.now()
        now_date = now_dt.date()
        cutoff_date = now_date - timedelta(days=(days - 1) if days > 1 else 0)
        period_display = f"{cutoff_date.strftime('%d.%m.%Y')} — {now_date.strftime('%d.%m.%Y')}" if days > 1 else now_date.strftime("%d.%m.%Y")

        url = "https://api.spotify.com/v1/me/player/recently-played?limit=50"
        try:
            raw = self._fetch_bytes(url, headers=headers, timeout=15)
            self.log(f"Spotify response: {len(raw)} bytes")
            data = json.loads(raw.decode("utf-8", errors="ignore"))
            if "error" in data:
                err_msg = data["error"].get("message", "Unknown error")
                status = data["error"].get("status")
                if status == 401 or "expired" in err_msg.lower():
                    self.log("Spotify token expired, attempting silent refresh...")
                    refreshed = self._silent_refresh_spotify()
                    if refreshed:
                        headers["Authorization"] = f"Bearer {refreshed}"
                        raw = self._fetch_bytes(url, headers=headers, timeout=15)
                        data = json.loads(raw.decode("utf-8", errors="ignore"))
                        if "error" in data:
                            raise ValueError(f"Spotify API error: {data['error'].get('message')}")
                    else:
                        raise ValueError(f"Spotify API error: {err_msg}")
                else:
                    raise ValueError(f"Spotify API error: {err_msg}")
        except Exception as e_fetch:
            if "401" in str(e_fetch) or "expired" in str(e_fetch).lower():
                self.log("Spotify fetch 401, attempting silent refresh...")
                refreshed = self._silent_refresh_spotify()
                if refreshed:
                    headers["Authorization"] = f"Bearer {refreshed}"
                    raw = self._fetch_bytes(url, headers=headers, timeout=15)
                    data = json.loads(raw.decode("utf-8", errors="ignore"))
                else:
                    raise e_fetch
            else:
                raise e_fetch

        items = data.get("items", []) or []
        self.log(f"Spotify raw items count: {len(items)}")

        tracks = []
        for it in items:
            track_obj = it.get("track") or {}
            played_at_str = it.get("played_at") or ""
            t_id = str(track_obj.get("id") or "")
            title = str(track_obj.get("name") or "")
            if not title:
                continue

            artists_list = track_obj.get("artists", []) or []
            artists = ", ".join([
                str(a.get("name", "")) for a in artists_list
                if isinstance(a, dict) and a.get("name")
            ]) or "Unknown Artist"

            dur_ms = track_obj.get("duration_ms") or 0
            dur_sec = max(0, int(dur_ms) // 1000)

            played_date = now_date
            if played_at_str:
                try:
                    clean_ts = played_at_str.replace("Z", "+00:00")
                    dt = datetime.fromisoformat(clean_ts).astimezone()
                    played_date = dt.date()
                except Exception:
                    played_date = now_date

            if days == 1 and played_date != now_date:
                continue
            if days > 1 and played_date < cutoff_date:
                continue

            tracks.append({
                "id": t_id,
                "title": title,
                "artist": artists,
                "duration_sec": dur_sec,
                "date": played_date.strftime("%Y-%m-%d"),
            })

        return tracks, period_display

    def _sync_spotify_history(self, act):
        plugin = self
        token = str(plugin.get_setting("spotify_token", "") or "").strip()
        if not token:
            BulletinHelper.show_error(L.g("spotify_status_not_connected"))
            return

        def _bg():
            try:
                title = L.g("spotify_sync_title")
                plugin.dex.call("pyShowYmProgress", title)

                tracks, period_display = plugin._fetch_spotify_history(token, days=30)
                if not tracks:
                    plugin.dex.call("pyDismissYmProgress")
                    run_on_ui_thread(lambda: BulletinHelper.show_info(L.g("spotify_no_tracks")))
                    return

                total_tracks = len(tracks)
                import_batch = []
                total_added = 0
                total_skipped = 0

                for i, t in enumerate(tracks):
                    tid = f"sp_{t['id']}_{t['date']}"
                    if tid not in plugin._ym_synced_ids:
                        import_batch.append({
                            "id": tid,
                            "title": t["title"],
                            "artist": t["artist"],
                            "duration": t["duration_sec"],
                            "date": t["date"],
                            "track_url": f"https://open.spotify.com/track/{t['id']}" if t.get("id") else ""
                        })
                        plugin._ym_synced_ids.add(tid)
                        total_added += 1
                    else:
                        total_skipped += 1

                if import_batch:
                    plugin.dex.call("pyImportYmTracks", json.dumps(import_batch))
                    plugin._save_synced_ids()

                plugin._record_sync_time("sync_spotify_last_time")
                try:
                    plugin.dex.call("pyOnStatsDataChanged")
                except Exception:
                    pass

                plugin.dex.call("pyUpdateYmProgress", json.dumps({
                    "percent": 100,
                    "status": L.g("sync_finished"),
                    "added": total_added,
                    "skipped": total_skipped
                }))

                plugin.log(f"Spotify sync completed: imported {total_added} tracks (skipped {total_skipped})")
            except Exception as e:
                plugin.log(f"Spotify sync error: {e}\n{traceback.format_exc()}")
                plugin.dex.call("pyDismissYmProgress")
                run_on_ui_thread(lambda: BulletinHelper.show_error(str(e)))

        threading.Thread(target=_bg, daemon=True).start()

    def _schedule_startup_spotify_sync(self):
        if not self.get_setting("spotify_enabled", True):
            return

        plugin = self
        def _bg():
            try:
                time.sleep(16.0)
                token = str(plugin.get_setting("spotify_token", "") or "").strip()
                if not token:
                    token = plugin._silent_refresh_spotify()
                if not token:
                    return
                tracks, _ = plugin._fetch_spotify_history(token, days=7)
                if not tracks:
                    plugin._record_sync_time("sync_spotify_last_time")
                    try:
                        plugin.dex.call("pyOnStatsDataChanged")
                    except Exception:
                        pass
                    return
                sp_inst = str(plugin.get_setting("spotify_install_date", "") or "").strip()
                all_new_tracks = []
                for t in tracks:
                    if sp_inst and str(t.get("date") or "") < sp_inst:
                        continue
                    tid = f"sp_{t['id']}_{t['date']}"
                    if tid not in plugin._ym_synced_ids:
                        all_new_tracks.append({
                            "id": tid,
                            "title": t["title"],
                            "artist": t["artist"],
                            "duration": t["duration_sec"],
                            "date": t["date"],
                            "track_url": f"https://open.spotify.com/track/{t['id']}" if t.get("id") else ""
                        })
                        plugin._ym_synced_ids.add(tid)
                if all_new_tracks:
                    plugin.dex.call("pyImportYmTracks", json.dumps(all_new_tracks))
                    plugin._save_synced_ids()
                    plugin.log(f"Spotify startup sync: imported {len(all_new_tracks)} tracks")
                plugin._record_sync_time("sync_spotify_last_time")
                try:
                    plugin.dex.call("pyOnStatsDataChanged")
                except Exception:
                    pass
            except Exception as e:
                plugin.log(f"Spotify startup sync error: {e}")

        threading.Thread(target=_bg, daemon=True).start()

    def _confirm_and_sync_ym(self, act=None):
        token = str(self.get_setting("yandex_token", "") or "").strip()
        if not token:
            BulletinHelper.show_error(L.g("token_not_set"))
            return

        BulletinHelper.show_info(L.g("sync_loading"))

        def _bg_fetch():
            try:
                tabs = self._fetch_all_history(token)
                if not tabs:
                    run_on_ui_thread(lambda: BulletinHelper.show_info(L.g("sync_empty")))
                    return

                dated_tabs = [t for t in tabs if t.get("date")]
                if not dated_tabs:
                    run_on_ui_thread(lambda: BulletinHelper.show_info(L.g("sync_empty")))
                    return

                dated_tabs.sort(key=lambda t: str(t.get("date") or ""))
                dates = [str(t.get("date")) for t in dated_tabs]
                min_date = dates[0]
                max_date = dates[-1]

                def _fmt_date(d_str):
                    p = d_str.split("-")
                    return f"{p[2]}.{p[1]}.{p[0]}" if len(p) == 3 else d_str

                min_fmt = _fmt_date(min_date)
                max_fmt = _fmt_date(max_date)

                total_est_tracks = 0
                for t in dated_tabs:
                    groups = t.get("items", []) or []
                    for g in groups:
                        if isinstance(g, dict):
                            tr = g.get("tracks")
                            total_est_tracks += len(tr) if isinstance(tr, list) else 1

                def _show_confirm():
                    try:
                        dlg_act = act or (get_last_fragment().getParentActivity() if get_last_fragment() else None)
                        builder = AlertDialogBuilder(dlg_act) if dlg_act else AlertDialogBuilder()
                        builder.set_title("Синхронизация")
                        msg = f"Синхронизировать историю Яндекс Музыки?\n\nПериод: {min_fmt} — {max_fmt}\nДоступно треков: ~{total_est_tracks}"
                        builder.set_message(msg)
                        builder.set_positive_button(
                            "Да",
                            lambda *a, **k: self._start_full_ym_sync(dated_tabs, token, f"{min_fmt} — {max_fmt}")
                        )
                        builder.set_negative_button("Отмена", None)
                        builder.show()
                    except Exception as e_dlg:
                        self.log(f"Confirm dialog error: {e_dlg}")

                run_on_ui_thread(_show_confirm)
            except Exception as e:
                self.log(f"Fetch old history error: {e}\n{traceback.format_exc()}")

        threading.Thread(target=_bg_fetch, daemon=True).start()

    def _prompt_sync_scope(self, act, service_key: str, on_done=None):
        plugin = self
        act = self._resolve_activity(act)
        if not act:
            return

        name_map = {
            "ym": "Яндекс Музыка",
            "ytm": "YouTube Music",
            "spotify": "Spotify",
        }
        s_name = name_map.get(service_key, "сервиса")

        def _sync_all():
            if service_key == "ym":
                plugin.set_setting("ym_install_date", "")
                plugin._confirm_and_sync_ym(act)
            elif service_key == "ytm":
                plugin.set_setting("ytm_install_date", "")
                plugin._start_full_ytm_sync(act)
            elif service_key == "spotify":
                plugin.set_setting("spotify_install_date", "")
                plugin._sync_spotify_history(act)
            if callable(on_done):
                try:
                    on_done()
                except Exception:
                    pass

        def _sync_from_now():
            today_str = datetime.now().strftime("%Y-%m-%d")
            if service_key == "ym":
                plugin.set_setting("ym_install_date", today_str)
                token = str(plugin.get_setting("yandex_token", "") or "").strip()
                def _bg_ym():
                    try:
                        if not plugin._ym_synced_ids:
                            plugin._ym_synced_ids = plugin._load_synced_ids()
                        tabs = plugin._fetch_all_history(token)
                        for tab in (tabs or []):
                            for t in plugin._extract_tab_tracks(tab, token):
                                pid = t.get("play_id")
                                if pid:
                                    plugin._ym_synced_ids.add(pid)
                        plugin._save_synced_ids()
                        plugin._record_sync_time("sync_ym_last_time")
                        try:
                            plugin.dex.call("pyOnStatsDataChanged")
                        except Exception:
                            pass
                    except Exception as e:
                        plugin.log(f"YM sync from now init error: {e}")
                threading.Thread(target=_bg_ym, daemon=True).start()
                run_on_ui_thread(lambda: BulletinHelper.show_success("Яндекс Музыка: синхронизация с текущего момента"))

            elif service_key == "ytm":
                plugin.set_setting("ytm_install_date", today_str)
                cookie_str = str(plugin.get_setting("ytm_cookie", "") or "").strip()
                def _bg_ytm():
                    try:
                        if not plugin._ym_synced_ids:
                            plugin._ym_synced_ids = plugin._load_synced_ids()
                        tracks, _ = plugin._fetch_ytm_all_history(cookie_str, max_continuations=1)
                        for t in (tracks or []):
                            pid = t.get("play_id")
                            if pid:
                                plugin._ym_synced_ids.add(pid)
                        plugin._save_synced_ids()
                        plugin._record_sync_time("sync_ytm_last_time")
                        try:
                            plugin.dex.call("pyOnStatsDataChanged")
                        except Exception:
                            pass
                    except Exception as e:
                        plugin.log(f"YTM sync from now init error: {e}")
                threading.Thread(target=_bg_ytm, daemon=True).start()
                run_on_ui_thread(lambda: BulletinHelper.show_success("YouTube Music: синхронизация с текущего момента"))

            elif service_key == "spotify":
                plugin.set_setting("spotify_install_date", today_str)
                token = str(plugin.get_setting("spotify_token", "") or "").strip()
                def _bg_sp():
                    try:
                        if not plugin._ym_synced_ids:
                            plugin._ym_synced_ids = plugin._load_synced_ids()
                        tracks, _ = plugin._fetch_spotify_history(token, days=7)
                        for t in (tracks or []):
                            tid = f"sp_{t['id']}_{t['date']}"
                            plugin._ym_synced_ids.add(tid)
                        plugin._save_synced_ids()
                        plugin._record_sync_time("sync_spotify_last_time")
                        try:
                            plugin.dex.call("pyOnStatsDataChanged")
                        except Exception:
                            pass
                    except Exception as e:
                        plugin.log(f"Spotify sync from now init error: {e}")
                threading.Thread(target=_bg_sp, daemon=True).start()
                run_on_ui_thread(lambda: BulletinHelper.show_success("Spotify: синхронизация с текущего момента"))

            if callable(on_done):
                try:
                    on_done()
                except Exception:
                    pass

        b = AlertDialogBuilder(act)
        b.set_title(f"Синхронизация {s_name}")
        msg = (
            "Какие треки синхронизировать?\n\n"
            "1. Всю доступную историю — плагин загрузит всю историю прослушиваний, которую отдает сервис.\n\n"
            "2. С текущего момента — плагин будет учитывать только треки, прослушанные после подключения."
        )
        b.set_message(msg)
        b.set_positive_button("Вся история", lambda d, *a: (d.dismiss(), _sync_all()))
        b.set_neutral_button("С текущего момента", lambda d, *a: (d.dismiss(), _sync_from_now()))
        b.set_negative_button("Отмена", lambda d, *a: d.dismiss())
        b.show()

    def _open_external_platforms_dialog(self, view=None):
        plugin = self
        act_hint = self._resolve_activity(view)

        def _ui():
            try:
                plugin._update_service_sync_prefs()
                act = plugin._resolve_activity(act_hint or view)
                if not act:
                    plugin.log("MusicStats: failed to resolve activity for external platforms dialog")
                    try:
                        BulletinHelper.show_error("Не удалось открыть: экран не найден")
                    except Exception:
                        pass
                    return

                from org.telegram.ui.ActionBar import Theme
                from android.widget import LinearLayout, ScrollView, TextView
                from android.view import View, Gravity
                from android.graphics import Typeface
                from android.graphics.drawable import GradientDrawable
                from org.telegram.messenger import AndroidUtilities

                def dp(px):
                    return AndroidUtilities.dp(float(px))

                def _round_bg(color, radius_dp=22):
                    gd = GradientDrawable()
                    gd.setColor(to_signed(color))
                    gd.setCornerRadius(float(dp(radius_dp)))
                    return gd

                def _btn_bg(color, radius_dp=999):
                    gd = GradientDrawable()
                    gd.setColor(to_signed(color))
                    gd.setCornerRadius(float(dp(radius_dp)))
                    return gd

                bg_card = Theme.getColor(Theme.key_windowBackgroundGray)
                text_primary = Theme.getColor(Theme.key_dialogTextBlack)
                text_secondary = Theme.getColor(Theme.key_dialogTextGray)
                accent_color = Theme.getColor(Theme.key_featuredStickers_addButton)
                btn_bg_col = Theme.getColor(Theme.key_windowBackgroundWhite)
                btn_text_col = Theme.getColor(Theme.key_dialogTextBlack)
                status_ok = to_signed(0xFF10B981)
                status_warn = to_signed(0xFFF59E0B)
                status_none = Theme.getColor(Theme.key_dialogTextGray)

                if hasattr(plugin, "_active_platforms_dialog") and plugin._active_platforms_dialog:
                    try:
                        plugin._active_platforms_dialog.dismiss()
                    except Exception:
                        pass
                    plugin._active_platforms_dialog = None

                scroll = ScrollView(act)
                root = LinearLayout(act)
                root.setOrientation(LinearLayout.VERTICAL)
                root.setPadding(dp(16), dp(16), dp(16), dp(20))
                scroll.addView(root)

                dlg_ref = [None]

                def _dismiss_all():
                    plugin._update_service_sync_prefs()
                    try:
                        plugin.dex.call("pyOnStatsDataChanged")
                    except Exception:
                        pass
                    if dlg_ref[0]:
                        try:
                            dlg_ref[0].dismiss()
                        except Exception:
                            pass
                    if hasattr(plugin, "_active_platforms_dialog") and plugin._active_platforms_dialog:
                        try:
                            plugin._active_platforms_dialog.dismiss()
                        except Exception:
                            pass
                    plugin._active_platforms_dialog = None

                def _make_button(text, on_click_fn, is_accent=False):
                    btn = TextView(act)
                    btn.setText(text)
                    btn.setAllCaps(False)
                    btn.setTextSize(13)
                    btn.setTypeface(Typeface.create("sans-serif-medium", Typeface.NORMAL))
                    btn.setGravity(Gravity.CENTER)
                    if is_accent:
                        btn.setTextColor(to_signed(0xFFFFFFFF))
                        btn.setBackground(Theme.createSimpleSelectorRoundRectDrawable(dp(999), accent_color, Theme.getColor(Theme.key_featuredStickers_addButtonPressed)))
                    else:
                        btn.setTextColor(btn_text_col)
                        btn.setBackground(Theme.createSimpleSelectorRoundRectDrawable(dp(999), btn_bg_col, Theme.getColor(Theme.key_listSelector)))
                    btn.setPadding(dp(14), dp(10), dp(14), dp(10))
                    btn.setClickable(True)
                    btn.setFocusable(True)

                    from android_utils import OnClickListener
                    btn.setOnClickListener(OnClickListener(lambda v: on_click_fn()))
                    return btn

                def _confirm_delete(service_name, on_delete):
                    b = AlertDialogBuilder(act)
                    b.set_title("Удаление")
                    b.set_message(f"Удалить подключение к {service_name}?")
                    b.set_positive_button("Удалить", lambda d, *a: (d.dismiss(), on_delete()))
                    b.set_negative_button("Отмена", lambda d, *a: d.dismiss())
                    b.show()

                # ==========================================================
                # 1. YANDEX MUSIC CARD
                # ==========================================================
                card_ym = LinearLayout(act)
                card_ym.setOrientation(LinearLayout.VERTICAL)
                card_ym.setBackground(_round_bg(bg_card, 22))
                card_ym.setPadding(dp(16), dp(16), dp(16), dp(16))
                root.addView(card_ym)

                ym_header = LinearLayout(act)
                ym_header.setOrientation(LinearLayout.HORIZONTAL)
                ym_header.setGravity(Gravity.CENTER_VERTICAL)
                ym_header.setPadding(0, 0, 0, dp(14))
                card_ym.addView(ym_header)

                ym_title = TextView(act)
                ym_title.setText(L.g("ym_title"))
                ym_title.setTextSize(16)
                ym_title.setTypeface(Typeface.create("sans-serif-medium", Typeface.NORMAL))
                ym_title.setTextColor(text_primary)
                ym_header.addView(ym_title, LinearLayout.LayoutParams(0, -2, 1.0))

                ym_token = str(plugin.get_setting("yandex_token", "") or "").strip()
                ym_has_token = bool(ym_token)
                ym_enabled = bool(plugin.get_setting("yandex_enabled", True))

                ym_status = TextView(act)
                ym_status.setTextSize(12)
                ym_status.setTypeface(Typeface.create("sans-serif-medium", Typeface.NORMAL))
                if ym_has_token and ym_enabled:
                    ym_status.setText(L.g("ym_status_connected"))
                    ym_status.setTextColor(status_ok)
                elif ym_has_token and not ym_enabled:
                    ym_status.setText(L.g("status_disabled"))
                    ym_status.setTextColor(status_warn)
                else:
                    ym_status.setText(L.g("ym_status_not_connected"))
                    ym_status.setTextColor(status_none)
                ym_header.addView(ym_status)

                ym_btn_row = LinearLayout(act)
                ym_btn_row.setOrientation(LinearLayout.HORIZONTAL)
                card_ym.addView(ym_btn_row)

                def _on_ym_sync():
                    _dismiss_all()
                    plugin._confirm_and_sync_ym(act)

                def _on_ym_change():
                    b = AlertDialogBuilder(act)
                    b.set_title("Изменить авторизацию")
                    b.set_message("Выберите способ входа в Яндекс:")
                    b.set_positive_button("Войти", lambda d, *a: (d.dismiss(), plugin._open_ym_auth(view=act, on_success=lambda: (plugin._prompt_sync_scope(act, "ym", on_done=lambda: _ui()), _ui()))))
                    b.set_neutral_button("Ввести токен", lambda d, *a: (d.dismiss(), plugin._open_ym_token_input_dialog(act, on_done=lambda: (plugin._prompt_sync_scope(act, "ym", on_done=lambda: _ui()), _ui()))))
                    b.set_negative_button("Отмена", lambda d, *a: d.dismiss())
                    b.show()

                def _on_ym_disable():
                    plugin.set_setting("yandex_enabled", False)
                    BulletinHelper.show_info("Синхронизация Яндекс Музыки выключена")
                    _ui()

                def _on_ym_clear():
                    plugin.set_setting("yandex_token", "", reload_settings=True)
                    plugin.set_setting("yandex_enabled", True)
                    BulletinHelper.show_info(L.g("ym_token_cleared"))
                    _ui()

                def _on_ym_enable():
                    plugin.set_setting("yandex_enabled", True)
                    _ui()
                    plugin._prompt_sync_scope(act, "ym", on_done=lambda: _ui())

                if ym_has_token and ym_enabled:
                    b_sync = _make_button(L.g("ym_sync_history_btn"), _on_ym_sync, is_accent=True)
                    p_sync = LinearLayout.LayoutParams(0, -2, 1.2)
                    p_sync.rightMargin = dp(8)
                    ym_btn_row.addView(b_sync, p_sync)

                    b_edit = _make_button("Изменить", _on_ym_change)
                    p_edit = LinearLayout.LayoutParams(0, -2, 1.0)
                    p_edit.rightMargin = dp(8)
                    ym_btn_row.addView(b_edit, p_edit)

                    b_disc = _make_button("Отключить", _on_ym_disable)
                    p_disc = LinearLayout.LayoutParams(0, -2, 0.9)
                    ym_btn_row.addView(b_disc, p_disc)
                elif ym_has_token and not ym_enabled:
                    b_enable = _make_button("Включить", _on_ym_enable, is_accent=True)
                    p_enable = LinearLayout.LayoutParams(0, -2, 1.0)
                    p_enable.rightMargin = dp(8)
                    ym_btn_row.addView(b_enable, p_enable)

                    b_clear = _make_button("Удалить", lambda: _confirm_delete("Яндекс Музыке", _on_ym_clear))
                    p_clear = LinearLayout.LayoutParams(0, -2, 1.0)
                    ym_btn_row.addView(b_clear, p_clear)
                else:
                    b_ya_login = _make_button("Войти", lambda: (_dismiss_all(), plugin._open_ym_auth(view=act, on_success=lambda: (plugin._prompt_sync_scope(act, "ym", on_done=lambda: _ui()), _ui()))), is_accent=True)
                    p_ya = LinearLayout.LayoutParams(0, -2, 1.2)
                    p_ya.rightMargin = dp(8)
                    ym_btn_row.addView(b_ya_login, p_ya)

                    b_token_in = _make_button("Ввести токен", lambda: plugin._open_ym_token_input_dialog(act, on_done=lambda: (plugin._prompt_sync_scope(act, "ym", on_done=lambda: _ui()), _ui())))
                    p_token = LinearLayout.LayoutParams(0, -2, 1.0)
                    ym_btn_row.addView(b_token_in, p_token)

                # Spacing between cards
                spacer = View(act)
                root.addView(spacer, LinearLayout.LayoutParams(-1, dp(14)))

                # ==========================================================
                # 2. YOUTUBE MUSIC CARD
                # ==========================================================
                card_ytm = LinearLayout(act)
                card_ytm.setOrientation(LinearLayout.VERTICAL)
                card_ytm.setBackground(_round_bg(bg_card, 16))
                card_ytm.setPadding(dp(16), dp(16), dp(16), dp(16))
                root.addView(card_ytm)

                ytm_header = LinearLayout(act)
                ytm_header.setOrientation(LinearLayout.HORIZONTAL)
                ytm_header.setGravity(Gravity.CENTER_VERTICAL)
                ytm_header.setPadding(0, 0, 0, dp(14))
                card_ytm.addView(ytm_header)

                ytm_title = TextView(act)
                ytm_title.setText(L.g("ytm_title"))
                ytm_title.setTextSize(16)
                ytm_title.setTypeface(Typeface.create("sans-serif-medium", Typeface.NORMAL))
                ytm_title.setTextColor(text_primary)
                ytm_header.addView(ytm_title, LinearLayout.LayoutParams(0, -2, 1.0))

                ytm_cookie = str(plugin.get_setting("ytm_cookie", "") or "").strip()
                ytm_has_session = bool(ytm_cookie and ("SAPISID=" in ytm_cookie or "__Secure-3PAPISID=" in ytm_cookie))
                ytm_enabled = bool(plugin.get_setting("ytm_enabled", True))

                ytm_status = TextView(act)
                ytm_status.setTextSize(12)
                ytm_status.setTypeface(Typeface.create("sans-serif-medium", Typeface.NORMAL))
                if ytm_has_session and ytm_enabled:
                    ytm_status.setText(L.g("ytm_status_connected"))
                    ytm_status.setTextColor(status_ok)
                elif ytm_has_session and not ytm_enabled:
                    ytm_status.setText(L.g("status_disabled"))
                    ytm_status.setTextColor(status_warn)
                else:
                    ytm_status.setText(L.g("ytm_status_not_connected"))
                    ytm_status.setTextColor(status_none)
                ytm_header.addView(ytm_status)

                ytm_btn_row = LinearLayout(act)
                ytm_btn_row.setOrientation(LinearLayout.HORIZONTAL)
                card_ytm.addView(ytm_btn_row)

                def _on_ytm_sync():
                    b = AlertDialogBuilder(act)
                    b.set_title("Синхронизация")
                    b.set_message("Синхронизировать историю YouTube Music?\n\nБудет загружена доступная история прослушиваний.")
                    b.set_positive_button("Да", lambda d, *a: (d.dismiss(), _dismiss_all(), plugin._start_full_ytm_sync(act)))
                    b.set_negative_button("Отмена", lambda d, *a: d.dismiss())
                    b.show()

                def _on_ytm_change():
                    b = AlertDialogBuilder(act)
                    b.set_title("Сменить аккаунт?")
                    b.set_message("Данные текущей сессии будут стерты из плагина.")
                    b.set_positive_button("Сменить", lambda d, *a: (d.dismiss(), _dismiss_all(), plugin._clear_ytm_session(), plugin._open_ytm_auth(view=act, on_success=lambda: (plugin._prompt_sync_scope(act, "ytm", on_done=lambda: _ui()), _ui()))))
                    b.set_negative_button("Отмена", lambda d, *a: d.dismiss())
                    b.show()

                def _on_ytm_disable():
                    plugin.set_setting("ytm_enabled", False)
                    BulletinHelper.show_info("Синхронизация YouTube Music выключена")
                    _ui()

                def _on_ytm_clear():
                    plugin._clear_ytm_session()
                    plugin.set_setting("ytm_enabled", True)
                    BulletinHelper.show_info(L.g("ytm_logged_out"))
                    _ui()

                def _on_ytm_enable():
                    plugin.set_setting("ytm_enabled", True)
                    _ui()
                    plugin._prompt_sync_scope(act, "ytm", on_done=lambda: _ui())

                if ytm_has_session and ytm_enabled:
                    b_ysync = _make_button(L.g("ytm_sync_history_btn"), _on_ytm_sync, is_accent=True)
                    p_ysync = LinearLayout.LayoutParams(0, -2, 1.2)
                    p_ysync.rightMargin = dp(8)
                    ytm_btn_row.addView(b_ysync, p_ysync)

                    b_yswitch = _make_button("Изменить", _on_ytm_change)
                    p_yswitch = LinearLayout.LayoutParams(0, -2, 1.0)
                    p_yswitch.rightMargin = dp(8)
                    ytm_btn_row.addView(b_yswitch, p_yswitch)

                    b_ydisc = _make_button("Отключить", _on_ytm_disable)
                    p_ydisc = LinearLayout.LayoutParams(0, -2, 0.9)
                    ytm_btn_row.addView(b_ydisc, p_ydisc)
                elif ytm_has_session and not ytm_enabled:
                    b_yenable = _make_button("Включить", _on_ytm_enable, is_accent=True)
                    p_yenable = LinearLayout.LayoutParams(0, -2, 1.0)
                    p_yenable.rightMargin = dp(8)
                    ytm_btn_row.addView(b_yenable, p_yenable)

                    b_yclear = _make_button("Удалить", lambda: _confirm_delete("YouTube Music", _on_ytm_clear))
                    p_yclear = LinearLayout.LayoutParams(0, -2, 1.0)
                    ytm_btn_row.addView(b_yclear, p_yclear)
                else:
                    b_ylogin = _make_button("Войти", lambda: (_dismiss_all(), plugin._open_ytm_auth(view=act, on_success=lambda: (plugin._prompt_sync_scope(act, "ytm", on_done=lambda: _ui()), _ui()))), is_accent=True)
                    p_ylogin = LinearLayout.LayoutParams(-1, -2)
                    ytm_btn_row.addView(b_ylogin, p_ylogin)

                # Spacing between cards
                spacer2 = View(act)
                root.addView(spacer2, LinearLayout.LayoutParams(-1, dp(14)))

                # ==========================================================
                # 3. SPOTIFY CARD
                # ==========================================================
                card_sp = LinearLayout(act)
                card_sp.setOrientation(LinearLayout.VERTICAL)
                card_sp.setBackground(_round_bg(bg_card, 16))
                card_sp.setPadding(dp(16), dp(16), dp(16), dp(16))
                root.addView(card_sp)

                sp_header = LinearLayout(act)
                sp_header.setOrientation(LinearLayout.HORIZONTAL)
                sp_header.setGravity(Gravity.CENTER_VERTICAL)
                sp_header.setPadding(0, 0, 0, dp(14))
                card_sp.addView(sp_header)

                sp_title = TextView(act)
                sp_title.setText(L.g("spotify_title"))
                sp_title.setTextSize(16)
                sp_title.setTypeface(Typeface.create("sans-serif-medium", Typeface.NORMAL))
                sp_title.setTextColor(text_primary)
                sp_header.addView(sp_title, LinearLayout.LayoutParams(0, -2, 1.0))

                sp_token = str(plugin.get_setting("spotify_token", "") or "").strip()
                sp_has_session = bool(sp_token)
                sp_enabled = bool(plugin.get_setting("spotify_enabled", True))

                sp_status = TextView(act)
                sp_status.setTextSize(12)
                sp_status.setTypeface(Typeface.create("sans-serif-medium", Typeface.NORMAL))
                if sp_has_session and sp_enabled:
                    sp_status.setText(L.g("spotify_status_connected"))
                    sp_status.setTextColor(status_ok)
                elif sp_has_session and not sp_enabled:
                    sp_status.setText(L.g("status_disabled"))
                    sp_status.setTextColor(status_warn)
                else:
                    sp_status.setText(L.g("spotify_status_not_connected"))
                    sp_status.setTextColor(status_none)
                sp_header.addView(sp_status)

                sp_btn_row = LinearLayout(act)
                sp_btn_row.setOrientation(LinearLayout.HORIZONTAL)
                card_sp.addView(sp_btn_row)

                def _on_sp_sync():
                    b = AlertDialogBuilder(act)
                    b.set_title("Синхронизация")
                    b.set_message("Синхронизировать историю Spotify?\n\nПериод: за последние 30 дней\nБудут загружены недавние прослушивания.")
                    b.set_positive_button("Да", lambda d, *a: (d.dismiss(), _dismiss_all(), plugin._sync_spotify_history(act)))
                    b.set_negative_button("Отмена", lambda d, *a: d.dismiss())
                    b.show()

                def _on_sp_change():
                    b = AlertDialogBuilder(act)
                    b.set_title("Сменить аккаунт?")
                    b.set_message("Данные текущей сессии будут стерты из плагина.")
                    b.set_positive_button("Сменить", lambda d, *a: (d.dismiss(), _dismiss_all(), plugin._clear_spotify_session(), plugin._open_spotify_auth(view=act, switch_account=True, on_success=lambda: (plugin._prompt_sync_scope(act, "spotify", on_done=lambda: _ui()), _ui()))))
                    b.set_negative_button("Отмена", lambda d, *a: d.dismiss())
                    b.show()

                def _on_sp_disable():
                    plugin.set_setting("spotify_enabled", False)
                    BulletinHelper.show_info("Синхронизация Spotify выключена")
                    _ui()

                def _on_sp_clear():
                    plugin._clear_spotify_session()
                    plugin.set_setting("spotify_enabled", True)
                    BulletinHelper.show_info(L.g("spotify_logged_out"))
                    _ui()

                def _on_sp_enable():
                    plugin.set_setting("spotify_enabled", True)
                    _ui()
                    plugin._prompt_sync_scope(act, "spotify", on_done=lambda: _ui())

                if sp_has_session and sp_enabled:
                    b_spsync = _make_button(L.g("spotify_sync_history_btn"), _on_sp_sync, is_accent=True)
                    p_spsync = LinearLayout.LayoutParams(0, -2, 1.2)
                    p_spsync.rightMargin = dp(8)
                    sp_btn_row.addView(b_spsync, p_spsync)

                    b_spswitch = _make_button("Изменить", _on_sp_change)
                    p_spswitch = LinearLayout.LayoutParams(0, -2, 1.0)
                    p_spswitch.rightMargin = dp(8)
                    sp_btn_row.addView(b_spswitch, p_spswitch)

                    b_spdisc = _make_button("Отключить", _on_sp_disable)
                    p_spdisc = LinearLayout.LayoutParams(0, -2, 0.9)
                    sp_btn_row.addView(b_spdisc, p_spdisc)
                elif sp_has_session and not sp_enabled:
                    b_spenable = _make_button("Включить", _on_sp_enable, is_accent=True)
                    p_spenable = LinearLayout.LayoutParams(0, -2, 1.0)
                    p_spenable.rightMargin = dp(8)
                    sp_btn_row.addView(b_spenable, p_spenable)

                    b_spclear = _make_button("Удалить", lambda: _confirm_delete("Spotify", _on_sp_clear))
                    p_spclear = LinearLayout.LayoutParams(0, -2, 1.0)
                    sp_btn_row.addView(b_spclear, p_spclear)
                else:
                    b_splogin = _make_button("Войти", lambda: (_dismiss_all(), plugin._open_spotify_auth(view=act, on_success=lambda: (plugin._prompt_sync_scope(act, "spotify", on_done=lambda: _ui()), _ui()))), is_accent=True)
                    p_splogin = LinearLayout.LayoutParams(0, -2, 1.2)
                    p_splogin.rightMargin = dp(8)
                    sp_btn_row.addView(b_splogin, p_splogin)

                    b_sptoken = _make_button("Ввести токен", lambda: plugin._open_spotify_token_input_dialog(act, on_done=lambda: (plugin._prompt_sync_scope(act, "spotify", on_done=lambda: _ui()), _ui())))
                    p_sptoken = LinearLayout.LayoutParams(0, -2, 1.0)
                    sp_btn_row.addView(b_sptoken, p_sptoken)

                # Dialog setup
                builder = AlertDialogBuilder(act)
                builder.set_title(L.g("external_platforms_title"))
                builder.set_view(scroll)
                builder.set_positive_button(L.g("close"), lambda d, *a: d.dismiss())
                dlg = builder.create()
                dlg_ref[0] = dlg
                plugin._active_platforms_dialog = dlg
                dlg.show()

            except Exception as e:
                plugin.log(f"open external platforms error: {e}\n{traceback.format_exc()}")
                BulletinHelper.show_error(str(e))

        run_on_ui_thread(_ui)

    def _open_ym_token_input_dialog(self, act, on_done=None):
        plugin = self
        act = self._resolve_activity(act)
        if not act:
            return
        try:
            from org.telegram.ui.ActionBar import Theme
            from android.widget import LinearLayout, EditText
            from org.telegram.messenger import AndroidUtilities
            builder = AlertDialogBuilder(act)
            builder.set_title(L.g("ym_token_input_title"))

            container = LinearLayout(act)
            container.setOrientation(LinearLayout.VERTICAL)
            container.setPadding(AndroidUtilities.dp(20), AndroidUtilities.dp(8), AndroidUtilities.dp(20), AndroidUtilities.dp(8))

            et = EditText(act)
            et.setHint(L.g("ym_token_input_hint"))
            cur_tok = str(plugin.get_setting("yandex_token", "") or "")
            if cur_tok:
                et.setText(cur_tok)
                et.setSelection(len(cur_tok))
            container.addView(et)
            builder.set_view(container)

            def on_save(dialog, which):
                new_t = str(et.getText()).strip()
                plugin.set_setting("yandex_token", new_t, reload_settings=True)
                dialog.dismiss()
                BulletinHelper.show_success(L.g("ym_token_saved"))
                if on_done:
                    on_done()

            builder.set_positive_button(L.g("save"), on_save)
            builder.set_negative_button(L.g("close"), lambda d, *a: d.dismiss())
            builder.show()
        except Exception as e:
            plugin.log(f"token input dialog error: {e}")

    def _parse_ytm_date(self, shelf_title: str, last_date: Optional[datetime.date] = None) -> Optional[datetime.date]:
        if not shelf_title:
            return last_date
        st = shelf_title.strip().lower()
        now_d = datetime.now().date()
        if "сегодня" in st or "today" in st:
            return now_d
        if "вчера" in st or "yesterday" in st:
            return now_d - timedelta(days=1)
        if "позавчера" in st:
            return now_d - timedelta(days=2)

        ru_days = {"понедельник": 0, "вторник": 1, "среда": 2, "четверг": 3, "пятница": 4, "суббота": 5, "воскресенье": 6}
        en_days = {"monday": 0, "tuesday": 1, "wednesday": 2, "thursday": 3, "friday": 4, "saturday": 5, "sunday": 6}
        for name, wd in list(ru_days.items()) + list(en_days.items()):
            if name in st:
                diff = (now_d.weekday() - wd) % 7
                if diff == 0:
                    diff = 7
                return now_d - timedelta(days=diff)

        ru_months = {"янв": 1, "фев": 2, "мар": 3, "апр": 4, "май": 5, "мая": 5, "июн": 6, "июл": 7, "авг": 8, "сен": 9, "окт": 10, "ноя": 11, "дек": 12}
        en_months = {"jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6, "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12}
        all_months = dict(ru_months)
        all_months.update(en_months)

        m = re.search(r'(\d{1,2})\s+([а-яa-z]+)(?:\s+(\d{4}))?', st)
        if m:
            day_num = int(m.group(1))
            m_word = m.group(2)[:3]
            year_num = int(m.group(3)) if m.group(3) else now_d.year
            if m_word in all_months:
                month_num = all_months[m_word]
                if not m.group(3) and (month_num > now_d.month or (month_num == now_d.month and day_num > now_d.day)):
                    year_num -= 1
                try:
                    return datetime(year_num, month_num, day_num).date()
                except Exception:
                    pass

        m_num = re.search(r'(\d{1,2})[./](\d{1,2})(?:[./](\d{2,4}))?', st)
        if m_num:
            try:
                d_n = int(m_num.group(1))
                m_n = int(m_num.group(2))
                y_n = int(m_num.group(3)) if m_num.group(3) else now_d.year
                if y_n < 100:
                    y_n += 2000
                return datetime(y_n, m_n, d_n).date()
            except Exception:
                pass

        if "на этой неделе" in st or "this week" in st:
            return now_d - timedelta(days=max(2, (now_d.weekday() or 2)))
        if "на прошлой неделе" in st or "last week" in st:
            return now_d - timedelta(days=7)
        if "в этом месяце" in st or "this month" in st:
            return now_d - timedelta(days=14)
        if "в прошлом месяце" in st or "last month" in st:
            return now_d - timedelta(days=35)
        if "ранее" in st or "earlier" in st or "старше" in st or "older" in st:
            base = last_date or (now_d - timedelta(days=7))
            return base - timedelta(days=7)

        return last_date

    def _fetch_ytm_all_history(self, cookie_str: str, progress_cb=None, max_continuations: int = 60) -> Tuple[List[Dict[str, Any]], str]:
        self.log("Fetching full YTM history...")
        try:
            from android.webkit import CookieManager
            cm = CookieManager.getInstance()
            raw_music = cm.getCookie("https://music.youtube.com")
            if raw_music and ("SAPISID=" in raw_music or "__Secure-3PAPISID=" in raw_music):
                if raw_music != cookie_str:
                    cookie_str = raw_music
                    self.set_setting("ytm_cookie", cookie_str)
        except Exception as e:
            self.log(f"CookieManager note: {e}")

        match = re.search(r'(?:^|;\s*)__Secure-3PAPISID=([^;]+)', cookie_str)
        if not match:
            match = re.search(r'(?:^|;\s*)SAPISID=([^;]+)', cookie_str)
        if not match:
            raise ValueError("SAPISID cookie not found in session. Пожалуйста, выполните вход в YouTube Music.")

        sapisid = match.group(1).strip().strip('"')
        origin = "https://music.youtube.com"
        timestamp = int(time.time())
        hash_hex = hashlib.sha1(f"{timestamp} {sapisid} {origin}".encode("utf-8")).hexdigest()
        auth_header = f"SAPISIDHASH {timestamp}_{hash_hex}"

        client_ver = f"1.{datetime.now(timezone.utc).strftime('%Y%m%d')}.01.00"
        headers = {
            "Authorization": auth_header,
            "Cookie": cookie_str,
            "Content-Type": "application/json",
            "Origin": origin,
            "Referer": "https://music.youtube.com/",
            "X-Origin": origin,
            "X-Goog-AuthUser": "0",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        }

        payload = {
            "context": {
                "client": {
                    "clientName": "WEB_REMIX",
                    "clientVersion": client_ver,
                    "hl": "ru",
                    "gl": "RU",
                }
            },
            "browseId": "FEmusic_history",
        }
        body = json.dumps(payload).encode("utf-8")
        url = "https://music.youtube.com/youtubei/v1/browse?alt=json&key=AIzaSyC9XL3ZjWddXya6X74dJoCTL-WEYFDNX30"

        raw = self._fetch_bytes(url, headers=headers, data=body, timeout=15)
        data = json.loads(raw.decode("utf-8", errors="ignore"))

        sec_list_renderer = (
            data.get("contents", {})
            .get("singleColumnBrowseResultsRenderer", {})
            .get("tabs", [{}])[0]
            .get("tabRenderer", {})
            .get("content", {})
            .get("sectionListRenderer", {})
        ) or {}
        contents = sec_list_renderer.get("contents", []) or []

        def _extract_title_from_node(node):
            if not isinstance(node, dict):
                return ""
            title_obj = node.get("title")
            if title_obj:
                if isinstance(title_obj, str):
                    return title_obj.strip()
                if isinstance(title_obj, dict):
                    if "simpleText" in title_obj:
                        return str(title_obj["simpleText"]).strip()
                    runs = title_obj.get("runs", []) or []
                    t = "".join(r.get("text", "") for r in runs if isinstance(r, dict)).strip()
                    if t:
                        return t
            header = node.get("header")
            if isinstance(header, dict):
                for hk in ("itemSectionHeaderRenderer", "musicHeaderRenderer", "sectionHeaderRenderer", "shelfHeaderRenderer"):
                    h = header.get(hk)
                    if isinstance(h, dict):
                        t = _extract_title_from_node(h)
                        if t:
                            return t
            return ""

        auth_error_notice = None
        target_shelves = []
        for sec in contents:
            if not isinstance(sec, dict):
                continue
            # Auth error check
            msg_r = sec.get("messageRenderer") or sec.get("musicNotifierShelfRenderer")
            if msg_r:
                runs = msg_r.get("text", {}).get("runs", []) or msg_r.get("title", {}).get("runs", []) or []
                notice = "".join(r.get("text", "") for r in runs if isinstance(r, dict)).strip()
                if notice and any(w in notice.lower() for w in ("войдите", "sign in", "login", "аккаунт", "account")):
                    auth_error_notice = notice

            if "itemSectionRenderer" in sec:
                isr = sec["itemSectionRenderer"]
                sec_title = _extract_title_from_node(isr)
                isr_contents = isr.get("contents", []) or []
                for sub in isr_contents:
                    if not isinstance(sub, dict):
                        continue
                    renderer = sub.get("musicShelfRenderer") or sub.get("musicCarouselShelfRenderer")
                    if renderer:
                        shelf_title = _extract_title_from_node(renderer) or sec_title
                        target_shelves.append((shelf_title, renderer))
            else:
                renderer = sec.get("musicShelfRenderer") or sec.get("musicCarouselShelfRenderer")
                if renderer:
                    shelf_title = _extract_title_from_node(renderer) or _extract_title_from_node(sec)
                    target_shelves.append((shelf_title, renderer))

        if auth_error_notice:
            raise ValueError(f"{auth_error_notice} (требуется вход в YouTube Music)")

        def _find_continuation_token(sec_node, items_list):
            if isinstance(sec_node, dict):
                for c in sec_node.get("continuations", []) or []:
                    t = c.get("nextContinuationData", {}).get("continuation")
                    if t:
                        return str(t)
            for it in reversed(items_list or []):
                if isinstance(it, dict) and "continuationItemRenderer" in it:
                    c_cmd = it["continuationItemRenderer"].get("continuationEndpoint", {}).get("continuationCommand", {})
                    t = c_cmd.get("token")
                    if t:
                        return str(t)
            return None

        curr_token = _find_continuation_token(sec_list_renderer, contents)
        cont_step = 0
        max_steps = max(0, int(max_continuations))
        while curr_token and cont_step < max_steps:
            cont_step += 1
            if progress_cb:
                try:
                    progress_cb(cont_step, max_steps, len(target_shelves))
                except Exception:
                    pass

            cont_url = f"https://music.youtube.com/youtubei/v1/browse?continuation={urllib.parse.quote(curr_token)}&alt=json&key=AIzaSyC9XL3ZjWddXya6X74dJoCTL-WEYFDNX30"
            cont_payload = {"context": payload["context"]}
            try:
                cont_raw = self._fetch_bytes(
                    cont_url,
                    headers=headers,
                    data=json.dumps(cont_payload).encode("utf-8"),
                    timeout=15,
                )
                cont_data = json.loads(cont_raw.decode("utf-8", errors="ignore"))
            except Exception as ex:
                self.log(f"YTM continuation fetch exception: {ex}")
                break

            next_token = None
            new_sections = []

            # Format A
            sl_cont = cont_data.get("continuationContents", {}).get("sectionListContinuation", {})
            if sl_cont:
                sl_items = sl_cont.get("contents", []) or []
                new_sections.extend(sl_items)
                next_token = _find_continuation_token(sl_cont, sl_items)

            # Format B
            actions = cont_data.get("onResponseReceivedActions", []) or []
            for act in actions:
                act_items = act.get("appendContinuationItemsAction", {}).get("continuationItems", []) or []
                for it in act_items:
                    if isinstance(it, dict):
                        if "continuationItemRenderer" in it:
                            c_cmd = it["continuationItemRenderer"].get("continuationEndpoint", {}).get("continuationCommand", {})
                            if c_cmd.get("token"):
                                next_token = str(c_cmd.get("token"))
                        else:
                            new_sections.append(it)

            # Format C
            ms_cont = cont_data.get("continuationContents", {}).get("musicShelfContinuation", {})
            if ms_cont:
                ms_items = ms_cont.get("contents", []) or []
                if target_shelves and ms_items:
                    last_title, last_shelf = target_shelves[-1]
                    last_shelf.setdefault("contents", []).extend(ms_items)
                next_token = _find_continuation_token(ms_cont, ms_items)

            for sec in new_sections:
                if not isinstance(sec, dict):
                    continue
                if "itemSectionRenderer" in sec:
                    isr = sec["itemSectionRenderer"]
                    sec_title = _extract_title_from_node(isr)
                    isr_contents = isr.get("contents", []) or []
                    for sub in isr_contents:
                        if not isinstance(sub, dict):
                            continue
                        renderer = sub.get("musicShelfRenderer") or sub.get("musicCarouselShelfRenderer")
                        if renderer:
                            shelf_title = _extract_title_from_node(renderer) or sec_title
                            target_shelves.append((shelf_title, renderer))
                else:
                    renderer = sec.get("musicShelfRenderer") or sec.get("musicCarouselShelfRenderer")
                    if renderer:
                        shelf_title = _extract_title_from_node(renderer) or _extract_title_from_node(sec)
                        target_shelves.append((shelf_title, renderer))

            if not next_token or next_token == curr_token:
                break
            curr_token = next_token

        tracks = []
        curr_date = None
        for shelf_title, shelf in target_shelves:
            parsed_d = self._parse_ytm_date(shelf_title, curr_date)
            if parsed_d is not None:
                curr_date = parsed_d
            elif curr_date is None:
                # If the first shelf has no recognizable date, DO NOT default to today
                # unless its title explicitly contains "сегодня" or "today"!
                st_low = (shelf_title or "").strip().lower()
                if "сегодня" in st_low or "today" in st_low:
                    curr_date = datetime.now().date()
                else:
                    curr_date = datetime.now().date() - timedelta(days=1)

            date_str = curr_date.strftime("%Y-%m-%d")
            items = shelf.get("contents", []) or []
            for it in items:
                renderer = it.get("musicResponsiveListItemRenderer")
                if not renderer:
                    continue
                flex_cols = renderer.get("flexColumns", []) or []
                if not flex_cols:
                    continue

                col0_runs = (
                    flex_cols[0]
                    .get("musicResponsiveListItemFlexColumnRenderer", {})
                    .get("text", {})
                    .get("runs", [])
                ) or []
                title = "".join(r.get("text", "") for r in col0_runs).strip()
                video_id = ""
                for r in col0_runs:
                    endpoint = r.get("navigationEndpoint", {})
                    v_id = endpoint.get("watchEndpoint", {}).get("videoId")
                    if v_id:
                        video_id = str(v_id)
                        break

                col1_runs = (
                    flex_cols[1]
                    .get("musicResponsiveListItemFlexColumnRenderer", {})
                    .get("text", {})
                    .get("runs", [])
                ) if len(flex_cols) > 1 else []

                artist_parts = []
                for r in col1_runs:
                    t = r.get("text", "")
                    if t.strip() in ("•", "•", "/", "|"):
                        break
                    artist_parts.append(t)
                artist = "".join(artist_parts).strip() or "Unknown Artist"

                dur_sec = 0
                fixed_cols = renderer.get("fixedColumns", []) or []
                for fc in fixed_cols:
                    fixed_item = fc.get("musicResponsiveListItemFixedColumnRenderer", {})
                    text_obj = fixed_item.get("text", {})
                    dur_str = text_obj.get("simpleText") or ""
                    if not dur_str:
                        runs = text_obj.get("runs", []) or []
                        dur_str = "".join(r.get("text", "") for r in runs).strip()
                    if dur_str and re.match(r"^\d+:\d{2}(:\d{2})?$", dur_str.strip()):
                        parts = dur_str.strip().split(":")
                        try:
                            if len(parts) == 2:
                                dur_sec = int(parts[0]) * 60 + int(parts[1])
                            elif len(parts) == 3:
                                dur_sec = int(parts[0]) * 3600 + int(parts[1]) * 60 + int(parts[2])
                            break
                        except Exception:
                            dur_sec = 0

                if dur_sec == 0:
                    for fc in flex_cols:
                        fc_item = fc.get("musicResponsiveListItemFlexColumnRenderer", {})
                        for r in fc_item.get("text", {}).get("runs", []) or []:
                            clean_t = r.get("text", "").strip()
                            if re.match(r"^\d+:\d{2}(:\d{2})?$", clean_t):
                                parts = clean_t.split(":")
                                try:
                                    if len(parts) == 2:
                                        dur_sec = int(parts[0]) * 60 + int(parts[1])
                                    elif len(parts) == 3:
                                        dur_sec = int(parts[0]) * 3600 + int(parts[1]) * 60 + int(parts[2])
                                    break
                                except Exception:
                                    dur_sec = 0
                        if dur_sec > 0:
                            break

                if title:
                    p_id = f"ytm_{video_id}_{date_str}" if video_id else f"ytm_{artist}_{title}_{date_str}_{dur_sec}"
                    tracks.append({
                        "id": p_id,
                        "play_id": p_id,
                        "video_id": video_id,
                        "title": title,
                        "artist": artist,
                        "duration": dur_sec,
                        "date": date_str,
                    })

        self.log(f"YTM total tracks parsed: {len(tracks)}")
        return tracks, "YouTube Music"

    def _start_full_ytm_sync(self, act=None):
        plugin = self
        cookie_str = str(self.get_setting("ytm_cookie", "") or "").strip()
        if not cookie_str:
            BulletinHelper.show_error(L.g("ytm_not_authorized_yet"))
            return

        self.dex.call("pyShowYmProgress", "YouTube Music")

        def _bg_sync():
            total_added = 0
            total_skipped = 0
            try:
                self.log("YTM sync: starting background sync...")
                self.dex.call("pyUpdateYmProgress", json.dumps({
                    "percent": 5,
                    "status": L.g("sync_starting_ytm"),
                    "added": 0,
                    "skipped": 0
                }))

                def _progress_cb(step, max_s, shelves_cnt):
                    pct = min(45, 5 + int((step * 40) / max_s))
                    st_text = f"Загрузка истории... (шаг {step}, секций {shelves_cnt})"
                    plugin.dex.call("pyUpdateYmProgress", json.dumps({
                        "percent": pct,
                        "status": st_text,
                        "added": 0,
                        "skipped": 0
                    }))

                tracks, _ = self._fetch_ytm_all_history(cookie_str, progress_cb=_progress_cb)
                total_tracks_count = len(tracks)
                self.log(f"YTM sync: importing {total_tracks_count} tracks...")

                batch_size = 50
                batch = []
                for i, t in enumerate(tracks):
                    pid = t.get("play_id")
                    if pid and pid in self._ym_synced_ids:
                        total_skipped += 1
                    else:
                        if pid:
                            self._ym_synced_ids.add(pid)
                        total_added += 1
                        batch.append({
                            "id": pid,
                            "play_id": pid,
                            "date": t["date"],
                            "title": t["title"],
                            "artist": t["artist"],
                            "duration": t["duration"],
                            "track_url": f"https://music.youtube.com/watch?v={t['video_id']}" if t.get("video_id") else "",
                        })

                    if len(batch) >= batch_size or (i + 1 == total_tracks_count and batch):
                        self.dex.call("pyImportYmTracks", json.dumps(batch))
                        batch = []

                    if total_tracks_count > 0 and (i % 25 == 0 or i + 1 == total_tracks_count):
                        pct = 50 + int(((i + 1) * 50) / total_tracks_count)
                        st_text = f"Импорт трека {i + 1} из {total_tracks_count}..."
                        self.dex.call("pyUpdateYmProgress", json.dumps({
                            "percent": pct,
                            "status": st_text,
                            "added": total_added,
                            "skipped": total_skipped
                        }))

                self._save_synced_ids()
                self._record_sync_time("sync_ytm_last_time")
                try:
                    self.dex.call("pyOnStatsDataChanged")
                except Exception:
                    pass
                self.dex.call("pyFinishYmProgress", json.dumps({
                    "summary": L.g("sync_finished_ytm"),
                    "added": total_added,
                    "skipped": total_skipped
                }))
            except Exception as e:
                self.log(f"YTM sync error: {e}\n{traceback.format_exc()}")
                self.dex.call("pyFinishYmProgress", json.dumps({
                    "summary": f"Ошибка: {e}",
                    "added": total_added,
                    "skipped": total_skipped
                }))

        threading.Thread(target=_bg_sync, daemon=True).start()

    def _open_ytm_auth(self, view=None, on_success=None, *args, **kwargs):
        plugin = self
        act_hint = self._resolve_activity(view)

        def _ui():
            try:
                from org.telegram.ui.ActionBar import Theme
                from org.telegram.messenger import AndroidUtilities
                from android.webkit import CookieManager, WebView, WebViewClient
                from android.widget import LinearLayout, EditText
                from android.view import View, WindowManager
                from android.content import DialogInterface

                act = plugin._resolve_activity(act_hint or view)
                if not act:
                    plugin.log("YTM auth: could not resolve activity")
                    return

                is_closed = [False]
                dlg_ref = [None]
                real_dialog_ref = [None]

                def _get_all_ytm_cookies(cm):
                    collected = {}
                    urls = [
                        "https://youtube.com",
                        "https://music.youtube.com",
                    ]
                    for u in urls:
                        try:
                            raw = cm.getCookie(u)
                            if raw:
                                for pair in str(raw).split(";"):
                                    pair = pair.strip()
                                    if "=" in pair:
                                        k, v = pair.split("=", 1)
                                        k = k.strip()
                                        v = v.strip()
                                        if k:
                                            collected[k] = v
                        except Exception as e:
                            plugin.log(f"getCookie error for {u}: {e}")
                    cookie_str = "; ".join(f"{k}={v}" for k, v in collected.items())
                    return collected, cookie_str

                builder = AlertDialogBuilder(act)
                builder.set_title(L.g("ytm_login_title"))

                container = LinearLayout(act)
                container.setOrientation(LinearLayout.VERTICAL)

                try:
                    dummy_et = EditText(act)
                    dummy_et.setVisibility(View.GONE)
                    container.addView(dummy_et)
                except Exception:
                    pass

                try:
                    wv = WebView(act)
                except (Exception, BaseException) as e_wv:
                    plugin.log(f"YTM auth WebView creation failed: {e_wv}")
                    plugin._show_webview_error_dialog(act)
                    return
                wv.setFocusable(True)
                wv.setFocusableInTouchMode(True)
                wv.requestFocus(View.FOCUS_DOWN)
                wv.setWebViewClient(WebViewClient())

                try:
                    class WVTouchListener(dynamic_proxy(View.OnTouchListener)):
                        def onTouch(self, v, event):
                            action = event.getAction()
                            if action in (0, 1):
                                if not v.hasFocus():
                                    v.requestFocus()
                                    v.requestFocusFromTouch()
                            return False

                    wv.setOnTouchListener(WVTouchListener())
                except Exception as e:
                    plugin.log(f"setOnTouchListener error: {e}")

                ws = wv.getSettings()
                ws.setJavaScriptEnabled(True)
                ws.setDomStorageEnabled(True)
                ws.setUserAgentString("Mozilla/5.0 (Linux; Android 13; SM-S918B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Mobile Safari/537.36")

                cm = CookieManager.getInstance()
                cm.setAcceptCookie(True)
                try:
                    cm.setAcceptThirdPartyCookies(wv, True)
                except Exception:
                    pass

                params = LinearLayout.LayoutParams(-1, AndroidUtilities.dp(500))
                container.addView(wv, params)
                builder.set_view(container)

                def _cleanup_webview():
                    try:
                        wv.stopLoading()
                        wv.loadUrl("about:blank")
                        wv.clearHistory()
                        p = wv.getParent()
                        if p:
                            p.removeView(wv)
                        wv.destroy()
                    except Exception:
                        pass

                def _on_success(cookie_str):
                    if is_closed[0]:
                        return
                    is_closed[0] = True
                    plugin.set_setting("ytm_cookie", cookie_str, reload_settings=True)

                    def _dismiss_and_notify():
                        d = dlg_ref[0]
                        rd = real_dialog_ref[0]
                        try:
                            if d is not None and hasattr(d, "dismiss"):
                                d.dismiss()
                        except Exception:
                            pass
                        try:
                            if rd is not None and hasattr(rd, "dismiss"):
                                rd.dismiss()
                        except Exception:
                            pass
                        _cleanup_webview()
                        BulletinHelper.show_success(L.g("ytm_login_success"))
                        if callable(on_success):
                            try:
                                on_success()
                            except Exception as e_cb:
                                plugin.log(f"ytm on_success callback error: {e_cb}")

                    run_on_ui_thread(_dismiss_and_notify)

                def _on_done_clicked(d, *a):
                    try:
                        cm_inst = CookieManager.getInstance()
                        cm_inst.flush()
                        raw_music = cm_inst.getCookie("https://music.youtube.com") or ""
                        if "SAPISID=" in raw_music or "__Secure-3PAPISID=" in raw_music:
                            cookies_dict, cookie_str = _get_all_ytm_cookies(cm_inst)
                            _on_success(cookie_str)
                        else:
                            BulletinHelper.show_error(L.g("ytm_not_authorized_yet"))
                    except Exception as ex:
                        plugin.log(f"on_done_clicked error: {ex}")
                        BulletinHelper.show_error(str(ex))

                def _on_close_clicked(d, *a):
                    is_closed[0] = True
                    try:
                        d.dismiss()
                    except Exception:
                        pass
                    _cleanup_webview()

                builder.set_positive_button(L.g("check_login_done"), _on_done_clicked)
                builder.set_negative_button(L.g("close"), _on_close_clicked)

                dlg = builder.create()
                dlg_ref[0] = dlg
                plugin._active_platforms_dialog = dlg
                dlg.show()

                real_dialog = None
                for obj in (dlg, builder):
                    if hasattr(obj, "get_dialog"):
                        try:
                            real_dialog = obj.get_dialog()
                            if real_dialog is not None:
                                break
                        except Exception:
                            pass
                    if hasattr(obj, "_dialog"):
                        try:
                            real_dialog = getattr(obj, "_dialog")
                            if real_dialog is not None:
                                break
                        except Exception:
                            pass

                if real_dialog is None:
                    real_dialog = dlg
                real_dialog_ref[0] = real_dialog

                try:
                    if hasattr(real_dialog, "setFocusable"):
                        real_dialog.setFocusable(True)
                except Exception as e:
                    plugin.log(f"setFocusable error: {e}")

                try:
                    win = None
                    if hasattr(real_dialog, "getWindow"):
                        win = real_dialog.getWindow()
                    elif hasattr(dlg, "getWindow"):
                        win = dlg.getWindow()

                    if win is not None:
                        win.clearFlags(
                            WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE
                            | WindowManager.LayoutParams.FLAG_ALT_FOCUSABLE_IM
                        )
                        win.setSoftInputMode(WindowManager.LayoutParams.SOFT_INPUT_ADJUST_RESIZE)
                except Exception as e:
                    plugin.log(f"window flags error: {e}")

                try:
                    class DismissProxy(dynamic_proxy(DialogInterface.OnDismissListener)):
                        def onDismiss(self, dialog):
                            is_closed[0] = True
                            _cleanup_webview()

                    if hasattr(real_dialog, "setOnDismissListener"):
                        real_dialog.setOnDismissListener(DismissProxy())
                except Exception as e:
                    plugin.log(f"setOnDismissListener error: {e}")

                wv.loadUrl("https://accounts.google.com/ServiceLogin?service=youtube&continue=https://music.youtube.com/&prompt=select_account")

                def _is_dlg_showing():
                    if is_closed[0]:
                        return False
                    for target in (real_dialog_ref[0], dlg_ref[0]):
                        if target is not None and hasattr(target, "isShowing"):
                            try:
                                return bool(target.isShowing())
                            except Exception:
                                pass
                    return True

                def _poll():
                    try:
                        cm_inst = CookieManager.getInstance()
                        for _ in range(300):
                            time.sleep(1)
                            if is_closed[0]:
                                break
                            if not _is_dlg_showing():
                                break
                            raw_music = cm_inst.getCookie("https://music.youtube.com") or ""
                            if "SAPISID=" in raw_music or "__Secure-3PAPISID=" in raw_music:
                                cookies_dict, cookie_str = _get_all_ytm_cookies(cm_inst)
                                cm_inst.flush()
                                _on_success(cookie_str)
                                break
                    except Exception as e:
                        plugin.log(f"ytm auth poll exception: {e}")

                threading.Thread(target=_poll, daemon=True).start()

            except Exception as e:
                plugin.log(f"ytm auth open error: {e}")
                BulletinHelper.show_error(str(e))

        run_on_ui_thread(_ui)

    def _clear_ytm_session(self):
        self.set_setting("ytm_cookie", "", reload_settings=True)
        try:
            from android.webkit import CookieManager
            cm = CookieManager.getInstance()
            domains = (
                "https://music.youtube.com",
                "https://youtube.com",
                "https://accounts.google.com",
            )
            for domain in domains:
                try:
                    raw = cm.getCookie(domain)
                    if raw:
                        for part in str(raw).split(";"):
                            name = part.split("=", 1)[0].strip()
                            if name:
                                cm.setCookie(domain, f"{name}=; Max-Age=0")
                except Exception:
                    pass
            try:
                cm.flush()
            except Exception:
                pass
            self.log("YTM session cookies cleared")
        except Exception as e:
            self.log(f"clear ytm session error: {e}")

    def _schedule_startup_ytm_sync(self):
        if not self.get_setting("ytm_enabled", True):
            return
        cookie = str(self.get_setting("ytm_cookie", "") or "").strip()
        if not cookie:
            return

        plugin = self
        def _bg():
            for delay in (14.0, 28.0):
                time.sleep(delay)
                try:
                    plugin.log("YTM startup sync: checking history...")
                    tracks, _ = plugin._fetch_ytm_all_history(cookie, max_continuations=1)
                    if not tracks:
                        plugin._record_sync_time("sync_ytm_last_time")
                        try:
                            plugin.dex.call("pyOnStatsDataChanged")
                        except Exception:
                            pass
                        return
                    ytm_inst = str(plugin.get_setting("ytm_install_date", "") or "").strip()
                    new_tracks = []
                    for t in tracks:
                        if ytm_inst and str(t.get("date") or "") < ytm_inst:
                            continue
                        pid = t.get("play_id")
                        if pid and pid in plugin._ym_synced_ids:
                            continue
                        if pid:
                            plugin._ym_synced_ids.add(pid)
                        new_tracks.append({
                            "id": pid,
                            "play_id": pid,
                            "date": t["date"],
                            "title": t["title"],
                            "artist": t["artist"],
                            "duration": t["duration"],
                            "track_url": f"https://music.youtube.com/watch?v={t['video_id']}" if t.get("video_id") else "",
                        })
                    if new_tracks:
                        plugin.dex.call("pyImportYmTracks", json.dumps(new_tracks))
                        plugin._save_synced_ids()
                        plugin.log(f"YTM startup sync: imported {len(new_tracks)} new tracks")
                    plugin._record_sync_time("sync_ytm_last_time")
                    try:
                        plugin.dex.call("pyOnStatsDataChanged")
                    except Exception:
                        pass
                    break
                except Exception as e:
                    if plugin._is_network_error(e):
                        plugin.log(f"YTM startup sync: offline / DNS not ready ({e}), retrying...")
                        continue
                    else:
                        plugin.log(f"YTM startup sync failed: {e}")
                        break

        threading.Thread(target=_bg, daemon=True).start()


# __DEX_BEGIN__
# PLACEHOLDER
# __DEX_END__
