# -*- coding: utf-8 -*-
from typing import Any, List, Optional
import base64
import os
import traceback
import zlib
import threading

from java import jclass, dynamic_proxy
from android.os import Bundle
from org.telegram.messenger import ApplicationLoader, LocaleController, UserConfig, FileLoader

from base_plugin import BasePlugin, MethodHook
from client_utils import get_last_fragment, send_document
from android_utils import run_on_ui_thread
from ui.alert import AlertDialogBuilder
from ui.bulletin import BulletinHelper
from ui.settings import (
    Divider,
    Header,
    Switch,
    Text,
)

__id__ = "music_stats"
__name__ = "Music Stats"
__description__ = (
    "[RU]: Подробная статистика прослушивания музыки в Telegram: общее время, количество треков, "
    "графики активности за неделю, месяц и год, рекорды и топ песен дня.\n\n"
    "[EN]: Detailed music playback statistics in Telegram: total listening time, track count, "
    "activity charts for week, month, and year, records, and top songs of the day."
)
__author__ = "@itNotMax - @MaxExteraPlugins"
__version__ = "1.0.9"
__icon__ = "MaxExteraPluginsStickers/33"
__min_version__ = "12.10.6"
__app_version__ = ">=12.10.6"

ENTRY_CLASS = "com.exteraplugins.music_stats.Main"
DEX_BEGIN = "__DEX_BEGIN__"
DEX_END = "__DEX_END__"


class L:
    _T = {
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
        "ignore_accounts": {
            "ru": "Игнорировать аккаунты",
            "en": "Separate by accounts",
        },
        "ignore_accounts_sub": {
            "ru": "Вкл: у каждого аккаунта своя статистика; Выкл: общая статистика",
            "en": "On: separate stats for each account; Off: shared stats for all",
        },
        "show_in_settings": {
            "ru": "Кнопка в главных настройках",
            "en": "Button in Telegram Settings",
        },
        "show_in_settings_sub": {
            "ru": "Отображать кнопку «Music Stats» во вкладке настроек Telegram",
            "en": "Show 'Music Stats' button in the Telegram settings tab",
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
    }

    @classmethod
    def g(cls, key: str) -> str:
        try:
            lang = LocaleController.getInstance().getCurrentLocale().getLanguage()
        except Exception:
            lang = "ru"
        is_ru = lang.startswith("ru")
        entry = cls._T.get(key)
        if not entry:
            return key
        if is_ru:
            return entry.get("ru", entry.get("en", key))
        return entry.get("en", key)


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
                return m.invoke(None, *args)
        if methods:
            return methods[0].invoke(None, *args)
        return None

    def _read_payload(self) -> bytes:
        with open(__file__, "r", encoding="utf-8") as f:
            t = f.read()
        if "# " + DEX_BEGIN not in t or "# " + DEX_END not in t:
            raise RuntimeError("DEX markers missing in plugin file")
        b = t.split("# " + DEX_BEGIN, 1)[1].split("# " + DEX_END, 1)[0]
        p = "".join(l.strip()[1:].strip() for l in b.splitlines() if l.strip().startswith("#"))
        if not p:
            raise RuntimeError("DEX payload empty")
        return zlib.decompress(base64.b64decode(p))


class MusicStats(BasePlugin):

    def __init__(self):
        super().__init__()
        self.dex = Dex(ENTRY_CLASS)
        self._unhooks = []

    def on_plugin_load(self):
        self.log("music_stats: plugin loaded")
        self.dex.load()
        self._install_open_hook()

    def on_plugin_unload(self):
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
                    msg = args[0]
                    if msg is None:
                        return
                    if "MessageObject" not in str(msg.getClass().getName()):
                        return
                    fn = str(msg.getFileName())
                    if not fn.endswith(".ms_backup"):
                        return
                    param.setResult(True)
                    run_on_ui_thread(lambda: plugin._handle_backup_file(msg))
                except Exception as ex:
                    plugin.log(f"openForView hook error: {ex}")

        try:
            AU = jclass("org.telegram.messenger.AndroidUtilities")
            for m in AU.getDeclaredMethods():
                if str(m.getName()) == "openForView":
                    m.setAccessible(True)
                    u = self.hook_method(m, OpenForViewHook())
                    if u:
                        self._unhooks.append(u)
        except Exception as e:
            self.log(f"openForView hook install error: {e}")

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
        except Exception as e:
            self.log(f"handle_backup_file error: {e}\n{traceback.format_exc()}")
            BulletinHelper.show_error(L.g("import_error"))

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

    def _on_separate_accounts_change(self, value: bool):
        try:
            self.dex.call("pySetSeparateAccounts", bool(value))
        except Exception as e:
            self.log(f"separate accounts change error: {e}")

    def create_settings(self) -> List[Any]:
        items: List[Any] = []

        # Section 1: Music Statistics Screen
        items.append(Header(text=L.g("stats_section")))

        summary = ""
        try:
            res = self.dex.call("pyGetSummary")
            if res:
                summary = str(res)
        except Exception:
            pass
        if not summary:
            summary = L.g("open_stats_sub")

        items.append(
            Text(
                text=L.g("open_stats"),
                subtext=summary,
                icon="msg_round_listen",
                on_click=lambda view=None, *a, **k: self._open_stats(view),
            )
        )

        items.append(Divider())

        # Section 2: Display & Account Settings
        items.append(Header(text=L.g("settings_section")))
        items.append(
            Switch(
                key="separate_accounts",
                text=L.g("ignore_accounts"),
                default=True,
                subtext=L.g("ignore_accounts_sub"),
                icon="msg_user",
                on_change=lambda v: self._on_separate_accounts_change(v),
            )
        )
        items.append(
            Switch(
                key="show_in_settings",
                text=L.g("show_in_settings"),
                default=True,
                subtext=L.g("show_in_settings_sub"),
                icon="msg_settings",
                on_change=lambda v: self._on_show_in_settings_change(v),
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

        return items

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

    def _confirm_reset_stats(self, view=None, *args, **kwargs):
        self.log(f"music_stats: _confirm_reset_stats called with view={view}")
        act = None
        if view is not None:
            try:
                ctx = view.getContext()
                if ctx:
                    act = ctx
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
            try:
                from org.telegram.ui import LaunchActivity
                act = LaunchActivity.instance
            except Exception:
                pass

        if not act:
            self.log("Cannot show dialog: activity is null")
            return

        def on_reset(dialog, which):
            try:
                dialog.dismiss()
            except Exception:
                pass
            self.dex.call("pyResetStats")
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


# __DEX_BEGIN__
# PLACEHOLDER
# __DEX_END__
