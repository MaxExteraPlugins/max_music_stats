with open('code/java.java', 'r', encoding='utf-8') as f:
    content = f.read()

old_ver = 'public static final String VERSION = "1.0.4";\n    public static final int VERSION_CODE = 5;'
new_ver = 'public static final String VERSION = "1.0.5";\n    public static final int VERSION_CODE = 6;'
assert old_ver in content, 'Version target not found'
content = content.replace(old_ver, new_ver, 1)

old_cell = '''    private static Object makeSettingsCell() {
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
                    Class<?> rDraw = Class.forName("org.telegram.messenger.R$drawable");
                    iconRes = rDraw.getField("msg_round_listen").getInt(null);
                } catch (Throwable ignored) {}
            }
            if (iconRes == 0) {
                try {
                    Class<?> rDraw = Class.forName("org.telegram.messenger.R$drawable");
                    iconRes = rDraw.getField("msg_send").getInt(null);
                } catch (Throwable ignored) {}
            }

            int color1 = Color.parseColor("#36D1DC");
            int color2 = Color.parseColor("#5B86E5");

            return ofMethod.invoke(null, Integer.valueOf(SETTINGS_ENTRY_ID), Integer.valueOf(color1), Integer.valueOf(color2), Integer.valueOf(iconRes), "Music Stats");
        } catch (Throwable t) {
            FileLog.e(t);
            return null;
        }
    }'''

new_cell = '''    private static Object makeSettingsCell() {
        try {
            Method ofMethod = Class.forName("org.telegram.ui.SettingsActivity$SettingCell$Factory")
                    .getDeclaredMethod("of", Integer.TYPE, Integer.TYPE, Integer.TYPE, Integer.TYPE, CharSequence.class);
            ofMethod.setAccessible(true);

            int iconRes = 0;
            String[] candNames = new String[]{
                "msg_filled_data_music",
                "filter_note",
                "files_music",
                "search_music_filled",
                "filled_widget_music",
                "msg_round_play_m"
            };

            try {
                Class<?> rDraw = Class.forName("org.telegram.messenger.R$drawable");
                for (String name : candNames) {
                    try {
                        Field f = rDraw.getField(name);
                        int res = f.getInt(null);
                        if (res != 0) {
                            iconRes = res;
                            break;
                        }
                    } catch (Throwable ignored) {}
                }
            } catch (Throwable ignored) {}

            if (iconRes == 0) {
                Context ctx = ApplicationLoader.applicationContext;
                if (ctx != null) {
                    String[] pkgs = new String[]{ctx.getPackageName(), "org.telegram.messenger", "com.exteragram.messenger", "com.radolyn.ayugram"};
                    for (String name : candNames) {
                        for (String pkg : pkgs) {
                            if (pkg == null) continue;
                            try {
                                int res = ctx.getResources().getIdentifier(name, "drawable", pkg);
                                if (res != 0) {
                                    iconRes = res;
                                    break;
                                }
                            } catch (Throwable ignored) {}
                        }
                        if (iconRes != 0) break;
                    }
                }
            }

            int color1 = Color.parseColor("#36D1DC");
            int color2 = Color.parseColor("#5B86E5");

            return ofMethod.invoke(null, Integer.valueOf(SETTINGS_ENTRY_ID), Integer.valueOf(color1), Integer.valueOf(color2), Integer.valueOf(iconRes), "Music Stats");
        } catch (Throwable t) {
            FileLog.e(t);
            return null;
        }
    }'''

assert old_cell in content, 'old_cell not found'
content = content.replace(old_cell, new_cell, 1)

with open('code/java.java', 'w', encoding='utf-8') as f:
    f.write(content)
print('Updated java.java successfully')
