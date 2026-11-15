# -*- coding: utf-8 -*-
with open('code/python.py', 'r', encoding='utf-8') as f:
    py = f.read()

# Update version
py = py.replace('__version__ = "1.0.9"', '__version__ = "1.0.10"')

# Update _install_open_hook and _handle_backup_file
old_hook_code = '''    def _install_open_hook(self):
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
            self.log(f"handle_backup_file error: {e}\\n{traceback.format_exc()}\")
            BulletinHelper.show_error(L.g("import_error"))'''

new_hook_code = '''    def _install_open_hook(self):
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
            self.log(f"handle_backup_file error: {e}\\n{traceback.format_exc()}")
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
        builder.show()'''

if old_hook_code in py:
    py = py.replace(old_hook_code, new_hook_code)
    print("Replaced _install_open_hook and _handle_backup_file")
else:
    print("WARNING: old_hook_code not found")

with open('code/python.py', 'w', encoding='utf-8') as f:
    f.write(py)

print("Saved code/python.py successfully!")
