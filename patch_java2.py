path = r"C:\Users\max\Desktop\ETG\PluginSystem\projects\music_stats\code\java.java"
with open(path, "r", encoding="utf-8") as f:
    text = f.read()

# 1. Fix list check in injectSettingsEntry
text = text.replace(
    "if (list == null || StatsStore.getInstance().isShowInSettings()) return;",
    "if (list == null || !StatsStore.getInstance().isShowInSettings()) return;"
)

# 2. Fix R.drawable.class -> Class.forName("org.telegram.messenger.R$drawable")
old_draw = """            if (iconRes == 0) {
                try {
                    iconRes = R.drawable.class.getField("msg_round_listen").getInt(null);
                } catch (Throwable ignored) {}
            }
            if (iconRes == 0) {
                try {
                    iconRes = R.drawable.class.getField("msg_send").getInt(null);
                } catch (Throwable ignored) {}
            }"""

new_draw = """            if (iconRes == 0) {
                try {
                    Class<?> rDraw = Class.forName("org.telegram.messenger.R$drawable");
                    iconRes = rDraw.getField("msg_round_listen").getInt(null);
                } catch (Throwable ignored) {}
            }
            if (iconRes == 0) {
                try {
                    Class<?> rDraw = Class.forName("org.telegram.messenger.R$drawable");
                    iconRes = rDraw.getField("msg_send").getInt(null);
                } catch (Throwable ignored) {}
            }"""
text = text.replace(old_draw, new_draw)

# 3. Add isShowInSettings & setShowInSettings to StatsStore
target = """        public void setEnabled(boolean enabled) {
            this.enabled = enabled;
            if (context != null) {
                context.getSharedPreferences(PREFS_NAME, 0).edit().putBoolean(KEY_ENABLED, enabled).apply();
            }
        }"""

replacement = """        public void setEnabled(boolean enabled) {
            this.enabled = enabled;
            if (context != null) {
                context.getSharedPreferences(PREFS_NAME, 0).edit().putBoolean(KEY_ENABLED, enabled).apply();
            }
        }

        public boolean isShowInSettings() {
            return showInSettings;
        }

        public void setShowInSettings(boolean show) {
            this.showInSettings = show;
            if (context != null) {
                context.getSharedPreferences(PREFS_NAME, 0).edit().putBoolean(KEY_SHOW_IN_SETTINGS, show).apply();
            }
        }"""

text = text.replace(target, replacement)

with open(path, "w", encoding="utf-8") as f:
    f.write(text)

print("Applied fixes to java.java")
