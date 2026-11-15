import re

with open('code/python.py', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Update L._T for status
content = content.replace(
'''        "spotify_status_connected": {
            "ru": "● Подключено: {0}",
            "en": "● Connected: {0}",
        },''',
'''        "spotify_status_connected": {
            "ru": "● Подключено",
            "en": "● Connected",
        },
        "status_disabled": {
            "ru": "● Отключено",
            "en": "● Disabled",
        },'''
)

# 2. Remove ui_style from create_settings
old_ui_style_block = '''        items.append(
            Selector(
                key="ui_style",
                text=L.g("ui_style_title"),
                default=0,
                items=[L.g("ui_style_standard"), L.g("ui_style_modern")],
                icon="msg_palette",
                on_change=lambda v: self._on_ui_style_change(v),
            )
        )
'''
if old_ui_style_block in content:
    content = content.replace(old_ui_style_block, '')
else:
    # Try CRLF
    old_ui_style_crlf = old_ui_style_block.replace('\n', '\r\n')
    if old_ui_style_crlf in content:
        content = content.replace(old_ui_style_crlf, '')
    else:
        print("Warning: old_ui_style_block not found")

# 3. Startup sync: remove toggle checks, run if enabled and token present
old_ym_startup = '''    def _schedule_startup_ym_sync(self):
        if not self.get_setting("sync_ym_on_startup", False):
            return
        token = str(self.get_setting("yandex_token", "") or "").strip()'''

new_ym_startup = '''    def _schedule_startup_ym_sync(self):
        if not self.get_setting("yandex_enabled", True):
            return
        token = str(self.get_setting("yandex_token", "") or "").strip()'''

content = content.replace(old_ym_startup, new_ym_startup)

old_ytm_startup = '''    def _schedule_startup_ytm_sync(self):
        if not self.get_setting("sync_ytm_on_startup", False):
            return
        cookie = str(self.get_setting("ytm_cookie", "") or "").strip()'''

new_ytm_startup = '''    def _schedule_startup_ytm_sync(self):
        if not self.get_setting("ytm_enabled", True):
            return
        cookie = str(self.get_setting("ytm_cookie", "") or "").strip()'''

content = content.replace(old_ytm_startup, new_ytm_startup)

old_sp_startup = '''    def _schedule_startup_spotify_sync(self):
        if not self.get_setting("sync_spotify_on_startup", False):
            return
        token = str(self.get_setting("spotify_token", "") or "").strip()'''

new_sp_startup = '''    def _schedule_startup_spotify_sync(self):
        if not self.get_setting("spotify_enabled", True):
            return
        token = str(self.get_setting("spotify_token", "") or "").strip()'''

content = content.replace(old_sp_startup, new_sp_startup)

with open('code/python.py', 'w', encoding='utf-8', newline='') as f:
    f.write(content)

print("Part 1 patched successfully")
