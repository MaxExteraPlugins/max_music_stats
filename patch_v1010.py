import re

with open('code/java.java', 'r', encoding='utf-8') as f:
    src = f.read()

# 1. Update VERSION and VERSION_CODE
src = re.sub(r'public static final String VERSION = "[^"]+";', 'public static final String VERSION = "1.0.10";', src)
src = re.sub(r'public static final int VERSION_CODE = \d+;', 'public static final int VERSION_CODE = 11;', src)

# 2. Add open audio player helper
open_player_helper = '''    public static void pyOpenAudioPlayer(final Context context) {
        AndroidUtilities.runOnUIThread(new Runnable() {
            @Override
            public void run() {
                try {
                    Context ctx = context;
                    if (ctx == null) {
                        BaseFragment last = LaunchActivity.getLastFragment();
                        if (last != null && last.getParentActivity() != null) {
                            ctx = last.getParentActivity();
                        }
                    }
                    if (ctx == null) {
                        ctx = LaunchActivity.instance;
                    }
                    if (ctx == null) return;
                    AudioPlayerAlert alert = new AudioPlayerAlert(ctx, null);
                    alert.show();
                } catch (Throwable t) {
                    FileLog.e(t);
                }
            }
        });
    }

    public static volatile boolean isPlayerMenu = false;
    public static volatile MessageObject currentMenuMo = null;
'''

if 'public static void pyOpenAudioPlayer' not in src:
    target = '    private static void hookAudioPlayerMenu() {'
    src = src.replace(target, open_player_helper + '\n    private static void hookAudioPlayerMenu() {', 1)
    print("Added pyOpenAudioPlayer")

# 3. Replace hookAudioPlayerMenu implementation with robust ItemOptions.show() + showMenuOptions/showOptions hooks
old_hook_menu = '''    private static void hookAudioPlayerMenu() {
        try {
            Class<?> apaClass = Class.forName("org.telegram.ui.Components.AudioPlayerAlert");
            Class<?> itemOptionsClass = Class.forName("org.telegram.ui.Components.ItemOptions");
            Method mBuildSave = apaClass.getDeclaredMethod("buildSaveOptions", itemOptionsClass, MessageObject.class);
            mBuildSave.setAccessible(true);
            XC_MethodHook.Unhook h = XposedBridge.hookMethod(mBuildSave, new XC_MethodHook() { // from class: com.exteraplugins.music_stats.Main.AudioPlayerMenuHook
                @Override
                public void afterHookedMethod(MethodHookParam param) {
                    try {
                        final Object itemOptions = (param.args != null && param.args.length > 0) ? param.args[0] : null;
                        final MessageObject mo = (param.args != null && param.args.length > 1) ? (MessageObject) param.args[1] : null;
                        if (itemOptions == null || mo == null || !mo.isMusic()) return;

                        Context c = null;
                        if (param.thisObject instanceof BottomSheet) {
                            c = ((BottomSheet) param.thisObject).getContext();
                        } else {
                            try {
                                Method mGetCtx = param.thisObject.getClass().getMethod("getContext");
                                c = (Context) mGetCtx.invoke(param.thisObject);
                            } catch (Throwable ignored) {}
                        }
                        final Context finalContext = c;
                        int iconRes = getMusicStatsIconRes();

                        Method addMethod = itemOptions.getClass().getMethod("add", Integer.TYPE, CharSequence.class, Runnable.class);
                        addMethod.invoke(itemOptions, Integer.valueOf(iconRes), isRussian() ? "Статистика трека" : "Track Statistics", new Runnable() {
                            @Override
                            public void run() {
                                showTrackStatsDialog(mo, finalContext);
                            }
                        });
                    } catch (Throwable t) {
                        FileLog.e(t);
                    }
                }
            });
            hooks.add(h);
        } catch (Throwable t) {
            FileLog.e(t);
        }
    }'''

