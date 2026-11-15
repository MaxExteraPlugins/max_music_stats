path = r"C:\Users\max\Desktop\ETG\PluginSystem\projects\music_stats\code\java.java"
with open(path, "r", encoding="utf-8") as f:
    text = f.read()

# 1. Update version to 1.0.4, code 5
text = text.replace('public static final String VERSION = "1.0.3";', 'public static final String VERSION = "1.0.4";')
text = text.replace('public static final int VERSION_CODE = 4;', 'public static final int VERSION_CODE = 5;')

# 2. Add SETTINGS_ENTRY_ID constant in Main
if "SETTINGS_ENTRY_ID" not in text:
    text = text.replace(
        'private static final int WC = -2;',
        'private static final int WC = -2;\n    private static final int SETTINGS_ENTRY_ID = 889200;'
    )

# 3. Add hookSettingsEntry() call to setupHooks()
old_setup_hooks = """            hooks.add(h4);

        } catch (Throwable t) {
            FileLog.e(t);
            Log.e(TAG, "Failed to setup MediaController hooks", t);
        }
    }"""

new_setup_hooks = """            hooks.add(h4);

            hookSettingsEntry();
        } catch (Throwable t) {
            FileLog.e(t);
            Log.e(TAG, "Failed to setup MediaController hooks", t);
        }
    }"""

text = text.replace(old_setup_hooks, new_setup_hooks)

# 4. Add hookSettingsEntry, injectSettingsEntry, makeSettingsCell methods
hook_methods = """    private static void hookSettingsEntry() {
        try {
            Class<?> uitemClass = Class.forName("org.telegram.ui.Components.UItem");
            Field field = null;
            try {
                field = uitemClass.getField("id");
            } catch (Throwable t) {
                try {
                    field = uitemClass.getDeclaredField("id");
                    field.setAccessible(true);
                } catch (Throwable ignored) {}
            }
            if (field == null) return;
            final Field finalField = field;

            Class<?> settingsClass = Class.forName("org.telegram.ui.SettingsActivity");
            Class<?> adapterClass = Class.forName("org.telegram.ui.Components.UniversalAdapter");
            Method fillItemsMethod = settingsClass.getDeclaredMethod("fillItems", ArrayList.class, adapterClass);
            fillItemsMethod.setAccessible(true);

            hooks.add(XposedBridge.hookMethod(fillItemsMethod, new XC_MethodHook() { // from class: com.exteraplugins.music_stats.Main.HookSettings1
                @Override
                public void afterHookedMethod(MethodHookParam param) {
                    try {
                        ArrayList<?> list = (ArrayList<?>) param.args[0];
                        injectSettingsEntry(list, finalField);
                    } catch (Throwable t) {
                        FileLog.e(t);
                    }
                }
            }));

            Method onClickMethod = null;
            for (Method m : settingsClass.getDeclaredMethods()) {
                if ("onClick".equals(m.getName()) && m.getParameterTypes().length == 5) {
                    onClickMethod = m;
                    break;
                }
            }
            if (onClickMethod != null) {
                onClickMethod.setAccessible(true);
                hooks.add(XposedBridge.hookMethod(onClickMethod, new XC_MethodHook() { // from class: com.exteraplugins.music_stats.Main.HookSettings2
                    @Override
                    public void beforeHookedMethod(MethodHookParam param) {
                        try {
                            Object obj = param.args[0];
                            if (obj != null && finalField.getInt(obj) == SETTINGS_ENTRY_ID) {
                                param.setResult(null);
                                BaseFragment fragment = (BaseFragment) param.thisObject;
                                if (fragment != null) {
                                    fragment.presentFragment(new MusicStatsActivity());
                                }
                            }
                        } catch (Throwable t) {
                            FileLog.e(t);
                        }
                    }
                }));
            }
        } catch (Throwable t) {
            FileLog.e(t);
            Log.e(TAG, "hookSettingsEntry error: " + t);
        }
    }

    private static void injectSettingsEntry(ArrayList list, Field idField) {
        if (list == null || !StatsStore.getInstance().isShowInSettings()) return;
        try {
            for (int i = 0; i < list.size(); i++) {
                Object item = list.get(i);
                if (item != null && idField.getInt(item) == SETTINGS_ENTRY_ID) {
                    return;
                }
            }
            int insertIdx = -1;
            for (int i = 0; i < list.size(); i++) {
                Object item = list.get(i);
                if (item != null && idField.getInt(item) == -1) {
                    insertIdx = i;
                    break;
                }
            }
            Object cell = makeSettingsCell();
            if (cell != null) {
                if (insertIdx >= 0 && insertIdx + 1 <= list.size()) {
                    list.add(insertIdx + 1, cell);
                } else {
                    list.add(cell);
                }
            }
        } catch (Throwable t) {
            FileLog.e(t);
        }
    }

    private static Object makeSettingsCell() {
        try {
            Method ofMethod = Class.forName("org.telegram.ui.SettingsActivity$SettingCell$Factory")
                    .getDeclaredMethod("of", Integer.TYPE, Integer.TYPE, Integer.TYPE, Integer.TYPE, CharSequence.class);
            ofMethod.setAccessible(true);

            int iconRes = 0;
            Context ctx = ApplicationLoader.applicationContext;
            if (ctx != null) {
                String pkg = ctx.getPackageName();
                iconRes = ctx.getResources().getIdentifier("msg_round_listen", "drawable", pkg);
                if (iconRes == 0) {
                    iconRes = ctx.getResources().getIdentifier("msg_music", "drawable", pkg);
                }
                if (iconRes == 0) {
                    iconRes = ctx.getResources().getIdentifier("msg_audio", "drawable", pkg);
                }
            }
            if (iconRes == 0) {
                try {
                    iconRes = R.drawable.class.getField("msg_round_listen").getInt(null);
                } catch (Throwable ignored) {}
            }
            if (iconRes == 0) {
                try {
                    iconRes = R.drawable.class.getField("msg_send").getInt(null);
                } catch (Throwable ignored) {}
            }

            int color1 = Color.parseColor("#36D1DC");
            int color2 = Color.parseColor("#5B86E5");

            return ofMethod.invoke(null, Integer.valueOf(SETTINGS_ENTRY_ID), Integer.valueOf(color1), Integer.valueOf(color2), Integer.valueOf(iconRes), "Music Stats");
        } catch (Throwable t) {
            FileLog.e(t);
            return null;
        }
    }

"""

