import re

with open('code/python.py', 'r', encoding='utf-8') as f:
    text = f.read()

# 1. Add _show_webview_error_dialog, _open_spotify_token_input_dialog, _open_ym_auth
new_helpers = '''
    def _show_webview_error_dialog(self, act, on_manual=None):
        if not act:
            return
        b = AlertDialogBuilder(act)
        b.set_title("Ошибка WebView")
        b.set_message(
            "Не удалось запустить Android System WebView на вашем устройстве.\\n\\n"
            "Возможные причины:\\n"
            "• Компонент 'Android System WebView' отключен или обновляется в Google Play\\n"
            "• В системе отключен Google Chrome\\n\\n"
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
        if not act:
            frag = get_last_fragment()
            act = frag.getParentActivity() if frag else None
        if not act:
            return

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
        hint_tv.setTextColor(to_signed(0xFF8B98A5))
        container.addView(hint_tv)

        et = EditText(act)
        cur_tok = str(plugin.get_setting("spotify_token", "") or "")
        cur_sp = str(plugin.get_setting("spotify_sp_dc", "") or "")
        et.setText(cur_sp if cur_sp else cur_tok)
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

        def _ui():
            try:
                from android.webkit import CookieManager, WebView, WebViewClient
                from android.widget import LinearLayout, EditText
                from android.view import View
                from org.telegram.messenger import AndroidUtilities

                frag = get_last_fragment()
                if not frag:
                    return
                act = frag.getParentActivity()
                if not act:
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
                        m = re.search(r"access_token=([a-zA-Z0-9_\\-\\.]+)", url_str)
                        if m:
                            _on_token_detected(m.group(1).strip())
                            return True
                    return False

                class YmWebViewClient(dynamic_proxy(WebViewClient)):
                    def onPageStarted(self, view, url, favicon):
                        _check_url_for_token(url)

                    def shouldOverrideUrlLoading(self, view, request):
                        url_str = ""
                        try:
                            if hasattr(request, "getUrl"):
                                url_str = str(request.getUrl().toString() or "")
                            else:
                                url_str = str(request or "")
                        except Exception:
                            url_str = str(request or "")
                        if _check_url_for_token(url_str):
                            return True
                        return False

                    def onPageFinished(self, view, url):
                        _check_url_for_token(url)

                wv.setWebViewClient(YmWebViewClient())

                params = LinearLayout.LayoutParams(-1, AndroidUtilities.dp(500))
                container.addView(wv, params)
                builder.set_view(container)

                def _on_close_clicked(d, *a):
                    is_closed[0] = True
                    try:
                        d.dismiss()
                    except Exception:
                        pass

                builder.set_negative_button(L.g("close"), _on_close_clicked)
                dlg = builder.create()
                dlg_ref[0] = dlg
                dlg.show()
                real_dialog_ref[0] = dlg

                auth_url = "https://oauth.yandex.ru/authorize?response_type=token&client_id=23cabbbdc6cd418abb4b39c32c41195d"
                plugin.log(f"Loading Yandex OAuth URL: {auth_url}")
                wv.loadUrl(auth_url)

                def _poll():
                    try:
                        for _ in range(300):
                            time.sleep(1)
                            if is_closed[0] or token_found[0]:
                                break
                            def _step():
                                try:
                                    u = wv.getUrl()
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
'''

# Insert new_helpers before def _open_spotify_auth
anchor_spotify_auth = '    def _open_spotify_auth(self,'
if anchor_spotify_auth in text:
    text = text.replace(anchor_spotify_auth, new_helpers + '\n' + anchor_spotify_auth, 1)
    print("Inserted new helpers successfully")
else:
    print("Error: anchor_spotify_auth not found")

# Wrap WebView creation in _open_spotify_auth
old_sp_wv = '''                wv = WebView(act)
                wv.setFocusable(True)'''
new_sp_wv = '''                try:
                    wv = WebView(act)
                except (Exception, BaseException) as e_wv:
                    plugin.log(f"Spotify auth WebView creation failed: {e_wv}")
                    plugin._show_webview_error_dialog(
                        act,
                        on_manual=lambda: plugin._open_spotify_token_input_dialog(act, on_done=on_success)
                    )
                    return
                wv.setFocusable(True)'''
text = text.replace(old_sp_wv, new_sp_wv, 1)

# Wrap WebView creation in _open_ytm_auth
old_ytm_wv = '''                wv = WebView(act)
                wv.setFocusable(True)
                wv.setFocusableInTouchMode(True)
                wv.requestFocus(View.FOCUS_DOWN)
                wv.setWebViewClient(WebViewClient())'''
new_ytm_wv = '''                try:
                    wv = WebView(act)
                except (Exception, BaseException) as e_wv:
                    plugin.log(f"YTM auth WebView creation failed: {e_wv}")
                    plugin._show_webview_error_dialog(act)
                    return
                wv.setFocusable(True)
                wv.setFocusableInTouchMode(True)
                wv.requestFocus(View.FOCUS_DOWN)
                wv.setWebViewClient(WebViewClient())'''
text = text.replace(old_ytm_wv, new_ytm_wv, 1)

with open('code/python.py', 'w', encoding='utf-8', newline='') as f:
    f.write(text)

print("Part 2 successfully applied")