new_hook_menu = '''    private static void hookAudioPlayerMenu() {
        try {
            Class<?> apaClass = Class.forName("org.telegram.ui.Components.AudioPlayerAlert");
            Class<?> itemOptionsClass = Class.forName("org.telegram.ui.Components.ItemOptions");
            Class<?> apcClass = Class.forName("org.telegram.ui.Cells.AudioPlayerCell");

            try {
                Method mShowMenu = apaClass.getDeclaredMethod("showMenuOptions", View.class);
                mShowMenu.setAccessible(true);
                XC_MethodHook.Unhook h1 = XposedBridge.hookMethod(mShowMenu, new XC_MethodHook() { // from class: com.exteraplugins.music_stats.Main.AudioPlayerMenuHook1
                    @Override
                    public void beforeHookedMethod(MethodHookParam param) {
                        currentMenuMo = MediaController.getInstance().getPlayingMessageObject();
                        isPlayerMenu = true;
                    }
                    @Override
                    public void afterHookedMethod(MethodHookParam param) {
                        isPlayerMenu = false;
                        currentMenuMo = null;
                    }
                });
                hooks.add(h1);
            } catch (Throwable t) {
                FileLog.e(t);
            }

            try {
                Method mShowOpts = apaClass.getDeclaredMethod("showOptions", apcClass, MessageObject.class);
                mShowOpts.setAccessible(true);
                XC_MethodHook.Unhook h2 = XposedBridge.hookMethod(mShowOpts, new XC_MethodHook() { // from class: com.exteraplugins.music_stats.Main.AudioPlayerMenuHook2
                    @Override
                    public void beforeHookedMethod(MethodHookParam param) {
                        if (param.args != null && param.args.length > 1 && param.args[1] instanceof MessageObject) {
                            currentMenuMo = (MessageObject) param.args[1];
                        } else {
                            currentMenuMo = MediaController.getInstance().getPlayingMessageObject();
                        }
                        isPlayerMenu = true;
                    }
                    @Override
                    public void afterHookedMethod(MethodHookParam param) {
                        isPlayerMenu = false;
                        currentMenuMo = null;
                    }
                });
                hooks.add(h2);
            } catch (Throwable t) {
                FileLog.e(t);
            }

            try {
                Method mShow = itemOptionsClass.getDeclaredMethod("show");
                mShow.setAccessible(true);
                XC_MethodHook.Unhook h3 = XposedBridge.hookMethod(mShow, new XC_MethodHook() { // from class: com.exteraplugins.music_stats.Main.AudioPlayerMenuHook3
                    @Override
                    public void beforeHookedMethod(MethodHookParam param) {
                        try {
                            if (!isPlayerMenu) return;
                            final Object itemOptions = param.thisObject;
                            final MessageObject mo = (currentMenuMo != null) ? currentMenuMo : MediaController.getInstance().getPlayingMessageObject();
                            if (itemOptions == null || mo == null) return;

                            final Context finalContext = LaunchActivity.instance != null ? LaunchActivity.instance : ApplicationLoader.applicationContext;
                            int iconRes = getMusicStatsIconRes();

                            Method addMethod = itemOptions.getClass().getMethod("add", Integer.TYPE, CharSequence.class, Runnable.class);
                            addMethod.invoke(itemOptions, Integer.valueOf(iconRes), isRussian() ? "Статистика трека" : "Track Statistics", new Runnable() {
                                @Override
                                public void run() {
                                    showTrackStatsDialog(mo, finalContext);
                                }
                            });
                        } catch (Throwable t) {
                            FileLog.e(t);
                        }
                    }
                });
                hooks.add(h3);
            } catch (Throwable t) {
                FileLog.e(t);
            }
        } catch (Throwable t) {
            FileLog.e(t);
        }
    }'''

if old_hook_menu in src:
    src = src.replace(old_hook_menu, new_hook_menu)
    print("Replaced hookAudioPlayerMenu")
else:
    print("WARNING: old_hook_menu not found")

with open('code/java.java', 'w', encoding='utf-8') as f:
    f.write(src)
print("Saved java part 1")