if "private static void hookSettingsEntry()" not in text:
    text = text.replace('    public static void pyOpenStats() {', hook_methods + '    public static void pyOpenStats() {')

# 5. Add pySetShowInSettings in Main
py_show_settings = """    public static void pySetShowInSettings(boolean show) {
        try {
            StatsStore.getInstance().setShowInSettings(show);
        } catch (Throwable t) {
            FileLog.e(t);
        }
    }

"""
if "public static void pySetShowInSettings" not in text:
    text = text.replace('    public static void pySetEnabled(boolean enabled) {', py_show_settings + '    public static void pySetEnabled(boolean enabled) {')

# 6. Add showInSettings to StatsStore
old_store_fields = """        private static final String KEY_ENABLED = "tracking_enabled";
        private static final String FILE_NAME = "music_stats_data.json";

        private Context context;
        private boolean enabled = true;"""

new_store_fields = """        private static final String KEY_ENABLED = "tracking_enabled";
        private static final String KEY_SHOW_IN_SETTINGS = "show_in_settings";
        private static final String FILE_NAME = "music_stats_data.json";

        private Context context;
        private boolean enabled = true;
        private boolean showInSettings = true;"""

text = text.replace(old_store_fields, new_store_fields)

old_store_init = """            this.enabled = prefs.getBoolean(KEY_ENABLED, true);
            loadFromFile();"""

new_store_init = """            this.enabled = prefs.getBoolean(KEY_ENABLED, true);
            this.showInSettings = prefs.getBoolean(KEY_SHOW_IN_SETTINGS, true);
            loadFromFile();"""

text = text.replace(old_store_init, new_store_init)

old_store_getters = """        public boolean isEnabled() {
            return true;
        }

        public void setEnabled(boolean enabled) {
            this.enabled = true;
        }"""

new_store_getters = """        public boolean isEnabled() {
            return true;
        }

        public void setEnabled(boolean enabled) {
            this.enabled = true;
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

text = text.replace(old_store_getters, new_store_getters)

with open(path, "w", encoding="utf-8") as f:
    f.write(text)

print("Updated code/java.java with settings hook successfully")
