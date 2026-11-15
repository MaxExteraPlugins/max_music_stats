with open('code/python.py', 'r', encoding='utf-8') as f:
    text = f.read()

start_marker = '    def _open_external_platforms_dialog(self, view=None):'
end_marker = '    def _open_ym_token_input_dialog(self, act, on_done=None):'

start_idx = text.find(start_marker)
end_idx = text.find(end_marker)

if start_idx == -1 or end_idx == -1:
    print(f"Error: markers not found ({start_idx}, {end_idx})")
    exit(1)

new_dialog_code = '''    def _confirm_and_sync_ym(self, act=None):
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
                        msg = f"Синхронизировать историю Яндекс Музыки?\\n\\nПериод: {min_fmt} — {max_fmt}\\nДоступно треков: ~{total_est_tracks}"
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
                self.log(f"Fetch old history error: {e}\\n{traceback.format_exc()}")

        threading.Thread(target=_bg_fetch, daemon=True).start()

    def _open_external_platforms_dialog(self, view=None):
        plugin = self

        def _ui():
            try:
                frag = get_last_fragment()
                act = frag.getParentActivity() if frag else None
                if not act:
                    return

                from android.widget import LinearLayout, ScrollView, TextView
                from android.view import View, Gravity
                from android.graphics import Typeface
                from android.graphics.drawable import GradientDrawable
                from org.telegram.messenger import AndroidUtilities

                def dp(px):
                    return AndroidUtilities.dp(float(px))

                def _round_bg(color, radius_dp=16):
                    gd = GradientDrawable()
                    gd.setColor(to_signed(color))
                    gd.setCornerRadius(float(dp(radius_dp)))
                    return gd

                def _btn_bg(color, radius_dp=10):
                    gd = GradientDrawable()
                    gd.setColor(to_signed(color))
                    gd.setCornerRadius(float(dp(radius_dp)))
                    return gd

                bg_card = to_signed(0xFF141923)
                text_primary = to_signed(0xFFFFFFFF)
                text_secondary = to_signed(0xFF8B98A5)
                accent_color = to_signed(0xFF818CF8)
                btn_bg_col = to_signed(0xFF1E2638)
                btn_text_col = to_signed(0xFFDCE2EC)
                status_ok = to_signed(0xFF4ADE80)
                status_warn = to_signed(0xFFF59E0B)
                status_none = to_signed(0xFF94A3B8)

                scroll = ScrollView(act)
                root = LinearLayout(act)
                root.setOrientation(LinearLayout.VERTICAL)
                root.setPadding(dp(16), dp(16), dp(16), dp(20))
                scroll.addView(root)

                dlg_ref = [None]

                def _dismiss_all():
                    if dlg_ref[0]:
                        try:
                            dlg_ref[0].dismiss()
                        except Exception:
                            pass

                def _make_button(text, on_click_fn, is_accent=False):
                    btn = TextView(act)
                    btn.setText(text)
                    btn.setTextSize(13)
                    btn.setTypeface(Typeface.create("sans-serif-medium", Typeface.NORMAL))
                    btn.setGravity(Gravity.CENTER)
                    b_color = accent_color if is_accent else btn_bg_col
                    t_color = to_signed(0xFFFFFFFF) if is_accent else btn_text_col
                    btn.setTextColor(to_signed(t_color))
                    btn.setBackground(_btn_bg(b_color, 10))
                    btn.setPadding(dp(12), dp(9), dp(12), dp(9))
                    btn.setClickable(True)
                    btn.setFocusable(True)

                    from android_utils import OnClickListener
                    btn.setOnClickListener(OnClickListener(lambda v: on_click_fn()))
                    return btn

                def _show_disconnect_dialog(service_name, on_disable, on_clear):
                    b = AlertDialogBuilder(act)
                    b.set_title("Отключение")
                    b.set_message("Что вы хотите сделать?")
                    b.set_positive_button(
                        "Выключить",
                        lambda d, *a: (d.dismiss(), on_disable())
                    )
                    b.set_neutral_button(
                        "Выключить и очистить",
                        lambda d, *a: (d.dismiss(), on_clear())
                    )
                    b.set_negative_button("Отмена", lambda d, *a: d.dismiss())
                    b.show()

                # ==========================================================
                # 1. YANDEX MUSIC CARD
                # ==========================================================
                card_ym = LinearLayout(act)
                card_ym.setOrientation(LinearLayout.VERTICAL)
                card_ym.setBackground(_round_bg(bg_card, 16))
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
                    b.set_positive_button("Войти через Яндекс", lambda d, *a: (d.dismiss(), plugin._open_ym_auth(on_success=lambda: _ui())))
                    b.set_neutral_button("Ввести токен", lambda d, *a: (d.dismiss(), plugin._open_ym_token_input_dialog(act, on_done=lambda: _ui())))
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
                    BulletinHelper.show_success("Синхронизация Яндекс Музыки включена")
                    _ui()

                if ym_has_token and ym_enabled:
                    b_sync = _make_button(L.g("ym_sync_history_btn"), _on_ym_sync, is_accent=True)
                    p_sync = LinearLayout.LayoutParams(0, -2, 1.2)
                    p_sync.rightMargin = dp(8)
                    ym_btn_row.addView(b_sync, p_sync)

                    b_edit = _make_button("Изменить", _on_ym_change)
                    p_edit = LinearLayout.LayoutParams(0, -2, 1.0)
                    p_edit.rightMargin = dp(8)
                    ym_btn_row.addView(b_edit, p_edit)

                    b_disc = _make_button("Отключить", lambda: _show_disconnect_dialog("Яндекс", _on_ym_disable, _on_ym_clear))
                    p_disc = LinearLayout.LayoutParams(0, -2, 0.9)
                    ym_btn_row.addView(b_disc, p_disc)
                elif ym_has_token and not ym_enabled:
                    b_enable = _make_button("Включить", _on_ym_enable, is_accent=True)
                    p_enable = LinearLayout.LayoutParams(0, -2, 1.0)
                    p_enable.rightMargin = dp(8)
                    ym_btn_row.addView(b_enable, p_enable)

                    b_clear = _make_button("Очистить", _on_ym_clear)
                    p_clear = LinearLayout.LayoutParams(0, -2, 1.0)
                    ym_btn_row.addView(b_clear, p_clear)
                else:
                    b_ya_login = _make_button("Войти через Яндекс", lambda: (_dismiss_all(), plugin._open_ym_auth(on_success=lambda: _ui())), is_accent=True)
                    p_ya = LinearLayout.LayoutParams(0, -2, 1.2)
                    p_ya.rightMargin = dp(8)
                    ym_btn_row.addView(b_ya_login, p_ya)

                    b_token_in = _make_button("Ввести токен", lambda: plugin._open_ym_token_input_dialog(act, on_done=lambda: _ui()))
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
                    b.set_message("Синхронизировать историю YouTube Music?\\n\\nБудет загружена доступная история прослушиваний.")
                    b.set_positive_button("Да", lambda d, *a: (d.dismiss(), _dismiss_all(), plugin._start_full_ytm_sync(act)))
                    b.set_negative_button("Отмена", lambda d, *a: d.dismiss())
                    b.show()

                def _on_ytm_change():
                    b = AlertDialogBuilder(act)
                    b.set_title("Сменить аккаунт?")
                    b.set_message("Данные текущей сессии будут стерты из плагина.")
                    b.set_positive_button("Сменить", lambda d, *a: (d.dismiss(), _dismiss_all(), plugin._clear_ytm_session(), plugin._open_ytm_auth(on_success=lambda: _ui())))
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
                    BulletinHelper.show_success("Синхронизация YouTube Music включена")
                    _ui()

                if ytm_has_session and ytm_enabled:
                    b_ysync = _make_button(L.g("ytm_sync_history_btn"), _on_ytm_sync, is_accent=True)
                    p_ysync = LinearLayout.LayoutParams(0, -2, 1.2)
                    p_ysync.rightMargin = dp(8)
                    ytm_btn_row.addView(b_ysync, p_ysync)

                    b_yswitch = _make_button("Изменить", _on_ytm_change)
                    p_yswitch = LinearLayout.LayoutParams(0, -2, 1.0)
                    p_yswitch.rightMargin = dp(8)
                    ytm_btn_row.addView(b_yswitch, p_yswitch)

                    b_ydisc = _make_button("Отключить", lambda: _show_disconnect_dialog("YouTube Music", _on_ytm_disable, _on_ytm_clear))
                    p_ydisc = LinearLayout.LayoutParams(0, -2, 0.9)
                    ytm_btn_row.addView(b_ydisc, p_ydisc)
                elif ytm_has_session and not ytm_enabled:
                    b_yenable = _make_button("Включить", _on_ytm_enable, is_accent=True)
                    p_yenable = LinearLayout.LayoutParams(0, -2, 1.0)
                    p_yenable.rightMargin = dp(8)
                    ytm_btn_row.addView(b_yenable, p_yenable)

                    b_yclear = _make_button("Очистить", _on_ytm_clear)
                    p_yclear = LinearLayout.LayoutParams(0, -2, 1.0)
                    ytm_btn_row.addView(b_yclear, p_yclear)
                else:
                    b_ylogin = _make_button("Войти", lambda: (_dismiss_all(), plugin._open_ytm_auth(on_success=lambda: _ui())), is_accent=True)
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
                    b.set_message("Синхронизировать историю Spotify?\\n\\nПериод: за последние 30 дней\\nБудут загружены недавние прослушивания.")
                    b.set_positive_button("Да", lambda d, *a: (d.dismiss(), _dismiss_all(), plugin._sync_spotify_history(act)))
                    b.set_negative_button("Отмена", lambda d, *a: d.dismiss())
                    b.show()

                def _on_sp_change():
                    b = AlertDialogBuilder(act)
                    b.set_title("Сменить аккаунт?")
                    b.set_message("Данные текущей сессии будут стерты из плагина.")
                    b.set_positive_button("Сменить", lambda d, *a: (d.dismiss(), _dismiss_all(), plugin._clear_spotify_session(), plugin._open_spotify_auth(switch_account=True, on_success=lambda: _ui())))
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
                    BulletinHelper.show_success("Синхронизация Spotify включена")
                    _ui()

                if sp_has_session and sp_enabled:
                    b_spsync = _make_button(L.g("spotify_sync_history_btn"), _on_sp_sync, is_accent=True)
                    p_spsync = LinearLayout.LayoutParams(0, -2, 1.2)
                    p_spsync.rightMargin = dp(8)
                    sp_btn_row.addView(b_spsync, p_spsync)

                    b_spswitch = _make_button("Изменить", _on_sp_change)
                    p_spswitch = LinearLayout.LayoutParams(0, -2, 1.0)
                    p_spswitch.rightMargin = dp(8)
                    sp_btn_row.addView(b_spswitch, p_spswitch)

                    b_spdisc = _make_button("Отключить", lambda: _show_disconnect_dialog("Spotify", _on_sp_disable, _on_sp_clear))
                    p_spdisc = LinearLayout.LayoutParams(0, -2, 0.9)
                    sp_btn_row.addView(b_spdisc, p_spdisc)
                elif sp_has_session and not sp_enabled:
                    b_spenable = _make_button("Включить", _on_sp_enable, is_accent=True)
                    p_spenable = LinearLayout.LayoutParams(0, -2, 1.0)
                    p_spenable.rightMargin = dp(8)
                    sp_btn_row.addView(b_spenable, p_spenable)

                    b_spclear = _make_button("Очистить", _on_sp_clear)
                    p_spclear = LinearLayout.LayoutParams(0, -2, 1.0)
                    sp_btn_row.addView(b_spclear, p_spclear)
                else:
                    b_splogin = _make_button("Войти", lambda: (_dismiss_all(), plugin._open_spotify_auth(on_success=lambda: _ui())), is_accent=True)
                    p_splogin = LinearLayout.LayoutParams(0, -2, 1.2)
                    p_splogin.rightMargin = dp(8)
                    sp_btn_row.addView(b_splogin, p_splogin)

                    b_sptoken = _make_button("Ввести токен", lambda: plugin._open_spotify_token_input_dialog(act, on_done=lambda: _ui()))
                    p_sptoken = LinearLayout.LayoutParams(0, -2, 1.0)
                    sp_btn_row.addView(b_sptoken, p_sptoken)

                # Dialog setup
                builder = AlertDialogBuilder(act)
                builder.set_title(L.g("external_platforms_title"))
                builder.set_view(scroll)
                builder.set_positive_button(L.g("close"), lambda d, *a: d.dismiss())
                dlg = builder.create()
                dlg_ref[0] = dlg
                dlg.show()

            except Exception as e:
                plugin.log(f"open external platforms error: {e}\\n{traceback.format_exc()}")
                BulletinHelper.show_error(str(e))

        run_on_ui_thread(_ui)
'''

text = text[:start_idx] + new_dialog_code + '\n' + text[end_idx:]

with open('code/python.py', 'w', encoding='utf-8', newline='') as f:
    f.write(text)

print("Dialog code successfully replaced")
