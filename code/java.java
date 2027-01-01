package com.exteraplugins.music_stats;

import android.widget.ImageView;
import android.graphics.PorterDuff;
import android.graphics.PorterDuffColorFilter;
import java.lang.ref.WeakReference;
import android.widget.PopupMenu;
import android.widget.PopupWindow;
import android.view.MenuItem;

import android.app.Dialog;
import android.graphics.drawable.ColorDrawable;
import android.graphics.drawable.Drawable;
import android.graphics.drawable.RippleDrawable;
import android.view.HapticFeedbackConstants;

import android.app.Activity;
import android.content.Context;
import android.os.Bundle;
import java.lang.reflect.InvocationHandler;
import java.lang.reflect.Proxy;
import org.telegram.ui.ActionBar.AlertDialog;
import org.telegram.ui.ActionBar.BottomSheet;
import org.telegram.ui.Components.EditTextBoldCursor;
import org.telegram.ui.Components.ItemOptions;
import org.telegram.ui.Cells.HeaderCell;
import org.telegram.ui.Cells.ShadowSectionCell;
import org.telegram.ui.Cells.TextCell;
import org.telegram.ui.Cells.TextCheckCell;
import org.telegram.ui.Cells.TextInfoPrivacyCell;
import org.telegram.ui.DialogsActivity;
import android.content.ContentValues;
import android.graphics.BitmapFactory;
import android.graphics.BitmapShader;
import android.graphics.Matrix;
import java.io.InputStream;
import org.telegram.messenger.ContactsController;
import org.telegram.tgnet.TLRPC;
import android.widget.EditText;
import android.content.Intent;
import android.content.DialogInterface;
import android.graphics.Bitmap;
import android.graphics.LinearGradient;
import android.graphics.RadialGradient;
import android.graphics.Path;
import android.graphics.Shader;
import android.net.Uri;
import android.os.Build;
import android.os.Environment;
import android.provider.MediaStore;
import android.widget.Toast;
import java.io.OutputStream;
import android.content.SharedPreferences;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.Paint;
import android.graphics.RectF;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.graphics.drawable.ShapeDrawable;
import android.os.Handler;
import android.os.Looper;
import android.os.SystemClock;
import android.text.TextUtils;
import android.util.Log;
import android.util.TypedValue;
import android.view.Gravity;
import android.view.MotionEvent;
import android.view.View;
import android.view.ViewGroup;
import android.content.res.ColorStateList;
import android.widget.ProgressBar;
import android.widget.SeekBar;
import android.widget.FrameLayout;
import android.widget.HorizontalScrollView;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;

import org.json.JSONArray;
import org.json.JSONObject;

import org.telegram.messenger.AndroidUtilities;
import org.telegram.messenger.ApplicationLoader;
import org.telegram.messenger.FileLoader;
import org.telegram.messenger.FileLog;
import org.telegram.messenger.LocaleController;
import org.telegram.messenger.MediaController;
import org.telegram.messenger.MessageObject;
import org.telegram.messenger.UserConfig;
import org.telegram.messenger.MessagesController;
import org.telegram.messenger.MessagesStorage;
import org.telegram.messenger.NotificationCenter;
import org.telegram.messenger.browser.Browser;
import java.net.URL;
import java.net.HttpURLConnection;
import java.io.ByteArrayOutputStream;
import java.security.MessageDigest;
import org.telegram.messenger.AccountInstance;
import org.telegram.messenger.SendMessagesHelper;
import org.telegram.ui.ActionBar.ActionBar;
import org.telegram.ui.ActionBar.ActionBarMenu;
import org.telegram.ui.ActionBar.BackDrawable;
import org.telegram.ui.ActionBar.BaseFragment;
import org.telegram.ui.ActionBar.Theme;
import org.telegram.ui.Components.LayoutHelper;
import org.telegram.ui.LaunchActivity;

import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.lang.reflect.Field;
import java.lang.reflect.Constructor;
import java.lang.reflect.Method;
import java.nio.charset.StandardCharsets;
import java.text.SimpleDateFormat;
import java.util.ArrayList;
import java.util.Calendar;
import java.util.Collections;
import java.util.Comparator;
import java.util.Date;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Set;
import java.util.Iterator;
import java.util.List;
import java.util.Locale;
import java.util.Map;

import de.robv.android.xposed.XC_MethodHook;
import de.robv.android.xposed.XposedBridge;

public class Main {
    private static volatile java.lang.reflect.Method sUcGetCurrentUser;
    private static Object getCurrentUserCompat(UserConfig uc) {
        if (uc == null) return null;
        try {
            if (sUcGetCurrentUser == null) sUcGetCurrentUser = UserConfig.class.getMethod("getCurrentUser");
            return sUcGetCurrentUser.invoke(uc);
        } catch (Throwable ignored) {}
        return null;
    }
    public interface OnDropdownSelectedListener {
        void onSelected(int index);
    }
    public interface OnDateSelectedListener {
        void onDateSelected(String dateStr);
    }
    public static Runnable sSyncAllServicesCallback = null;
    public static void pyRegisterSyncAllCallback(Runnable r) {
        sSyncAllServicesCallback = r;
    }
    public static Runnable sOpenExternalPlatformsCallback = null;
    public static void pyRegisterOpenExternalPlatformsCallback(Runnable r) {
        sOpenExternalPlatformsCallback = r;
    }
    public static void triggerOpenExternalPlatforms() {
        if (sOpenExternalPlatformsCallback != null) {
            try {
                sOpenExternalPlatformsCallback.run();
            } catch (Throwable t) {
                FileLog.e(t);
            }
        }
    }
    public static void triggerSyncAllServices() {
        if (sSyncAllServicesCallback != null) {
            try {
                sSyncAllServicesCallback.run();
            } catch (Throwable t) {
                FileLog.e(t);
            }
        }
    }
    public static final String TAG = "MaxMusicStats";
    public static final String VERSION = "1.4.6";
    public static final int VERSION_CODE = 59;
    private static final int MP = -1;
    private static final int WC = -2;
    private static final int SETTINGS_ENTRY_ID = 889200;

    private static final List<XC_MethodHook.Unhook> hooks = new ArrayList<XC_MethodHook.Unhook>();
    private static volatile boolean loaded = false;

    public static void load() {
        if (loaded) return;
        loaded = true;
        try {
            Context ctx = ApplicationLoader.applicationContext;
            if (ctx != null) {
                SharedPreferences prefs = ctx.getSharedPreferences("music_stats_prefs", 0);
                if (prefs.contains("ignore_accounts")) {
                    ignoreAccounts = prefs.getBoolean("ignore_accounts", true);
                } else if (prefs.contains("separate_accounts")) {
                    ignoreAccounts = !prefs.getBoolean("separate_accounts", false);
                } else {
                    ignoreAccounts = true;
                }
                separateAccounts = !ignoreAccounts;
                StatsStore.getInstance();
            }
            setupHooks();
            Log.d(TAG, "MusicStats DEX loaded successfully");
        } catch (Throwable t) {
            FileLog.e(t);
        }
    }

    public static void unload() {
        if (!loaded) return;
        loaded = false;
        try {
            StatsTracker.getInstance().stopCurrentSession();
            StatsStore.flushAllDirtySync();
            CollectionPlayer.unregisterObserver();
            sSyncAllServicesCallback = null;
            sOpenExternalPlatformsCallback = null;
            for (XC_MethodHook.Unhook h : hooks) {
                try {
                    h.unhook();
                } catch (Throwable ignored) {}
            }
            hooks.clear();
            Log.d(TAG, "MusicStats DEX unloaded");
        } catch (Throwable t) {
            FileLog.e(t);
        }
    }

    private static void setupHooks() {
        try {
            Class<?> mcClass = MediaController.class;
            Method mStart = mcClass.getDeclaredMethod("startProgressTimer", MessageObject.class);
            mStart.setAccessible(true);
            XC_MethodHook.Unhook h1 = XposedBridge.hookMethod(mStart, new XC_MethodHook() { // from class: com.exteraplugins.music_stats.Main.1
                @Override
                public void beforeHookedMethod(MethodHookParam param) {
                    try {
                        MessageObject mo = (MessageObject) param.args[0];
                        StatsTracker.getInstance().onStartProgressTimer(mo);
                    } catch (Throwable t) {
                        FileLog.e(t);
                    }
                }
            });
            hooks.add(h1);

            Method mStop = mcClass.getDeclaredMethod("stopProgressTimer");
            mStop.setAccessible(true);
            XC_MethodHook.Unhook h2 = XposedBridge.hookMethod(mStop, new XC_MethodHook() { // from class: com.exteraplugins.music_stats.Main.2
                @Override
                public void beforeHookedMethod(MethodHookParam param) {
                    try {
                        StatsTracker.getInstance().onStopProgressTimer();
                    } catch (Throwable t) {
                        FileLog.e(t);
                    }
                }
            });
            hooks.add(h2);

            Method mPause = mcClass.getDeclaredMethod("pauseMessage", MessageObject.class, boolean.class);
            mPause.setAccessible(true);
            XC_MethodHook.Unhook h3 = XposedBridge.hookMethod(mPause, new XC_MethodHook() { // from class: com.exteraplugins.music_stats.Main.3
                @Override
                public void beforeHookedMethod(MethodHookParam param) {
                    try {
                        StatsTracker.getInstance().onStopProgressTimer();
                    } catch (Throwable t) {
                        FileLog.e(t);
                    }
                }
            });
            hooks.add(h3);

            Method mCleanup = mcClass.getDeclaredMethod("cleanupPlayer", boolean.class, boolean.class, boolean.class, boolean.class);
            mCleanup.setAccessible(true);
            XC_MethodHook.Unhook h4 = XposedBridge.hookMethod(mCleanup, new XC_MethodHook() { // from class: com.exteraplugins.music_stats.Main.4
                @Override
                public void beforeHookedMethod(MethodHookParam param) {
                    try {
                        StatsTracker.getInstance().onStopProgressTimer();
                    } catch (Throwable t) {
                        FileLog.e(t);
                    }
                }
            });
            hooks.add(h4);

            hookSettingsEntry();
            hookAudioPlayerMenu();
        } catch (Throwable t) {
            FileLog.e(t);
            Log.e(TAG, "Failed to setup MediaController hooks", t);
        }
    }

    public static int getResDrawable(String... candNames) {
        if (candNames == null) return 0;
        try {
            Class<?> rDraw = Class.forName("org.telegram.messenger.R$drawable");
            for (String name : candNames) {
                try {
                    Field f = rDraw.getField(name);
                    int res = f.getInt(null);
                    if (res != 0) return res;
                } catch (Throwable ignored) {}
            }
        } catch (Throwable ignored) {}
        Context ctx = ApplicationLoader.applicationContext;
        if (ctx != null) {
            String[] pkgs = new String[]{ctx.getPackageName(), "org.telegram.messenger", "com.exteragram.messenger", "com.radolyn.ayugram"};
            for (String name : candNames) {
                for (String pkg : pkgs) {
                    if (pkg == null) continue;
                    try {
                        int res = ctx.getResources().getIdentifier(name, "drawable", pkg);
                        if (res != 0) return res;
                    } catch (Throwable ignored) {}
                }
            }
        }
        return 0;
    }

    public static int getMusicStatsIconRes() {
        return getResDrawable("msg_filled_data_music", "filter_note", "files_music", "search_music_filled", "msg_round_play_m");
    }

    public static void pyOpenAudioPlayer(final Context context) {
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
                    Class<?> apaCls = Class.forName("org.telegram.ui.Components.AudioPlayerAlert");
                    Constructor<?> ctor = apaCls.getConstructor(Context.class, Theme.ResourcesProvider.class);
                    Object alert = ctor.newInstance(ctx, null);
                    Method mShow = apaCls.getMethod("show");
                    mShow.invoke(alert);
                } catch (Throwable t) {
                    FileLog.e(t);
                }
            }
        });
    }

    public static volatile boolean isPlayerMenu = false;
    public static volatile MessageObject currentMenuMo = null;

    private static void hookAudioPlayerMenu() {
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
    }

    private static void hookSettingsEntry() {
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

            int iconRes = getMusicStatsIconRes();

            int color1 = Color.parseColor("#36D1DC");
            int color2 = Color.parseColor("#5B86E5");

            return ofMethod.invoke(null, Integer.valueOf(SETTINGS_ENTRY_ID), Integer.valueOf(color1), Integer.valueOf(color2), Integer.valueOf(iconRes), "Max Music Stats");
        } catch (Throwable t) {
            FileLog.e(t);
            return null;
        }
    }

    public static void pyOpenStats() {
        pyOpenStats(null);
    }

    public static void pyOpenStats(final View view) {
        AndroidUtilities.runOnUIThread(new Runnable() { // from class: com.exteraplugins.music_stats.Main.5
            @Override
            public void run() {
                try {
                    LaunchActivity activity = null;
                    if (view != null && view.getContext() instanceof LaunchActivity) {
                        activity = (LaunchActivity) view.getContext();
                    } else if (LaunchActivity.instance != null) {
                        activity = LaunchActivity.instance;
                    }

                    MusicStatsActivity fragment = new MusicStatsActivity();
                    if (activity != null) {
                        activity.presentFragment(fragment);
                        return;
                    }

                    BaseFragment last = LaunchActivity.getLastFragment();
                    if (last != null) {
                        last.presentFragment(fragment);
                    } else {
                        Log.e(TAG, "pyOpenStats: could not find activity or fragment to present");
                    }
                } catch (Throwable t) {
                    FileLog.e(t);
                    Log.e(TAG, "Error in pyOpenStats", t);
                }
            }
        });
    }

    public static String pyGetStatsJson() {
        try {
            StatsTracker.getInstance().flushActiveTimeToStore();
            return StatsStore.getInstance().toJson();
        } catch (Throwable t) {
            FileLog.e(t);
            return "{}";
        }
    }

    public static String pyGetSummary() {
        try {
            StatsTracker.getInstance().flushActiveTimeToStore();
            return StatsStore.getInstance().getSummaryText();
        } catch (Throwable t) {
            FileLog.e(t);
            return "";
        }
    }

    public static void pySetShowInSettings(boolean show) {
        try {
            StatsStore.getInstance().setShowInSettings(show);
        } catch (Throwable t) {
            FileLog.e(t);
        }
    }

    public static void pySetEnabled(boolean enabled) {
        try {
            StatsStore.getInstance().setEnabled(enabled);
            if (!enabled) {
                StatsTracker.getInstance().stopCurrentSession();
            }
        } catch (Throwable t) {
            FileLog.e(t);
        }
    }

    public static void pyResetStats() {
        try {
            StatsTracker.getInstance().stopCurrentSession();
            StatsStore.getInstance().reset();
        } catch (Throwable t) {
            FileLog.e(t);
        }
    }

    public interface DialogSelectCallback {
        void onDialogSelected(long dialogId);
    }

        public static int appLanguage = 0; // 0 = Auto, 1 = Russian, 2 = English

    public static void pySetLanguage(int lang) {
        setAppLanguageInternal(lang);
    }
    public static void pySetLanguage(long lang) {
        setAppLanguageInternal((int) lang);
    }
    public static void pySetLanguage(Object lang) {
        if (lang instanceof Number) {
            setAppLanguageInternal(((Number) lang).intValue());
        } else if (lang != null) {
            try {
                setAppLanguageInternal(Integer.parseInt(lang.toString()));
            } catch (Throwable ignored) {}
        }
    }
    private static void setAppLanguageInternal(int lang) {
        appLanguage = lang;
        if (ApplicationLoader.applicationContext != null) {
            ApplicationLoader.applicationContext
                    .getSharedPreferences("music_stats_prefs", 0)
                    .edit()
                    .putInt("app_language", lang)
                    .apply();
        }
    }
    public static int pyGetLanguage() {
        return appLanguage;
    }

public static int uiStyle = 0; // 0 = Standard, 1 = Modern

    public static boolean isModernStyle() {
        return true;
    }

    public static void pySetUiStyle(int style) {
    }

    public static int pyGetUiStyle() {
        return 1;
    }

    public static boolean ignoreAccounts = true;
    public static boolean separateAccounts = false;

    public static boolean isIgnoreAccounts() {
        return ignoreAccounts;
    }

    public static boolean isSeparateAccounts() {
        return !ignoreAccounts;
    }

    public static void pySetIgnoreAccounts(boolean ignore) {
        ignoreAccounts = ignore;
        separateAccounts = !ignore;
        if (ApplicationLoader.applicationContext != null) {
            ApplicationLoader.applicationContext
                    .getSharedPreferences("music_stats_prefs", 0)
                    .edit()
                    .putBoolean("ignore_accounts", ignore)
                    .putBoolean("separate_accounts", !ignore)
                    .apply();
        }
    }

    public static void pySetSeparateAccounts(boolean separate) {
        pySetIgnoreAccounts(!separate);
    }

    public static boolean pyIsIgnoreAccounts() {
        return ignoreAccounts;
    }

    public static boolean pyHasSeparateAccountData() {
        return hasSeparateAccountData();
    }

    public static int pyMergeAllAccountsData() {
        return mergeAllAccountsData();
    }

    public static boolean hasSeparateAccountData() {
        try {
            Context ctx = ApplicationLoader.applicationContext;
            if (ctx == null) return false;
            File filesDir = ctx.getFilesDir();
            if (filesDir == null || !filesDir.exists()) return false;
            File[] files = filesDir.listFiles();
            if (files == null) return false;
            for (File f : files) {
                String name = f.getName();
                if (name.startsWith("music_stats_data_acc_") && name.endsWith(".json") && f.length() > 10) {
                    return true;
                }
            }
        } catch (Throwable t) {
            FileLog.e(t);
        }
        return false;
    }

    public static int mergeAllAccountsData() {
        try {
            Context ctx = ApplicationLoader.applicationContext;
            if (ctx == null) return 0;
            File filesDir = ctx.getFilesDir();
            if (filesDir == null || !filesDir.exists()) return 0;
            File[] files = filesDir.listFiles();
            if (files == null) return 0;

            StatsStore sharedStore = StatsStore.getInstance(0L);
            int mergedCount = 0;
            for (File f : files) {
                String name = f.getName();
                if (name.startsWith("music_stats_data_acc_") && name.endsWith(".json") && f.length() > 10) {
                    try {
                        String keyStr = name.substring("music_stats_data_acc_".length(), name.length() - ".json".length());
                        long accKey = Long.parseLong(keyStr);
                        StatsStore accStore = StatsStore.getInstance(accKey);
                        sharedStore.mergeFrom(accStore);
                        mergedCount++;
                        File bak = new File(filesDir, name + ".bak");
                        if (bak.exists()) bak.delete();
                        f.renameTo(bak);
                    } catch (Throwable t) {
                        FileLog.e(t);
                    }
                }
            }
            if (mergedCount > 0) {
                sharedStore.saveToFileSync();
            }
            return mergedCount;
        } catch (Throwable t) {
            FileLog.e(t);
            return 0;
        }
    }

    public static long getAccountKeyFor(int accountIndex) {
        if (ignoreAccounts) {
            return 0L;
        }
        try {
            long uid = UserConfig.getInstance(accountIndex).getClientUserId();
            return uid != 0 ? uid : (long) accountIndex;
        } catch (Throwable t) {
            return (long) accountIndex;
        }
    }

    public static long getCurrentAccountKey() {
        return getAccountKeyFor(UserConfig.selectedAccount);
    }

    public static void pySetDebugMode(boolean debug) {
        try {
            SharedPreferences prefs = StatsStore.getInstance().getPreferences();
            if (prefs != null) {
                prefs.edit().putBoolean("debug_mode", debug).apply();
            }
        } catch (Throwable t) {
            FileLog.e(t);
        }
    }

    public static void pySetNotifyStreak(boolean notify) {
        try {
            SharedPreferences prefs = StatsStore.getInstance().getPreferences();
            if (prefs != null) {
                prefs.edit().putBoolean("notify_streak", notify).apply();
            }
        } catch (Throwable t) {
            FileLog.e(t);
        }
    }

    public static void pySetNotifyYearReview(boolean notify) {
        try {
            SharedPreferences prefs = StatsStore.getInstance().getPreferences();
            if (prefs != null) {
                prefs.edit().putBoolean("notify_year_review", notify).apply();
            }
        } catch (Throwable t) {
            FileLog.e(t);
        }
    }

    public static void pyOpenYearReview() {
        AndroidUtilities.runOnUIThread(new Runnable() {
            @Override
            public void run() {
                try {
                    BaseFragment lastFrag = LaunchActivity.getLastFragment();
                    if (lastFrag != null) {
                        Calendar cal = Calendar.getInstance();
                        int year = (cal.get(Calendar.MONTH) == Calendar.JANUARY) ? (cal.get(Calendar.YEAR) - 1) : cal.get(Calendar.YEAR);
                        lastFrag.presentFragment(new YearReviewActivity(year));
                    }
                } catch (Throwable t) {
                    FileLog.e(t);
                }
            }
        });
    }

    public static Bitmap renderStreakCardBitmap() {
        try {
            Bitmap bmp = Bitmap.createBitmap(1080, 1350, Bitmap.Config.ARGB_8888);
            Canvas canvas = new Canvas(bmp);
            boolean isDark = Theme.isCurrentThemeDark();
            Bitmap av = ShareStatsActivity.sCustomAvatar != null ? ShareStatsActivity.sCustomAvatar : ShareStatsActivity.getDefaultAvatar();
            String un = ShareStatsActivity.sCustomUsername != null ? ShareStatsActivity.sCustomUsername : ShareStatsActivity.getDefaultUsername();
            Bitmap bg = ShareStatsActivity.sIsCustomBg ? ShareStatsActivity.sCustomBg : null;
            int style = (ShareStatsActivity.sStreakStyle >= 0) ? (ShareStatsActivity.sStreakStyle == 0 ? 2 : ShareStatsActivity.sStreakStyle) : 2;
            new CardDrawer().draw(canvas, 1080, 1350, isDark,
                                  CardDrawer.TYPE_STREAK, style, 0, 0, 0,
                                  isRussian(), ShareStatsActivity.sShowAvatar, ShareStatsActivity.sShowUsername, av, un, bg);
            return bmp;
        } catch (Throwable t) {
            FileLog.e(t);
            return null;
        }
    }

    public static File saveBitmapToTempFile(Bitmap bitmap, String prefix) {
        try {
            Context ctx = ApplicationLoader.applicationContext;
            if (ctx == null) return null;
            File shareDir = new File(ctx.getCacheDir(), "music_stats_share");
            if (!shareDir.exists()) {
                shareDir.mkdirs();
            }
            File outFile = new File(shareDir, prefix + "_" + System.currentTimeMillis() + ".png");
            FileOutputStream fos = new FileOutputStream(outFile);
            bitmap.compress(Bitmap.CompressFormat.PNG, 100, fos);
            fos.flush();
            fos.close();
            return outFile;
        } catch (Throwable t) {
            FileLog.e(t);
            return null;
        }
    }

    public static void sendPhotoToDialog(final long dialogId, final File photoFile) {
        sendPhotoToDialog(dialogId, photoFile, null);
    }

    public static void sendPhotoToDialog(final long dialogId, final File photoFile, String customCaption) {
        if (photoFile == null || !photoFile.exists()) return;
        try {
            AccountInstance ai = AccountInstance.getInstance(UserConfig.selectedAccount);
            String caption = customCaption != null ? customCaption : (isRussian() ? "Подсчитано с Max Music Stats" : "Counted with Max Music Stats");
            ArrayList entities = new ArrayList();
            int linkIdx = caption.indexOf("Max Music Stats");
            if (linkIdx >= 0) {
                Object entity = newTlInstanceCompat("org.telegram.tlgen.TLGen_MessageEntity_messageEntityTextUrl", "org.telegram.tgnet.TLRPC$TL_messageEntityTextUrl");
                if (entity != null) {
                    setFieldCompat(entity, "offset", Integer.valueOf(linkIdx));
                    setFieldCompat(entity, "length", Integer.valueOf("Max Music Stats".length()));
                    setFieldCompat(entity, "url", "https://t.me/MaxExteraPlugins/181");
                    entities.add(entity);
                }
            }

            Method bestMethod = null;
            for (Method m : SendMessagesHelper.class.getMethods()) {
                if ("prepareSendingPhoto".equals(m.getName())) {
                    Class<?>[] types = m.getParameterTypes();
                    if (types.length >= 8 && types[0] == AccountInstance.class && types[1] == String.class) {
                        if (bestMethod == null || types.length < bestMethod.getParameterTypes().length) {
                            bestMethod = m;
                        }
                    }
                }
            }
            if (bestMethod != null) {
                Class<?>[] types = bestMethod.getParameterTypes();
                Object[] args = new Object[types.length];
                args[0] = ai;
                args[1] = photoFile.getAbsolutePath();
                boolean entitiesSet = false;
                for (int i = 2; i < types.length; i++) {
                    if (types[i] == long.class) {
                        args[i] = dialogId;
                    } else if (types[i] == CharSequence.class) {
                        args[i] = caption;
                    } else if (types[i] == ArrayList.class) {
                        if (!entitiesSet) {
                            args[i] = entities;
                            entitiesSet = true;
                        } else {
                            args[i] = null;
                        }
                    } else if (types[i] == boolean.class) {
                        args[i] = true;
                    } else if (types[i] == int.class) {
                        args[i] = 0;
                    } else {
                        args[i] = null;
                    }
                }
                bestMethod.invoke(null, args);
                return;
            }
        } catch (Throwable t) {
            FileLog.e(t);
        }

        // Fallback: prepareSendingDocument
        try {
            AccountInstance ai = AccountInstance.getInstance(UserConfig.selectedAccount);
            String docCaption = customCaption != null ? customCaption : (isRussian() ? "Подсчитано с Max Music Stats" : "Counted with Max Music Stats");
            for (Method m : SendMessagesHelper.class.getMethods()) {
                if ("prepareSendingDocument".equals(m.getName())) {
                    Class<?>[] types = m.getParameterTypes();
                    if (types.length >= 4 && types[0] == AccountInstance.class) {
                        Object[] args = new Object[types.length];
                        args[0] = ai;
                        args[1] = photoFile.getAbsolutePath();
                        args[2] = photoFile.getAbsolutePath();
                        for (int i = 3; i < types.length; i++) {
                            if (types[i] == long.class) {
                                args[i] = dialogId;
                            } else if (types[i] == String.class) {
                                if (args[i] == null) {
                                    args[i] = (i <= 4) ? "image/png" : docCaption;
                                }
                            } else if (types[i] == boolean.class) {
                                args[i] = true;
                            } else if (types[i] == int.class) {
                                args[i] = 0;
                            } else {
                                args[i] = null;
                            }
                        }
                        m.invoke(null, args);
                        return;
                    }
                }
            }
        } catch (Throwable t2) {
            FileLog.e(t2);
        }
    }

    public static void shareStreakToChat() {
        try {
            final Bitmap bmp = renderStreakCardBitmap();
            if (bmp == null) return;
            final File tempFile = saveBitmapToTempFile(bmp, "streak_card");
            if (tempFile == null) return;

            pyOpenChatPicker(new DialogSelectCallback() {
                @Override
                public void onDialogSelected(final long dialogId) {
                    AndroidUtilities.runOnUIThread(new Runnable() {
                        @Override
                        public void run() {
                            try {
                                sendPhotoToDialog(dialogId, tempFile);
                                Context ctx = LaunchActivity.instance;
                                if (ctx != null) {
                                    Toast.makeText(ctx, isRussian() ? "Карточка отправлена в чат!" : "Card sent to chat!", Toast.LENGTH_SHORT).show();
                                }
                            } catch (Throwable t) {
                                FileLog.e(t);
                            }
                        }
                    }, 100);
                }
            });
        } catch (Throwable t) {
            FileLog.e(t);
        }
    }

    public static String pyExportStats() {
        try {
            return StatsStore.getInstance().toJson();
        } catch (Throwable t) {
            FileLog.e(t);
            return null;
        }
    }

    public static boolean pyImportStats(String json) {
        try {
            return StatsStore.getInstance().importFromJson(json);
        } catch (Throwable t) {
            FileLog.e(t);
            return false;
        }
    }

    public static void pyOpenChatPicker(final DialogSelectCallback callback) {
        AndroidUtilities.runOnUIThread(new Runnable() { // from class: com.exteraplugins.music_stats.Main.ChatPickerRunnable
            @Override
            public void run() {
                try {
                    BaseFragment lastFragment = LaunchActivity.getLastFragment();
                    if (lastFragment == null) return;

                    Bundle args = new Bundle();
                    args.putBoolean("onlySelect", true);
                    args.putBoolean("checkCanWrite", true);
                    args.putBoolean("canSelectTopics", true);
                    args.putBoolean("resetDelegate", true);

                    final DialogsActivity fragment = new DialogsActivity(args);
                    Class<?> delegateClass = Class.forName("org.telegram.ui.DialogsActivity$DialogsActivityDelegate");
                    Object proxy = Proxy.newProxyInstance(delegateClass.getClassLoader(), new Class<?>[]{delegateClass}, new InvocationHandler() {
                        @Override
                        public Object invoke(Object prx, Method method, Object[] mArgs) throws Throwable {
                            if ("didSelectDialogs".equals(method.getName())) {
                                if (mArgs != null && mArgs.length > 1 && mArgs[1] instanceof ArrayList) {
                                    ArrayList<?> list = (ArrayList<?>) mArgs[1];
                                    if (!list.isEmpty()) {
                                        Object first = list.get(0);
                                        long did = 0;
                                        if (first instanceof Number) {
                                            did = ((Number) first).longValue();
                                        } else {
                                            try {
                                                Field f = first.getClass().getDeclaredField("dialogId");
                                                f.setAccessible(true);
                                                did = f.getLong(first);
                                            } catch (Throwable ignored) {
                                                try {
                                                    Field f = first.getClass().getDeclaredField("id");
                                                    f.setAccessible(true);
                                                    did = f.getLong(first);
                                                } catch (Throwable ignored2) {}
                                            }
                                        }
                                        if (did != 0) {
                                            fragment.finishFragment();
                                            if (callback != null) {
                                                final long selectedDid = did;
                                                AndroidUtilities.runOnUIThread(new Runnable() {
                                                    @Override
                                                    public void run() {
                                                        callback.onDialogSelected(selectedDid);
                                                    }
                                                }, 300);
                                            }
                                        }
                                    }
                                }
                                return true;
                            }
                            Class<?> ret = method.getReturnType();
                            if (ret == boolean.class) return Boolean.FALSE;
                            if (ret == int.class) return 0;
                            if (ret == long.class) return 0L;
                            if (ret == float.class) return 0f;
                            if (ret == double.class) return 0d;
                            return null;
                        }
                    });

                    Method setDelegate = DialogsActivity.class.getMethod("setDelegate", delegateClass);
                    setDelegate.invoke(fragment, proxy);
                    lastFragment.presentFragment(fragment);
                } catch (Throwable t) {
                    FileLog.e(t);
                }
            }
        });
    }

    public static String pyGetEarliestDate() {
        try {
            return StatsStore.getInstance().getEarliestDate();
        } catch (Throwable t) {
            FileLog.e(t);
            return "";
        }
    }

    public static int pyImportYmTracks(String jsonArrayStr) {
        try {
            if (TextUtils.isEmpty(jsonArrayStr)) return 0;
            JSONArray arr = new JSONArray(jsonArrayStr);
            return StatsStore.getInstance().importYmTracks(arr);
        } catch (Throwable t) {
            FileLog.e(t);
            return 0;
        }
    }

    public static long pyRollbackYmDuplicates(String targetDateStr, String realYmTracksJson) {
        try {
            return StatsStore.getInstance().rollbackYmDuplicates(targetDateStr, realYmTracksJson);
        } catch (Throwable t) {
            FileLog.e(t);
            return 0L;
        }
    }

    public static class YmSyncProgressDialog {
        private static volatile YmSyncProgressDialog current;
        private Dialog dialog;
        private TextView titleTv;
        private ProgressBar progressBar;
        private TextView percentTv;
        private TextView statusTv;
        private TextView detailsTv;
        private TextView positiveBtn;

        public static void show(final String periodStr) {
            AndroidUtilities.runOnUIThread(new Runnable() {
                @Override
                public void run() {
                    try {
                        dismissCurrent();
                        Context context = null;
                        BaseFragment lastFrag = LaunchActivity.getLastFragment();
                        if (lastFrag != null && lastFrag.getParentActivity() != null) {
                            context = lastFrag.getParentActivity();
                        }
                        if (context == null && LaunchActivity.instance != null) {
                            context = LaunchActivity.instance;
                        }
                        if (context == null) {
                            context = ApplicationLoader.applicationContext;
                        }
                        if (context == null) return;

                        boolean isRu = isRussian();
                        M3Palette pal = M3Palette.resolve(context);

                        final Dialog d = new Dialog(context);
                        d.requestWindowFeature(android.view.Window.FEATURE_NO_TITLE);

                        FrameLayout outer = new FrameLayout(context);
                        outer.setPadding(AndroidUtilities.dp(20), AndroidUtilities.dp(20), AndroidUtilities.dp(20), AndroidUtilities.dp(20));

                        LinearLayout layout = new LinearLayout(context);
                        layout.setOrientation(LinearLayout.VERTICAL);
                        layout.setBackground(createM3Shape(pal.surfaceContainerHigh, 28, 28, 0));
                        layout.setPadding(AndroidUtilities.dp(24), AndroidUtilities.dp(22), AndroidUtilities.dp(24), AndroidUtilities.dp(20));

                        TextView title = new TextView(context);
                        title.setText(isRu ? "Синхронизация Яндекс Музыки" : "Yandex Music Sync");
                        title.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 18);
                        title.setTypeface(AndroidUtilities.bold());
                        title.setTextColor(pal.onSurface);
                        layout.addView(title);

                        if (!TextUtils.isEmpty(periodStr)) {
                            TextView period = new TextView(context);
                            period.setText((isRu ? "Период: " : "Period: ") + periodStr);
                            period.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13);
                            period.setTextColor(pal.onSurfaceVariant);
                            period.setPadding(0, AndroidUtilities.dp(4), 0, AndroidUtilities.dp(10));
                            layout.addView(period);
                        }

                        LinearLayout pbRow = new LinearLayout(context);
                        pbRow.setOrientation(LinearLayout.HORIZONTAL);
                        pbRow.setGravity(Gravity.CENTER_VERTICAL);
                        pbRow.setPadding(0, AndroidUtilities.dp(10), 0, 0);

                        ProgressBar pb = new ProgressBar(context, null, android.R.attr.progressBarStyleHorizontal);
                        pb.setMax(100);
                        pb.setProgress(0);
                        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.LOLLIPOP) {
                            pb.setProgressTintList(ColorStateList.valueOf(pal.primary));
                            pb.setProgressBackgroundTintList(ColorStateList.valueOf(pal.surfaceContainerHighest));
                        }
                        pbRow.addView(pb, new LinearLayout.LayoutParams(0, AndroidUtilities.dp(8), 1.0f));

                        TextView pct = new TextView(context);
                        pct.setText("0%");
                        pct.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 12);
                        pct.setTypeface(AndroidUtilities.bold());
                        pct.setTextColor(pal.onPrimaryContainer);
                        pct.setBackground(createM3Shape(pal.primaryContainer, 999, 999, 0));
                        pct.setPadding(AndroidUtilities.dp(10), AndroidUtilities.dp(3), AndroidUtilities.dp(10), AndroidUtilities.dp(3));
                        pbRow.addView(pct, LayoutHelper.createLinear(WC, WC, 10, 0, 0, 0));

                        layout.addView(pbRow);

                        TextView status = new TextView(context);
                        status.setText(isRu ? "Подготовка..." : "Preparing...");
                        status.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 14);
                        status.setTextColor(pal.onSurface);
                        status.setPadding(0, AndroidUtilities.dp(14), 0, AndroidUtilities.dp(4));
                        layout.addView(status);

                        TextView details = new TextView(context);
                        details.setText(isRu ? "Добавлено: 0 • Пропущено: 0" : "Added: 0 • Skipped: 0");
                        details.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 12.5f);
                        details.setTextColor(pal.onSurfaceVariant);
                        layout.addView(details);

                        TextView doneBtn = new TextView(context);
                        doneBtn.setText(isRu ? "Готово" : "Done");
                        doneBtn.setAllCaps(false);
                        doneBtn.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 14);
                        doneBtn.setTypeface(AndroidUtilities.bold());
                        doneBtn.setGravity(Gravity.CENTER);
                        doneBtn.setTextColor(pal.onPrimary);
                        int btnRipple = (pal.onPrimary & 0x00FFFFFF) | 0x26000000;
                        doneBtn.setBackground(createM3Ripple(pal.primary, btnRipple, 999, 999, 0));
                        doneBtn.setPadding(AndroidUtilities.dp(20), AndroidUtilities.dp(11), AndroidUtilities.dp(20), AndroidUtilities.dp(11));
                        doneBtn.setVisibility(View.GONE);
                        doneBtn.setOnClickListener(new View.OnClickListener() {
                            @Override
                            public void onClick(View v) {
                                v.performHapticFeedback(HapticFeedbackConstants.KEYBOARD_TAP);
                                try {
                                    d.dismiss();
                                } catch (Throwable ignored) {}
                            }
                        });
                        layout.addView(doneBtn, LayoutHelper.createLinear(MP, WC, 0, 18, 0, 0));

                        outer.addView(layout, LayoutHelper.createFrame(MP, WC));
                        d.setContentView(outer);
                        if (d.getWindow() != null) {
                            d.getWindow().setBackgroundDrawable(new ColorDrawable(Color.TRANSPARENT));
                            d.getWindow().setLayout(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
                        }
                        d.setCanceledOnTouchOutside(false);
                        d.setCancelable(false);
                        d.show();

                        YmSyncProgressDialog inst = new YmSyncProgressDialog();
                        inst.dialog = d;
                        inst.titleTv = title;
                        inst.progressBar = pb;
                        inst.percentTv = pct;
                        inst.statusTv = status;
                        inst.detailsTv = details;
                        inst.positiveBtn = doneBtn;
                        current = inst;
                    } catch (Throwable t) {
                        FileLog.e(t);
                    }
                }
            });
        }

        public static void update(final int percent, final String statusText, final int added, final int skipped) {
            AndroidUtilities.runOnUIThread(new Runnable() {
                @Override
                public void run() {
                    try {
                        YmSyncProgressDialog inst = current;
                        if (inst == null || inst.dialog == null) return;
                        if (inst.progressBar != null) {
                            inst.progressBar.setProgress(percent);
                        }
                        if (inst.percentTv != null) {
                            inst.percentTv.setText(percent + "%");
                        }
                        if (inst.statusTv != null && statusText != null) {
                            inst.statusTv.setText(statusText);
                        }
                        if (inst.detailsTv != null) {
                            boolean isRu = isRussian();
                            inst.detailsTv.setText((isRu ? "Добавлено: " : "Added: ") + added + (isRu ? " • Пропущено дубликатов: " : " • Skipped duplicates: ") + skipped);
                        }
                    } catch (Throwable t) {
                        FileLog.e(t);
                    }
                }
            });
        }

        public static void finish(final String resultSummary, final int totalAdded, final int totalSkipped) {
            AndroidUtilities.runOnUIThread(new Runnable() {
                @Override
                public void run() {
                    try {
                        YmSyncProgressDialog inst = current;
                        if (inst == null || inst.dialog == null) return;
                        boolean isRu = isRussian();
                        if (inst.progressBar != null) {
                            inst.progressBar.setProgress(100);
                        }
                        if (inst.percentTv != null) {
                            inst.percentTv.setText("100%");
                        }
                        if (inst.titleTv != null) {
                            inst.titleTv.setText(isRu ? "Синхронизация завершена!" : "Sync Completed!");
                        }
                        if (inst.statusTv != null) {
                            inst.statusTv.setText(resultSummary != null ? resultSummary : (isRu ? "Статистика успешно обновлена" : "Stats updated successfully"));
                        }
                        if (inst.detailsTv != null) {
                            inst.detailsTv.setText((isRu ? "Добавлено новых треков: " : "Added new tracks: ") + totalAdded + "\n" + (isRu ? "Пропущено дубликатов: " : "Skipped duplicates: ") + totalSkipped);
                        }
                        if (inst.dialog != null) {
                            inst.dialog.setCancelable(true);
                            inst.dialog.setCanceledOnTouchOutside(true);
                        }
                        if (inst.positiveBtn != null) {
                            inst.positiveBtn.setVisibility(View.VISIBLE);
                            if (inst.positiveBtn instanceof TextView) {
                                ((TextView) inst.positiveBtn).setText(isRu ? "Готово" : "Done");
                            }
                        }
                    } catch (Throwable t) {
                        FileLog.e(t);
                    }
                }
            });
        }

        public static void dismissCurrent() {
            try {
                if (current != null && current.dialog != null) {
                    current.dialog.dismiss();
                    current = null;
                }
            } catch (Throwable t) {
                FileLog.e(t);
            }
        }
    }

    public static void pyShowYmProgress(String periodStr) {
        YmSyncProgressDialog.show(periodStr);
    }

    public static void pyUpdateYmProgress(String jsonStr) {
        try {
            JSONObject obj = new JSONObject(jsonStr);
            int percent = obj.optInt("percent", 0);
            String status = obj.optString("status", "");
            int added = obj.optInt("added", 0);
            int skipped = obj.optInt("skipped", 0);
            YmSyncProgressDialog.update(percent, status, added, skipped);
        } catch (Throwable t) {
            FileLog.e(t);
        }
    }

    public static void pyUpdateYmProgress(int percent, String status, int added, int skipped) {
        YmSyncProgressDialog.update(percent, status, added, skipped);
    }

    public static void pyFinishYmProgress(String jsonStr) {
        try {
            JSONObject obj = new JSONObject(jsonStr);
            String summary = obj.optString("summary", "");
            int added = obj.optInt("added", 0);
            int skipped = obj.optInt("skipped", 0);
            YmSyncProgressDialog.finish(summary, added, skipped);
        } catch (Throwable t) {
            FileLog.e(t);
        }
    }

    public static void pyFinishYmProgress(String resultSummary, int totalAdded, int totalSkipped) {
        YmSyncProgressDialog.finish(resultSummary, totalAdded, totalSkipped);
    }

    public static void pyDismissYmProgress() {
        YmSyncProgressDialog.dismissCurrent();
    }

    // =========================================================================
    // StatsStore - In-memory and persistent storage of listening history
    // =========================================================================
    public static class StatsStore {
        private static final Map<Long, StatsStore> STORES = new HashMap<Long, StatsStore>();
        private static final java.util.concurrent.ExecutorService SAVE_EXECUTOR =
                java.util.concurrent.Executors.newSingleThreadExecutor(new java.util.concurrent.ThreadFactory() {
                    @Override
                    public Thread newThread(Runnable r) {
                        Thread t = new Thread(r, "MusicStats-Save");
                        t.setDaemon(true);
                        return t;
                    }
                });
        private static final String PREFS_NAME = "music_stats_prefs";
        private static final String KEY_ENABLED = "tracking_enabled";
        private static final String KEY_SHOW_IN_SETTINGS = "show_in_settings";

        public static void flushAllDirtySync() {
            List<StatsStore> snapshot;
            synchronized (STORES) {
                snapshot = new ArrayList<StatsStore>(STORES.values());
            }
            for (StatsStore s : snapshot) {
                try {
                    if (s != null) {
                        s.saveToFileSync();
                    }
                } catch (Throwable t) {
                    FileLog.e(t);
                }
            }
        }

        public static StatsStore getInstance() {
            return getInstance(getCurrentAccountKey());
        }

                private int appLanguage = 0;
        public void setAppLanguage(int lang) {
            this.appLanguage = lang;
            if (ApplicationLoader.applicationContext != null) {
                ApplicationLoader.applicationContext
                        .getSharedPreferences("music_stats_prefs", 0)
                        .edit()
                        .putInt("app_language", lang)
                        .apply();
            }
        }
        public int getAppLanguage() {
            return appLanguage;
        }

public static StatsStore getInstance(long accountKey) {
            synchronized (STORES) {
                StatsStore store = STORES.get(accountKey);
                if (store == null) {
                    store = new StatsStore(accountKey);
                    if (ApplicationLoader.applicationContext != null) {
                        store.init(ApplicationLoader.applicationContext);
                    }
                    STORES.put(accountKey, store);
                }
                return store;
            }
        }


        public static class ArtistStats {
            public String artist = "";
            public long totalListenTimeSec = 0L;
            public int totalPlayCount = 0;
            public int uniqueTracksCount = 0;
        }

        public ArtistStats getArtistStats(String artist) {
            ArtistStats stats = new ArtistStats();
            stats.artist = artist != null ? artist.trim() : "";
            HashSet<String> tracksSet = new HashSet<String>();
            synchronized (lock) {
                for (DayData d : daysMap.values()) {
                    for (SongItem s : d.songs.values()) {
                        if (s.artist != null && s.artist.trim().equalsIgnoreCase(stats.artist)) {
                            stats.totalListenTimeSec += s.listenTimeSec;
                            stats.totalPlayCount += s.playCount;
                            tracksSet.add(s.title.trim().toLowerCase());
                        }
                    }
                }
            }
            stats.uniqueTracksCount = tracksSet.size();
            return stats;
        }

        public List<SongItem> getTopSongsForArtist(String artist, int limit) {
            Map<String, SongItem> map = new HashMap<String, SongItem>();
            String target = artist != null ? artist.trim() : "";
            synchronized (lock) {
                for (DayData d : daysMap.values()) {
                    for (SongItem s : d.songs.values()) {
                        if (s.artist != null && s.artist.trim().equalsIgnoreCase(target)) {
                            String k = s.title.trim().toLowerCase();
                            SongItem item = map.get(k);
                            if (item == null) {
                                item = new SongItem(s.title, s.artist, s.trackDurationSec);
                                map.put(k, item);
                            }
                            item.playCount += s.playCount;
                            item.listenTimeSec += s.listenTimeSec;
                            if (item.trackDurationSec <= 0 && s.trackDurationSec > 0) {
                                item.trackDurationSec = s.trackDurationSec;
                            }
                        }
                    }
                }
            }
            List<SongItem> list = new ArrayList<SongItem>(map.values());
            Collections.sort(list, new Comparator<SongItem>() {
                @Override
                public int compare(SongItem o1, SongItem o2) {
                    int c1 = Math.max(o1.playCount, o1.listenTimeSec >= 20 ? 1 : 0);
                    int c2 = Math.max(o2.playCount, o2.listenTimeSec >= 20 ? 1 : 0);
                    if (c2 != c1) {
                        return Integer.compare(c2, c1);
                    }
                    return Long.compare(o2.listenTimeSec, o1.listenTimeSec);
                }
            });
            if (limit > 0 && list.size() > limit) {
                return list.subList(0, limit);
            }
            return list;
        }

        public List<ArtistItem> getTopArtistsForDay(String dateStr, int limit) {
            DayData d = getDayData(dateStr);
            if (d == null || d.songs.isEmpty()) return new ArrayList<ArtistItem>();
            Map<String, ArtistItem> map = new HashMap<String, ArtistItem>();
            synchronized (lock) {
                for (SongItem s : d.songs.values()) {
                    if (s.artist != null && !s.artist.trim().isEmpty()) {
                        String aName = s.artist.trim();
                        ArtistItem ai = map.get(aName.toLowerCase());
                        if (ai == null) {
                            ai = new ArtistItem(aName);
                            map.put(aName.toLowerCase(), ai);
                        }
                        ai.songsSet.add(s.title.trim().toLowerCase());
                        ai.songsCount = ai.songsSet.size();
                        ai.totalTracks += s.playCount;
                        ai.totalSeconds += s.listenTimeSec;
                    }
                }
            }
            List<ArtistItem> list = new ArrayList<ArtistItem>(map.values());
            Collections.sort(list, new Comparator<ArtistItem>() {
                @Override
                public int compare(ArtistItem o1, ArtistItem o2) {
                    if (o2.totalTracks != o1.totalTracks) {
                        return Integer.compare(o2.totalTracks, o1.totalTracks);
                    }
                    return Long.compare(o2.totalSeconds, o1.totalSeconds);
                }
            });
            if (limit > 0 && list.size() > limit) {
                return list.subList(0, limit);
            }
            return list;
        }

        public static boolean isDebugMode() {
            try {
                SharedPreferences prefs = getInstance().getPreferences();
                return false;
            } catch (Throwable ignored) {
                return false;
            }
        }

        public static class YearReviewData {
            public int year;
            public long totalSeconds = 0L;
            public int totalTracks = 0;
            public int activeDays = 0;
            public DayData recordTracksDay = null;
            public DayData recordSecondsDay = null;
            public int peakMonth = -1;
            public String peakMonthName = "";
            public int peakMonthTracks = 0;
            public long peakMonthSeconds = 0L;
            public List<SongItem> topSongs = new ArrayList<SongItem>();
            public List<ArtistItem> topArtists = new ArrayList<ArtistItem>();
        }

        public YearReviewData getYearReviewData(int targetYear) {
            YearReviewData data = new YearReviewData();
            data.year = targetYear;
            long[] monthSeconds = new long[12];
            Map<String, SongItem> songsAgg = new HashMap<String, SongItem>();
            Map<String, ArtistItem> artistsAgg = new HashMap<String, ArtistItem>();

            synchronized (lock) {
                for (DayData d : daysMap.values()) {
                    if (d.date == null) continue;
                    String[] parts = d.date.split("-");
                    if (parts.length >= 3) {
                        try {
                            int yr = Integer.parseInt(parts[0]);
                            if (yr == targetYear) {
                                if (d.seconds > 0 || d.tracks > 0) {
                                    data.activeDays++;
                                    data.totalSeconds += d.seconds;
                                    data.totalTracks += d.tracks;

                                    int mIdx = Integer.parseInt(parts[1]) - 1;
                                    if (mIdx >= 0 && mIdx < 12) {
                                        monthSeconds[mIdx] += d.seconds;
                                    }

                                    if (data.recordTracksDay == null || d.tracks > data.recordTracksDay.tracks) {
                                        data.recordTracksDay = d;
                                    }
                                    if (data.recordSecondsDay == null || d.seconds > data.recordSecondsDay.seconds) {
                                        data.recordSecondsDay = d;
                                    }

                                    for (SongItem s : d.songs.values()) {
                                        String skey = (s.artist != null ? s.artist.trim() : "") + " - " + (s.title != null ? s.title.trim() : "");
                                        SongItem agg = songsAgg.get(skey.toLowerCase());
                                        if (agg == null) {
                                            agg = new SongItem(s.title, s.artist, s.trackDurationSec);
                                            songsAgg.put(skey.toLowerCase(), agg);
                                        }
                                        agg.playCount += s.playCount;
                                        agg.listenTimeSec += s.listenTimeSec;
                                        if (agg.trackDurationSec <= 0 && s.trackDurationSec > 0) {
                                            agg.trackDurationSec = s.trackDurationSec;
                                        }

                                        if (s.artist != null && !s.artist.trim().isEmpty()) {
                                            String aName = s.artist.trim();
                                            ArtistItem aAgg = artistsAgg.get(aName.toLowerCase());
                                            if (aAgg == null) {
                                                aAgg = new ArtistItem(aName);
                                                artistsAgg.put(aName.toLowerCase(), aAgg);
                                            }
                                            aAgg.songsSet.add(s.title.trim().toLowerCase());
                                            aAgg.songsCount = aAgg.songsSet.size();
                                            aAgg.totalTracks += s.playCount;
                                            aAgg.totalSeconds += s.listenTimeSec;
                                        }
                                    }
                                }
                            }
                        } catch (Throwable ignored) {}
                    }
                }
            }

            String[] ruMonthNames = new String[]{"Январь", "Февраль", "Март", "Апрель", "Май", "Июнь", "Июль", "Август", "Сентябрь", "Октябрь", "Ноябрь", "Декабрь"};
            String[] enMonthNames = new String[]{"January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"};
            for (int m = 0; m < 12; m++) {
                if (monthSeconds[m] > data.peakMonthSeconds) {
                    data.peakMonthSeconds = monthSeconds[m];
                    data.peakMonth = m;
                    data.peakMonthName = isRussian() ? ruMonthNames[m] : enMonthNames[m];
                }
            }

            List<SongItem> sList = new ArrayList<SongItem>(songsAgg.values());
            Collections.sort(sList, new Comparator<SongItem>() {
                @Override
                public int compare(SongItem o1, SongItem o2) {
                    if (o2.listenTimeSec != o1.listenTimeSec) {
                        return Long.compare(o2.listenTimeSec, o1.listenTimeSec);
                    }
                    return Integer.compare(o2.playCount, o1.playCount);
                }
            });
            if (sList.size() > 3) {
                data.topSongs = new ArrayList<SongItem>(sList.subList(0, 3));
            } else {
                data.topSongs = sList;
            }

            List<ArtistItem> aList = new ArrayList<ArtistItem>(artistsAgg.values());
            Collections.sort(aList, new Comparator<ArtistItem>() {
                @Override
                public int compare(ArtistItem o1, ArtistItem o2) {
                    if (o2.totalTracks != o1.totalTracks) {
                        return Integer.compare(o2.totalTracks, o1.totalTracks);
                    }
                    return Long.compare(o2.totalSeconds, o1.totalSeconds);
                }
            });
            if (aList.size() > 3) {
                data.topArtists = new ArrayList<ArtistItem>(aList.subList(0, 3));
            } else {
                data.topArtists = aList;
            }

            if (isDebugMode() && data.totalSeconds == 0) {
                data.totalSeconds = 125430L;
                data.totalTracks = 482;
                data.activeDays = 124;
                data.peakMonth = 9;
                DayData mockD1 = new DayData(targetYear + "-07-15");
                mockD1.tracks = 48;
                mockD1.seconds = 8520L;
                data.recordTracksDay = mockD1;
                DayData mockD2 = new DayData(targetYear + "-10-22");
                mockD2.tracks = 36;
                mockD2.seconds = 11400L;
                data.recordSecondsDay = mockD2;

                if (data.topSongs.isEmpty()) {
                    SongItem s1 = new SongItem("Starboy", "The Weeknd", 230);
                    s1.playCount = 142;
                    s1.listenTimeSec = 32660L;
                    SongItem s2 = new SongItem("Blinding Lights", "The Weeknd", 200);
                    s2.playCount = 98;
                    s2.listenTimeSec = 19600L;
                    SongItem s3 = new SongItem("Sweater Weather", "The Neighbourhood", 240);
                    s3.playCount = 74;
                    s3.listenTimeSec = 17760L;
                    data.topSongs.add(s1);
                    data.topSongs.add(s2);
                    data.topSongs.add(s3);
                }

                if (data.topArtists.isEmpty()) {
                    ArtistItem a1 = new ArtistItem("The Weeknd");
                    a1.totalSeconds = 54200L;
                    a1.totalTracks = 240;
                    ArtistItem a2 = new ArtistItem("The Neighbourhood");
                    a2.totalSeconds = 28400L;
                    a2.totalTracks = 112;
                    ArtistItem a3 = new ArtistItem("Arctic Monkeys");
                    a3.totalSeconds = 19800L;
                    a3.totalTracks = 76;
                    data.topArtists.add(a1);
                    data.topArtists.add(a2);
                    data.topArtists.add(a3);
                }
            }

            return data;
        }

        public static boolean isCollectionsEnabled() {
            try {
                if (ApplicationLoader.applicationContext != null) {
                    return ApplicationLoader.applicationContext.getSharedPreferences("music_stats_prefs", 0).getBoolean("collections_enabled", false);
                }
            } catch (Throwable ignored) {}
            return false;
        }

        public static void setCollectionsEnabled(boolean enabled) {
            try {
                if (ApplicationLoader.applicationContext != null) {
                    ApplicationLoader.applicationContext.getSharedPreferences("music_stats_prefs", 0).edit().putBoolean("collections_enabled", enabled).apply();
                }
            } catch (Throwable ignored) {}
        }

        public static String formatTracksCount(int count, boolean isRu) {
            if (count <= 0) return isRu ? "Нет треков" : "No tracks";
            if (!isRu) return count + (count == 1 ? " track" : " tracks");
            int rem100 = count % 100;
            int rem10 = count % 10;
            if (rem100 >= 11 && rem100 <= 19) return count + " треков";
            if (rem10 == 1) return count + " трек";
            if (rem10 >= 2 && rem10 <= 4) return count + " трека";
            return count + " треков";
        }

        public SharedPreferences getPreferences() {
            if (this.context != null) {
                return this.context.getSharedPreferences(PREFS_NAME, 0);
            }
            if (ApplicationLoader.applicationContext != null) {
                return ApplicationLoader.applicationContext.getSharedPreferences(PREFS_NAME, 0);
            }
            return null;
        }

        private final long accountKey;
        private final String fileName;
        private Context context;
        private boolean enabled = true;
        private boolean showInSettings = true;

        public StatsStore() {
            this(0L);
        }

        public StatsStore(long accountKey) {
            this.accountKey = accountKey;
            if (accountKey == 0L) {
                this.fileName = "music_stats_data.json";
            } else {
                this.fileName = "music_stats_data_acc_" + accountKey + ".json";
            }
        }

        private long totalSeconds = 0;
        private int totalTracks = 0;
        private int maxDayTracks = 0;
        private String maxDayTracksDate = "";
        private long maxDaySeconds = 0;
        private String maxDaySecondsDate = "";

        private final Map<String, DayData> daysMap = new HashMap<String, DayData>();
        private final Set<String> syncedPlayIds = new HashSet<String>();
        private final Object lock = new Object();
        private final Object writeLock = new Object();
        private boolean isDirty = false;

        public boolean isDirty() {
            synchronized (lock) {
                return isDirty;
            }
        }



        public void init(Context ctx) {
            this.context = ctx.getApplicationContext();
            SharedPreferences prefs = ctx.getSharedPreferences(PREFS_NAME, 0);
            this.enabled = prefs.getBoolean(KEY_ENABLED, true);
            this.showInSettings = prefs.getBoolean(KEY_SHOW_IN_SETTINGS, true);
            if (prefs.contains("ignore_accounts")) {
                ignoreAccounts = prefs.getBoolean("ignore_accounts", true);
            } else if (prefs.contains("separate_accounts")) {
                ignoreAccounts = !prefs.getBoolean("separate_accounts", false);
            } else {
                ignoreAccounts = true;
            }
            separateAccounts = !ignoreAccounts;
            uiStyle = prefs.getInt("ui_style", 0);
            appLanguage = prefs.getInt("app_language", 0);
            Main.appLanguage = appLanguage;
            loadFromFile();
        }

        public boolean isEnabled() {
            return this.enabled;
        }

        public void setEnabled(boolean enabled) {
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
        }

        public void addListeningTime(String dateStr, long deltaSec) {
            addListeningTime(dateStr, deltaSec, null, null, 0);
        }

        public void addListeningTime(String dateStr, long deltaSec, String title, String artist, long trackDurationSec) {
            if (deltaSec <= 0) return;
            synchronized (lock) {
                totalSeconds += deltaSec;
                DayData day = getOrCreateDay(dateStr);
                day.seconds += deltaSec;

                if (day.seconds > maxDaySeconds) {
                    maxDaySeconds = day.seconds;
                    maxDaySecondsDate = dateStr;
                }

                if (!TextUtils.isEmpty(title)) {
                    String songKey = (artist != null ? artist.trim() : "") + " - " + title.trim();
                    SongItem song = day.songs.get(songKey);
                    if (song == null) {
                        song = new SongItem(title, artist, trackDurationSec);
                        day.songs.put(songKey, song);
                    }
                    song.listenTimeSec += deltaSec;
                }
                isDirty = true;
            }
        }

        public String getEarliestDate() {
            synchronized (lock) {
                String earliest = null;
                for (String d : daysMap.keySet()) {
                    if (earliest == null || d.compareTo(earliest) < 0) {
                        earliest = d;
                    }
                }
                return earliest != null ? earliest : "";
            }
        }

        public boolean deleteTrackStats(String title, String artist) {
            if (TextUtils.isEmpty(title)) return false;
            String tTarget = title.trim();
            String aTarget = artist != null ? artist.trim() : "";
            boolean changed = false;
            synchronized (lock) {
                for (DayData d : daysMap.values()) {
                    List<String> keysToRemove = new ArrayList<String>();
                    for (Map.Entry<String, SongItem> entry : d.songs.entrySet()) {
                        SongItem s = entry.getValue();
                        if (s != null && s.title != null && s.title.trim().equalsIgnoreCase(tTarget)) {
                            boolean artistMatches = TextUtils.isEmpty(aTarget) || (s.artist != null && s.artist.trim().equalsIgnoreCase(aTarget));
                            if (artistMatches) {
                                keysToRemove.add(entry.getKey());
                                d.tracks = Math.max(0, d.tracks - s.playCount);
                                d.seconds = Math.max(0L, d.seconds - s.listenTimeSec);
                                changed = true;
                            }
                        }
                    }
                    for (String k : keysToRemove) {
                        d.songs.remove(k);
                    }
                    if (d.songs.isEmpty()) {
                        d.seconds = 0L;
                        d.tracks = 0;
                    }
                }
                if (changed) {
                    recalculateTotalsLocked();
                    isDirty = true;
                }
            }
            if (changed) {
                saveToFileSync();
            }
            return changed;
        }

        public boolean deleteArtistStats(String artist) {
            if (TextUtils.isEmpty(artist)) return false;
            String aTarget = artist.trim();
            boolean changed = false;
            synchronized (lock) {
                for (DayData d : daysMap.values()) {
                    List<String> keysToRemove = new ArrayList<String>();
                    for (Map.Entry<String, SongItem> entry : d.songs.entrySet()) {
                        SongItem s = entry.getValue();
                        if (s != null && s.artist != null && s.artist.trim().equalsIgnoreCase(aTarget)) {
                            keysToRemove.add(entry.getKey());
                            d.tracks = Math.max(0, d.tracks - s.playCount);
                            d.seconds = Math.max(0L, d.seconds - s.listenTimeSec);
                            changed = true;
                        }
                    }
                    for (String k : keysToRemove) {
                        d.songs.remove(k);
                    }
                    if (d.songs.isEmpty()) {
                        d.seconds = 0L;
                        d.tracks = 0;
                    }
                }
                if (changed) {
                    recalculateTotalsLocked();
                    isDirty = true;
                }
            }
            if (changed) {
                saveToFileSync();
            }
            return changed;
        }

        public int importYmTracks(JSONArray arr) {
            if (arr == null || arr.length() == 0) return 0;
            int count = 0;
            boolean hasTodayTracks = false;
            String todayStr = getTodayDateStr();
            synchronized (lock) {
                for (int i = 0; i < arr.length(); i++) {
                    JSONObject obj = arr.optJSONObject(i);
                    if (obj == null) continue;
                    String playId = obj.optString("id");
                    if (TextUtils.isEmpty(playId)) {
                        playId = obj.optString("play_id");
                    }
                    if (!TextUtils.isEmpty(playId)) {
                        if (syncedPlayIds.contains(playId)) {
                            continue;
                        }
                        syncedPlayIds.add(playId);
                    }

                    String dateStr = obj.optString("date");
                    String title = obj.optString("title");
                    String artist = obj.optString("artist");
                    long dur = obj.optLong("duration", 0L);
                    if (TextUtils.isEmpty(dateStr) || TextUtils.isEmpty(title)) continue;
                    if (dateStr.equals(todayStr)) {
                        hasTodayTracks = true;
                    }

                    totalTracks++;
                    DayData day = getOrCreateDay(dateStr);
                    day.tracks++;

                    String songKey = (artist != null ? artist.trim() : "") + " - " + title.trim();
                    SongItem song = day.songs.get(songKey);
                    if (song == null) {
                        song = new SongItem(title, artist, dur);
                        day.songs.put(songKey, song);
                    }
                    if (isCollectionsEnabled()) {
                        String trackId = obj.optString("track_id");
                        String trackUrl = obj.optString("track_url");
                        if (!TextUtils.isEmpty(trackUrl)) {
                            song.trackUrl = trackUrl;
                        }
                        if (!TextUtils.isEmpty(trackId)) {
                            song.sourceId = trackId;
                            if (TextUtils.isEmpty(song.trackUrl)) {
                                song.trackUrl = "https://music.yandex.ru/track/" + trackId;
                            }
                        }
                    }
                    song.playCount++;

                    if (dur > 0) {
                        totalSeconds += dur;
                        day.seconds += dur;
                        song.listenTimeSec += dur;
                        if (day.seconds > maxDaySeconds) {
                            maxDaySeconds = day.seconds;
                            maxDaySecondsDate = dateStr;
                        }
                    }
                    if (day.tracks > maxDayTracks) {
                        maxDayTracks = day.tracks;
                        maxDayTracksDate = dateStr;
                    }
                    count++;
                }
                if (hasTodayTracks) {
                    SharedPreferences prefs = getPreferences();
                    if (prefs != null) {
                        prefs.edit().putString("last_streak_notified_date", todayStr).apply();
                    }
                }
                isDirty = true;
            }
            saveToFileAsync();
            return count;
        }

        public long rollbackYmDuplicates(String targetDateStr, String realYmTracksJson) {
            if (TextUtils.isEmpty(targetDateStr) || TextUtils.isEmpty(realYmTracksJson)) return 0L;
            long rolledBackSec = 0L;
            int rolledBackTracks = 0;
            synchronized (lock) {
                DayData day = daysMap.get(targetDateStr);
                if (day == null || day.songs.isEmpty()) return 0L;

                try {
                    JSONArray arr = new JSONArray(realYmTracksJson);
                    Map<String, long[]> realCounts = new HashMap<String, long[]>();
                    for (int i = 0; i < arr.length(); i++) {
                        JSONObject obj = arr.optJSONObject(i);
                        if (obj == null) continue;
                        String title = obj.optString("title", "");
                        String artist = obj.optString("artist", "");
                        long dur = obj.optLong("duration", 0L);
                        String sKey = (artist != null ? artist.trim() : "") + " - " + (title != null ? title.trim() : "");
                        long[] info = realCounts.get(sKey);
                        if (info == null) {
                            info = new long[]{1L, dur};
                            realCounts.put(sKey, info);
                        } else {
                            info[0]++;
                            info[1] += dur;
                        }
                    }

                    for (Map.Entry<String, long[]> entry : realCounts.entrySet()) {
                        String sKey = entry.getKey();
                        long[] real = entry.getValue();
                        int realCount = (int) real[0];
                        long realDur = real[1];

                        SongItem song = day.songs.get(sKey);
                        if (song != null) {
                            if (song.playCount > realCount) {
                                int excessCount = song.playCount - realCount;
                                long excessSec = Math.max(0L, song.listenTimeSec - realDur);

                                song.playCount = realCount;
                                song.listenTimeSec = realDur;

                                rolledBackTracks += excessCount;
                                rolledBackSec += excessSec;
                            }
                        }
                    }

                    if (rolledBackSec > 0 || rolledBackTracks > 0) {
                        day.seconds = Math.max(0L, day.seconds - rolledBackSec);
                        day.tracks = Math.max(0, day.tracks - rolledBackTracks);
                        totalSeconds = Math.max(0L, totalSeconds - rolledBackSec);
                        totalTracks = Math.max(0, totalTracks - rolledBackTracks);

                        maxDaySeconds = 0;
                        maxDaySecondsDate = "";
                        maxDayTracks = 0;
                        maxDayTracksDate = "";
                        for (DayData d : daysMap.values()) {
                            if (d.seconds > maxDaySeconds) {
                                maxDaySeconds = d.seconds;
                                maxDaySecondsDate = d.date;
                            }
                            if (d.tracks > maxDayTracks) {
                                maxDayTracks = d.tracks;
                                maxDayTracksDate = d.date;
                            }
                        }
                        isDirty = true;
                        saveToFileSync();
                    }
                } catch (Throwable t) {
                    FileLog.e(t);
                }
            }
            return rolledBackSec;
        }

        public void recordTrackPlayed(String dateStr, String title, String artist, long durationSec) {
            synchronized (lock) {
                totalTracks++;
                DayData day = getOrCreateDay(dateStr);
                day.tracks++;

                String songKey = (artist != null ? artist.trim() : "") + " - " + (title != null ? title.trim() : "");
                SongItem song = day.songs.get(songKey);
                if (song == null) {
                    song = new SongItem(title, artist, durationSec);
                    day.songs.put(songKey, song);
                }
                song.playCount++;

                if (day.tracks > maxDayTracks) {
                    maxDayTracks = day.tracks;
                    maxDayTracksDate = dateStr;
                }
                isDirty = true;
            }
            saveToFileAsync();
        }

        public void mergeFrom(StatsStore other) {
            if (other == null || other == this) return;
            synchronized (lock) {
                synchronized (other.lock) {
                    for (Map.Entry<String, DayData> entry : other.daysMap.entrySet()) {
                        String date = entry.getKey();
                        DayData otherDay = entry.getValue();
                        if (otherDay == null) continue;

                        DayData ourDay = daysMap.get(date);
                        if (ourDay == null) {
                            ourDay = otherDay.copy();
                            daysMap.put(date, ourDay);
                        } else {
                            ourDay.seconds += otherDay.seconds;
                            ourDay.tracks += otherDay.tracks;
                            for (Map.Entry<String, SongItem> se : otherDay.songs.entrySet()) {
                                String sKey = se.getKey();
                                SongItem otherSong = se.getValue();
                                if (otherSong == null) continue;

                                SongItem ourSong = ourDay.songs.get(sKey);
                                if (ourSong == null) {
                                    ourDay.songs.put(sKey, otherSong.copy());
                                } else {
                                    ourSong.playCount += otherSong.playCount;
                                    ourSong.listenTimeSec += otherSong.listenTimeSec;
                                    if (ourSong.trackDurationSec <= 0 && otherSong.trackDurationSec > 0) {
                                        ourSong.trackDurationSec = otherSong.trackDurationSec;
                                    }
                                    if (ourSong.dialogId == 0L && otherSong.dialogId != 0L) {
                                        ourSong.dialogId = otherSong.dialogId;
                                        ourSong.messageId = otherSong.messageId;
                                    }
                                    if (TextUtils.isEmpty(ourSong.sourceId) && !TextUtils.isEmpty(otherSong.sourceId)) {
                                        ourSong.sourceId = otherSong.sourceId;
                                    }
                                    if (TextUtils.isEmpty(ourSong.trackUrl) && !TextUtils.isEmpty(otherSong.trackUrl)) {
                                        ourSong.trackUrl = otherSong.trackUrl;
                                    }
                                }
                            }
                        }
                    }
                    recalculateTotalsLocked();
                    isDirty = true;
                }
            }
        }

        private void recalculateTotalsLocked() {
            totalSeconds = 0;
            totalTracks = 0;
            maxDayTracks = 0;
            maxDayTracksDate = "";
            maxDaySeconds = 0;
            maxDaySecondsDate = "";

            for (DayData d : daysMap.values()) {
                totalSeconds += d.seconds;
                totalTracks += d.tracks;
                if (d.tracks > maxDayTracks) {
                    maxDayTracks = d.tracks;
                    maxDayTracksDate = d.date;
                }
                if (d.seconds > maxDaySeconds) {
                    maxDaySeconds = d.seconds;
                    maxDaySecondsDate = d.date;
                }
            }
        }

        private DayData getOrCreateDay(String dateStr) {
            DayData d = daysMap.get(dateStr);
            if (d == null) {
                d = new DayData(dateStr);
                daysMap.put(dateStr, d);
            }
            return d;
        }

        public DayData getDayData(String dateStr) {
            synchronized (lock) {
                DayData d = daysMap.get(dateStr);
                if (d != null) {
                    return d.copy();
                }
                return new DayData(dateStr);
            }
        }

        public long getTotalSeconds() {
            synchronized (lock) { return totalSeconds; }
        }

        public int getTotalTracks() {
            synchronized (lock) { return totalTracks; }
        }

        public int getMaxDayTracks() {
            synchronized (lock) { return maxDayTracks; }
        }

        public String getMaxDayTracksDate() {
            synchronized (lock) { return maxDayTracksDate; }
        }

        public long getMaxDaySeconds() {
            synchronized (lock) { return maxDaySeconds; }
        }

        public String getMaxDaySecondsDate() {
            synchronized (lock) { return maxDaySecondsDate; }
        }

        public int getActiveDaysCount() {
            synchronized (lock) { return daysMap.size(); }
        }

        public int calculateCurrentStreak() {
            synchronized (lock) {
                Calendar cal = Calendar.getInstance();
                SimpleDateFormat sdf = new SimpleDateFormat("yyyy-MM-dd", Locale.US);

                String todayStr = sdf.format(cal.getTime());
                DayData todayData = daysMap.get(todayStr);
                boolean listenedToday = (todayData != null && (todayData.seconds >= 15 || todayData.tracks > 0));

                cal.add(Calendar.DAY_OF_YEAR, -1);
                String yesterdayStr = sdf.format(cal.getTime());
                DayData yesterdayData = daysMap.get(yesterdayStr);
                boolean listenedYesterday = (yesterdayData != null && (yesterdayData.seconds >= 15 || yesterdayData.tracks > 0));

                if (!listenedToday && !listenedYesterday) {
                    return 0;
                }

                int streak = 0;
                if (listenedToday) {
                    streak++;
                    Calendar checkCal = Calendar.getInstance();
                    checkCal.add(Calendar.DAY_OF_YEAR, -1);
                    while (true) {
                        String dStr = sdf.format(checkCal.getTime());
                        DayData d = daysMap.get(dStr);
                        if (d != null && (d.seconds >= 15 || d.tracks > 0)) {
                            streak++;
                            checkCal.add(Calendar.DAY_OF_YEAR, -1);
                        } else {
                            break;
                        }
                    }
                } else {
                    streak++;
                    Calendar checkCal = Calendar.getInstance();
                    checkCal.add(Calendar.DAY_OF_YEAR, -2);
                    while (true) {
                        String dStr = sdf.format(checkCal.getTime());
                        DayData d = daysMap.get(dStr);
                        if (d != null && (d.seconds >= 15 || d.tracks > 0)) {
                            streak++;
                            checkCal.add(Calendar.DAY_OF_YEAR, -1);
                        } else {
                            break;
                        }
                    }
                }
                return streak;
            }
        }

        public int calculateStreakOnDate(String targetDateStr) {
            synchronized (lock) {
                if (TextUtils.isEmpty(targetDateStr)) return 0;
                DayData targetData = daysMap.get(targetDateStr);
                boolean listenedOnTarget = (targetData != null && (targetData.seconds >= 15 || targetData.tracks > 0));
                if (!listenedOnTarget) {
                    return 0;
                }
                int streak = 1;
                try {
                    String[] p = targetDateStr.split("-");
                    if (p.length != 3) return 1;
                    int y = Integer.parseInt(p[0]);
                    int m = Integer.parseInt(p[1]) - 1;
                    int d = Integer.parseInt(p[2]);

                    Calendar checkCal = Calendar.getInstance();
                    checkCal.set(y, m, d, 0, 0, 0);
                    checkCal.set(Calendar.MILLISECOND, 0);
                    checkCal.add(Calendar.DAY_OF_YEAR, -1);

                    SimpleDateFormat sdf = new SimpleDateFormat("yyyy-MM-dd", Locale.US);
                    while (true) {
                        String dStr = sdf.format(checkCal.getTime());
                        DayData day = daysMap.get(dStr);
                        if (day != null && (day.seconds >= 15 || day.tracks > 0)) {
                            streak++;
                            checkCal.add(Calendar.DAY_OF_YEAR, -1);
                        } else {
                            break;
                        }
                    }
                } catch (Exception e) {
                    // ignore
                }
                return streak;
            }
        }

        public List<SongItem> getTopSongsAllTime(int limit) {
            Map<String, SongItem> map = new HashMap<String, SongItem>();
            synchronized (lock) {
                for (DayData d : daysMap.values()) {
                    for (SongItem s : d.songs.values()) {
                        String songKey = (s.artist != null ? s.artist.trim() : "") + " - " + (s.title != null ? s.title.trim() : "");
                        SongItem agg = map.get(songKey);
                        if (agg == null) {
                            agg = new SongItem(s.title, s.artist, s.trackDurationSec);
                            agg.dialogId = s.dialogId;
                            agg.messageId = s.messageId;
                            agg.sourceId = s.sourceId;
                            map.put(songKey, agg);
                        }
                        if (agg.dialogId == 0L && s.dialogId != 0L) {
                            agg.dialogId = s.dialogId;
                            agg.messageId = s.messageId;
                        }
                        if (TextUtils.isEmpty(agg.sourceId) && !TextUtils.isEmpty(s.sourceId)) {
                            agg.sourceId = s.sourceId;
                        }
                        agg.playCount += s.playCount;
                        agg.listenTimeSec += s.listenTimeSec;
                        if (agg.trackDurationSec <= 0 && s.trackDurationSec > 0) {
                            agg.trackDurationSec = s.trackDurationSec;
                        }
                    }
                }
            }
            List<SongItem> list = new ArrayList<SongItem>();
            for (SongItem s : map.values()) {
                if (s.playCount > 0 || s.listenTimeSec >= 15) {
                    list.add(s);
                }
            }
            Collections.sort(list, new Comparator<SongItem>() { // from class: com.exteraplugins.music_stats.Main.StatsStore.SongSort
                @Override
                public int compare(SongItem a, SongItem b) {
                    int aCount = Math.max(a.playCount, a.listenTimeSec >= 20 ? 1 : 0);
                    int bCount = Math.max(b.playCount, b.listenTimeSec >= 20 ? 1 : 0);
                    if (bCount != aCount) {
                        return Integer.compare(bCount, aCount);
                    }
                    return Long.compare(b.listenTimeSec, a.listenTimeSec);
                }
            });
            if (limit > 0 && list.size() > limit) {
                return new ArrayList<SongItem>(list.subList(0, limit));
            }
            return list;
        }

        public List<ArtistItem> getTopArtistsForMonth(int year, int month, int limit) {
            String ym = String.format(Locale.US, "%04d-%02d", year, month + 1);
            Map<String, ArtistItem> map = new HashMap<String, ArtistItem>();
            synchronized (lock) {
                for (Map.Entry<String, DayData> entry : daysMap.entrySet()) {
                    if (!entry.getKey().startsWith(ym)) continue;
                    DayData d = entry.getValue();
                    for (SongItem s : d.songs.values()) {
                        String artist = s.artist != null ? s.artist.trim() : "";
                        if (TextUtils.isEmpty(artist)) {
                            continue;
                        }
                        ArtistItem item = map.get(artist);
                        if (item == null) {
                            item = new ArtistItem(artist);
                            map.put(artist, item);
                        }
                        item.totalSeconds += s.listenTimeSec;
                        item.totalTracks += s.playCount;
                        if (!TextUtils.isEmpty(s.title)) {
                            item.songsSet.add(s.title);
                        }
                    }
                }
            }
            for (ArtistItem a : map.values()) {
                a.songsCount = a.songsSet.size();
            }
            List<ArtistItem> list = new ArrayList<ArtistItem>();
            for (ArtistItem a : map.values()) {
                if (a.totalSeconds > 0 || a.totalTracks > 0) {
                    list.add(a);
                }
            }
            Collections.sort(list, new Comparator<ArtistItem>() { // from class: com.exteraplugins.music_stats.Main.StatsStore.MonthArtistSort
                @Override
                public int compare(ArtistItem a, ArtistItem b) {
                    if (b.totalTracks != a.totalTracks) {
                        return Integer.compare(b.totalTracks, a.totalTracks);
                    }
                    return Long.compare(b.totalSeconds, a.totalSeconds);
                }
            });
            if (limit > 0 && list.size() > limit) {
                return new ArrayList<ArtistItem>(list.subList(0, limit));
            }
            return list;
        }

        public List<ArtistItem> getTopArtists(int limit) {
            Map<String, ArtistItem> map = new HashMap<String, ArtistItem>();
            synchronized (lock) {
                for (DayData d : daysMap.values()) {
                    for (SongItem s : d.songs.values()) {
                        String artist = s.artist != null ? s.artist.trim() : "";
                        if (TextUtils.isEmpty(artist)) {
                            continue;
                        }
                        ArtistItem item = map.get(artist);
                        if (item == null) {
                            item = new ArtistItem(artist);
                            map.put(artist, item);
                        }
                        item.totalSeconds += s.listenTimeSec;
                        item.totalTracks += s.playCount;
                        if (!TextUtils.isEmpty(s.title)) {
                            item.songsSet.add(s.title);
                        }
                    }
                }
            }
            for (ArtistItem a : map.values()) {
                a.songsCount = a.songsSet.size();
            }
            List<ArtistItem> list = new ArrayList<ArtistItem>();
            for (ArtistItem a : map.values()) {
                if (a.totalSeconds > 0 || a.totalTracks > 0) {
                    list.add(a);
                }
            }
            Collections.sort(list, new Comparator<ArtistItem>() { // from class: com.exteraplugins.music_stats.Main.StatsStore.2
                @Override
                public int compare(ArtistItem a, ArtistItem b) {
                    if (b.totalTracks != a.totalTracks) {
                        return Integer.compare(b.totalTracks, a.totalTracks);
                    }
                    return Long.compare(b.totalSeconds, a.totalSeconds);
                }
            });
            if (limit > 0 && list.size() > limit) {
                return new ArrayList<ArtistItem>(list.subList(0, limit));
            }
            return list;
        }

        public boolean setTrackTelegramMessage(String dateStr, String title, String artist, long dialogId, int messageId) {
            if (TextUtils.isEmpty(title)) return false;
            if (!isCollectionsEnabled()) return false;
            synchronized (lock) {
                DayData day = getOrCreateDay(dateStr);
                String songKey = (artist != null ? artist.trim() : "") + " - " + title.trim();
                SongItem song = day.songs.get(songKey);
                if (song != null) {
                    if (song.dialogId != dialogId || song.messageId != messageId || TextUtils.isEmpty(song.trackUrl)) {
                        song.dialogId = dialogId;
                        song.messageId = messageId;
                        song.trackUrl = "tg:" + dialogId + ":" + messageId;
                        isDirty = true;
                    }
                    return true;
                }
            }
            return false;
        }

        public SongItem findSongWithTelegramMessage(String title, String artist) {
            String target = (artist != null ? artist.trim() : "") + " - " + (title != null ? title.trim() : "");
            synchronized (lock) {
                for (DayData d : daysMap.values()) {
                    if (d.songs == null) continue;
                    SongItem s = d.songs.get(target);
                    if (s != null && s.dialogId != 0L && s.messageId != 0) {
                        return s;
                    }
                }
            }
            return null;
        }

        public String findSongSourceId(String title, String artist) {
            String target = (artist != null ? artist.trim() : "") + " - " + (title != null ? title.trim() : "");
            synchronized (lock) {
                for (DayData d : daysMap.values()) {
                    if (d.songs == null) continue;
                    SongItem s = d.songs.get(target);
                    if (s != null && !TextUtils.isEmpty(s.sourceId)) {
                        return s.sourceId;
                    }
                }
            }
            return "";
        }

        public void updateSongLink(String title, String artist, String sourceId, String trackUrl, long dialogId, int messageId) {
            String t1 = (title != null ? title.trim() : "");
            String a1 = (artist != null ? artist.trim() : "");
            synchronized (lock) {
                for (DayData d : daysMap.values()) {
                    if (d.songs == null) continue;
                    for (SongItem s : d.songs.values()) {
                        if (s == null) continue;
                        boolean matchTitle = (s.title != null && s.title.trim().equalsIgnoreCase(t1));
                        boolean matchArtist = (TextUtils.isEmpty(a1) && TextUtils.isEmpty(s.artist))
                                || (s.artist != null && s.artist.trim().equalsIgnoreCase(a1));
                        if (matchTitle && matchArtist) {
                            s.sourceId = (sourceId != null ? sourceId : "");
                            s.trackUrl = (trackUrl != null ? trackUrl : "");
                            s.dialogId = dialogId;
                            s.messageId = messageId;
                            isDirty = true;
                        }
                    }
                }
            }
            saveToFileSync();
        }

        public void clearSongLink(String title, String artist) {
            updateSongLink(title, artist, "", "", 0L, 0);
            try {
                Context ctx = ApplicationLoader.applicationContext;
                if (ctx != null) {
                    File cacheDir = new File(ctx.getCacheDir(), "ym_tracks");
                    String safeName = ((artist != null ? artist : "") + "_" + (title != null ? title : "")).replaceAll("[^a-zA-Z0-9а-яА-ЯёЁ_\\-]", "_") + ".mp3";
                    File localFile = new File(cacheDir, safeName);
                    if (localFile.exists()) {
                        localFile.delete();
                    }
                }
            } catch (Throwable ignored) {}
        }

        public List<SongItem> getWeeklyFavorites(int limit) {
            if (!isCollectionsEnabled()) {
                return new ArrayList<SongItem>();
            }
            Map<String, SongItem> map = new HashMap<String, SongItem>();
            List<DayData> days = getDaysList(7);
            for (DayData d : days) {
                if (d.songs == null) continue;
                for (SongItem s : d.songs.values()) {
                    if (TextUtils.isEmpty(s.title)) {
                        continue;
                    }
                    String songKey = ((s.artist != null ? s.artist.trim() : "") + " - " + (s.title != null ? s.title.trim() : "")).toLowerCase(Locale.US);
                    SongItem agg = map.get(songKey);
                    if (agg == null) {
                        agg = new SongItem(s.title, s.artist, s.trackDurationSec);
                        agg.dialogId = s.dialogId;
                        agg.messageId = s.messageId;
                        agg.sourceId = s.sourceId;
                        agg.trackUrl = s.trackUrl;
                        map.put(songKey, agg);
                    }
                    agg.playCount += s.playCount;
                    agg.listenTimeSec += s.listenTimeSec;
                    if (agg.trackDurationSec <= 0 && s.trackDurationSec > 0) {
                        agg.trackDurationSec = s.trackDurationSec;
                    }
                    if (agg.dialogId == 0L && s.dialogId != 0L) {
                        agg.dialogId = s.dialogId;
                        agg.messageId = s.messageId;
                    }
                    if (TextUtils.isEmpty(agg.sourceId) && !TextUtils.isEmpty(s.sourceId)) {
                        agg.sourceId = s.sourceId;
                    }
                    if (TextUtils.isEmpty(agg.trackUrl) && !TextUtils.isEmpty(s.trackUrl)) {
                        agg.trackUrl = s.trackUrl;
                    }
                }
            }
            List<SongItem> list = new ArrayList<SongItem>();
            for (SongItem s : map.values()) {
                if (s.playCount >= 2 || s.listenTimeSec >= 240) {
                    list.add(s);
                }
            }
            Collections.sort(list, new Comparator<SongItem>() {
                @Override
                public int compare(SongItem a, SongItem b) {
                    int p1 = Math.max(a.playCount, a.listenTimeSec >= 20 ? 1 : 0);
                    int p2 = Math.max(b.playCount, b.listenTimeSec >= 20 ? 1 : 0);
                    if (p2 != p1) {
                        return Integer.compare(p2, p1);
                    }
                    return Long.compare(b.listenTimeSec, a.listenTimeSec);
                }
            });
            if (limit > 0 && list.size() > limit) {
                return new ArrayList<SongItem>(list.subList(0, limit));
            }
            return list;
        }

        public List<SongItem> getPastFavorites(int limit) {
            if (!isCollectionsEnabled()) {
                return new ArrayList<SongItem>();
            }
            Set<String> recentKeys = new HashSet<String>();
            List<DayData> recentDays = getDaysList(7);
            for (DayData d : recentDays) {
                if (d.songs == null) continue;
                for (SongItem s : d.songs.values()) {
                    if (s.playCount > 0 || s.listenTimeSec >= 15) {
                        String key = (s.artist != null ? s.artist.trim() : "") + " - " + (s.title != null ? s.title.trim() : "");
                        recentKeys.add(key.toLowerCase(Locale.US));
                    }
                }
            }

            Calendar cal = Calendar.getInstance();
            cal.add(Calendar.DAY_OF_YEAR, -7);
            SimpleDateFormat sdf = new SimpleDateFormat("yyyy-MM-dd", Locale.US);
            String cutoffDate = sdf.format(cal.getTime());

            Map<String, SongItem> pastMap = new HashMap<String, SongItem>();
            synchronized (lock) {
                for (Map.Entry<String, DayData> entry : daysMap.entrySet()) {
                    String dStr = entry.getKey();
                    if (dStr.compareTo(cutoffDate) >= 0) continue;
                    DayData d = entry.getValue();
                    if (d.songs == null) continue;
                    for (SongItem s : d.songs.values()) {
                        if (TextUtils.isEmpty(s.title)) {
                            continue;
                        }
                        String songKey = (s.artist != null ? s.artist.trim() : "") + " - " + (s.title != null ? s.title.trim() : "");
                        if (recentKeys.contains(songKey.toLowerCase(Locale.US))) {
                            continue;
                        }
                        SongItem agg = pastMap.get(songKey);
                        if (agg == null) {
                            agg = new SongItem(s.title, s.artist, s.trackDurationSec);
                            agg.dialogId = s.dialogId;
                            agg.messageId = s.messageId;
                            agg.sourceId = s.sourceId;
                            agg.trackUrl = s.trackUrl;
                            pastMap.put(songKey, agg);
                        }
                        agg.playCount += s.playCount;
                        agg.listenTimeSec += s.listenTimeSec;
                        if (agg.trackDurationSec <= 0 && s.trackDurationSec > 0) {
                            agg.trackDurationSec = s.trackDurationSec;
                        }
                        if (agg.dialogId == 0L && s.dialogId != 0L) {
                            agg.dialogId = s.dialogId;
                            agg.messageId = s.messageId;
                        }
                        if (TextUtils.isEmpty(agg.sourceId) && !TextUtils.isEmpty(s.sourceId)) {
                            agg.sourceId = s.sourceId;
                        }
                        if (TextUtils.isEmpty(agg.trackUrl) && !TextUtils.isEmpty(s.trackUrl)) {
                            agg.trackUrl = s.trackUrl;
                        }
                    }
                }
            }

            List<SongItem> list = new ArrayList<SongItem>();
            for (SongItem s : pastMap.values()) {
                if (s.playCount >= 2 || s.listenTimeSec >= 180) {
                    list.add(s);
                }
            }

            Collections.sort(list, new Comparator<SongItem>() {
                @Override
                public int compare(SongItem a, SongItem b) {
                    int p1 = Math.max(a.playCount, a.listenTimeSec >= 20 ? 1 : 0);
                    int p2 = Math.max(b.playCount, b.listenTimeSec >= 20 ? 1 : 0);
                    if (p2 != p1) {
                        return Integer.compare(p2, p1);
                    }
                    return Long.compare(b.listenTimeSec, a.listenTimeSec);
                }
            });
            if (limit > 0 && list.size() > limit) {
                return new ArrayList<SongItem>(list.subList(0, limit));
            }
            return list;
        }

        public List<DayData> getDaysList(int countBack) {
            List<DayData> list = new ArrayList<DayData>();
            Calendar cal = Calendar.getInstance();
            SimpleDateFormat sdf = new SimpleDateFormat("yyyy-MM-dd", Locale.US);
            synchronized (lock) {
                for (int i = countBack - 1; i >= 0; i--) {
                    Calendar c = (Calendar) cal.clone();
                    c.add(Calendar.DAY_OF_YEAR, -i);
                    String dStr = sdf.format(c.getTime());
                    DayData d = daysMap.get(dStr);
                    if (d != null) {
                        list.add(d.copy());
                    } else {
                        list.add(new DayData(dStr));
                    }
                }
            }
            return list;
        }

        public List<MonthData> getYearMonthsList() {
            List<MonthData> list = new ArrayList<MonthData>();
            Calendar cal = Calendar.getInstance();
            int currentYear = cal.get(Calendar.YEAR);

            synchronized (lock) {
                for (int m = 0; m < 12; m++) {
                    String ym = String.format(Locale.US, "%04d-%02d", currentYear, m + 1);
                    MonthData md = new MonthData(currentYear, m);
                    for (Map.Entry<String, DayData> entry : daysMap.entrySet()) {
                        if (entry.getKey().startsWith(ym)) {
                            md.seconds += entry.getValue().seconds;
                            md.tracks += entry.getValue().tracks;
                        }
                    }
                    list.add(md);
                }
            }
            return list;
        }

        public String getSummaryText() {
            String today = getTodayDateStr();
            DayData td = getDayData(today);
            boolean isRu = isRussian();
            String timeStr = formatDuration(td.seconds, isRu);
            String tracksStr = td.tracks + (isRu ? " тр." : " tr.");
            String recStr = maxDayTracks > 0 ? (maxDayTracks + (isRu ? " тр." : " tr.")) : "-";
            if (isRu) {
                return "Сегодня: " + timeStr + " • " + tracksStr + " | Рекорд: " + recStr;
            } else {
                return "Today: " + timeStr + " • " + tracksStr + " | Record: " + recStr;
            }
        }

        public String toJson() {
            try {
                JSONObject root = new JSONObject();
                synchronized (lock) {
                    root.put("total_seconds", totalSeconds);
                    root.put("total_tracks", totalTracks);
                    root.put("max_day_tracks", maxDayTracks);
                    root.put("max_day_tracks_date", maxDayTracksDate);
                    root.put("max_day_seconds", maxDaySeconds);
                    root.put("max_day_seconds_date", maxDaySecondsDate);

                    JSONObject daysObj = new JSONObject();
                    for (Map.Entry<String, DayData> entry : daysMap.entrySet()) {
                        JSONObject dObj = new JSONObject();
                        DayData d = entry.getValue();
                        dObj.put("seconds", d.seconds);
                        dObj.put("tracks", d.tracks);

                        JSONArray songsArr = new JSONArray();
                        for (SongItem s : d.songs.values()) {
                            JSONObject sObj = new JSONObject();
                            sObj.put("title", s.title);
                            sObj.put("artist", s.artist);
                            sObj.put("count", s.playCount);
                            sObj.put("listen_time", s.listenTimeSec);
                            sObj.put("duration", s.listenTimeSec);
                            sObj.put("track_duration", s.trackDurationSec);
                            if (s.dialogId != 0L) sObj.put("dialog_id", s.dialogId);
                            if (s.messageId != 0) sObj.put("message_id", s.messageId);
                            if (!TextUtils.isEmpty(s.sourceId)) sObj.put("source_id", s.sourceId);
                            if (!TextUtils.isEmpty(s.trackUrl)) sObj.put("track_url", s.trackUrl);
                            songsArr.put(sObj);
                        }
                        dObj.put("songs", songsArr);
                        daysObj.put(entry.getKey(), dObj);
                    }
                    root.put("days", daysObj);

                    JSONArray syncedArr = new JSONArray();
                    for (String pid : syncedPlayIds) {
                        syncedArr.put(pid);
                    }
                    root.put("synced_play_ids", syncedArr);
                }
                return root.toString();
            } catch (Throwable t) {
                FileLog.e(t);
                return "{}";
            }
        }

        public boolean importFromJson(String json) {
            if (TextUtils.isEmpty(json)) return false;
            try {
                JSONObject root = new JSONObject(json);
                synchronized (lock) {
                    long impTotSec = root.optLong("total_seconds", 0);
                    int impTotTrk = root.optInt("total_tracks", 0);
                    int impMaxTrk = root.optInt("max_day_tracks", 0);
                    String impMaxTrkDate = root.optString("max_day_tracks_date", "");
                    long impMaxSec = root.optLong("max_day_seconds", 0);
                    String impMaxSecDate = root.optString("max_day_seconds_date", "");

                    JSONObject daysObj = root.optJSONObject("days");
                    if (daysObj != null) {
                        Iterator<String> keys = daysObj.keys();
                        while (keys.hasNext()) {
                            String k = keys.next();
                            JSONObject dObj = daysObj.getJSONObject(k);
                            DayData d = daysMap.get(k);
                            if (d == null) {
                                d = new DayData(k);
                                daysMap.put(k, d);
                            }
                            long dSec = dObj.optLong("seconds", 0);
                            int dTrk = dObj.optInt("tracks", 0);
                            if (dSec > d.seconds) d.seconds = dSec;
                            if (dTrk > d.tracks) d.tracks = dTrk;

                            JSONArray songsArr = dObj.optJSONArray("songs");
                            if (songsArr != null) {
                                for (int i = 0; i < songsArr.length(); i++) {
                                    JSONObject sObj = songsArr.getJSONObject(i);
                                    String title = sObj.optString("title", "");
                                    String artist = sObj.optString("artist", "");
                                    long dur = sObj.optLong("track_duration", 0);
                                    String songKey = (artist != null ? artist.trim() : "") + " - " + (title != null ? title.trim() : "");
                                    SongItem s = d.songs.get(songKey);
                                    if (s == null) {
                                        s = new SongItem(title, artist, dur);
                                        d.songs.put(songKey, s);
                                    }
                                    int count = sObj.optInt("count", 0);
                                    long lTime = sObj.optLong("listen_time", sObj.optLong("duration", 0));
                                    if (count > s.playCount) s.playCount = count;
                                    if (lTime > s.listenTimeSec) s.listenTimeSec = lTime;
                                    long did = sObj.optLong("dialog_id", 0L);
                                    int mid = sObj.optInt("message_id", 0);
                                    if (did != 0L) s.dialogId = did;
                                    if (mid != 0) s.messageId = mid;
                                    String sid = sObj.optString("source_id", "");
                                    if (!TextUtils.isEmpty(sid)) s.sourceId = sid;
                                    String turl = sObj.optString("track_url", "");
                                    if (!TextUtils.isEmpty(turl)) s.trackUrl = turl;
                                }
                            }
                        }
                    }

                    long sumSec = 0;
                    int sumTrk = 0;
                    int maxTrk = 0;
                    String maxTrkDate = "";
                    long maxSec = 0;
                    String maxSecDate = "";

                    for (DayData d : daysMap.values()) {
                        sumSec += d.seconds;
                        sumTrk += d.tracks;
                        if (d.tracks > maxTrk) {
                            maxTrk = d.tracks;
                            maxTrkDate = d.date;
                        }
                        if (d.seconds > maxSec) {
                            maxSec = d.seconds;
                            maxSecDate = d.date;
                        }
                    }

                    totalSeconds = Math.max(sumSec, impTotSec);
                    totalTracks = Math.max(sumTrk, impTotTrk);
                    maxDayTracks = Math.max(maxTrk, impMaxTrk);
                    maxDayTracksDate = maxTrkDate.isEmpty() ? impMaxTrkDate : maxTrkDate;
                    maxDaySeconds = Math.max(maxSec, impMaxSec);
                    maxDaySecondsDate = maxSecDate.isEmpty() ? impMaxSecDate : maxSecDate;

                    isDirty = true;
                }
                saveToFileSync();
                return true;
            } catch (Throwable t) {
                FileLog.e(t);
                return false;
            }
        }

        public TrackStats getTrackStats(String title, String artist, long durationSec) {
            TrackStats stats = new TrackStats();
            stats.title = title != null ? title.trim() : "";
            stats.artist = artist != null ? artist.trim() : "";
            stats.trackDurationSec = durationSec;

            String searchKey = stats.artist + " - " + stats.title;

            synchronized (lock) {
                List<String> sortedDates = new ArrayList<String>(daysMap.keySet());
                Collections.sort(sortedDates);

                for (String dStr : sortedDates) {
                    DayData d = daysMap.get(dStr);
                    if (d == null) continue;
                    SongItem s = d.songs.get(searchKey);
                    if (s == null) {
                        for (SongItem item : d.songs.values()) {
                            if (item.title.equalsIgnoreCase(stats.title) && item.artist.equalsIgnoreCase(stats.artist)) {
                                s = item;
                                break;
                            }
                        }
                    }
                    if (s != null && (s.playCount > 0 || s.listenTimeSec > 0)) {
                        stats.totalPlayCount += s.playCount;
                        stats.totalListenTimeSec += s.listenTimeSec;
                        if (stats.trackDurationSec <= 0 && s.trackDurationSec > 0) {
                            stats.trackDurationSec = s.trackDurationSec;
                        }
                        if (stats.firstPlayedDate == null) {
                            stats.firstPlayedDate = dStr;
                        }
                        stats.lastPlayedDate = dStr;

                        if (s.playCount > stats.maxDayPlays) {
                            stats.maxDayPlays = s.playCount;
                            stats.maxDayPlaysDate = dStr;
                        }
                    }
                }
            }

            stats.completionPercent = calculateCompletionPercent(stats.totalListenTimeSec, stats.totalPlayCount, stats.trackDurationSec);
            return stats;
        }

        public void reset() {
            synchronized (lock) {
                totalSeconds = 0;
                totalTracks = 0;
                maxDayTracks = 0;
                maxDayTracksDate = "";
                maxDaySeconds = 0;
                maxDaySecondsDate = "";
                daysMap.clear();
                syncedPlayIds.clear();
                isDirty = true;
            }
            if (context != null) {
                try {
                    File file = new File(context.getFilesDir(), fileName);
                    if (file.exists()) {
                        file.delete();
                    }
                } catch (Throwable ignored) {}
            }
        }

        public void saveToFileAsync() {
            if (context == null) return;
            try {
                SAVE_EXECUTOR.execute(new Runnable() { // from class: com.exteraplugins.music_stats.Main.StatsStore.1
                    @Override
                    public void run() {
                        saveToFileSync();
                    }
                });
            } catch (Throwable t) {
                FileLog.e(t);
            }
        }

        public void saveToFileSync() {
            if (context == null) return;
            synchronized (writeLock) {
                String json;
                synchronized (lock) {
                    if (!isDirty) return;
                    json = toJson();
                    isDirty = false;
                }
                File file = new File(context.getFilesDir(), fileName);
                File tmp = new File(context.getFilesDir(), fileName + ".tmp");
                FileOutputStream fos = null;
                try {
                    fos = new FileOutputStream(tmp);
                    fos.write(json.getBytes(StandardCharsets.UTF_8));
                    fos.flush();
                    try { fos.getFD().sync(); } catch (Throwable ignored) {}
                    fos.close();
                    fos = null;
                    if (!tmp.renameTo(file)) {
                        if (file.exists()) {
                            file.delete();
                        }
                        if (!tmp.renameTo(file)) {
                            fos = new FileOutputStream(file);
                            fos.write(json.getBytes(StandardCharsets.UTF_8));
                            fos.flush();
                            fos.close();
                            fos = null;
                            tmp.delete();
                        }
                    }
                } catch (Throwable t) {
                    synchronized (lock) {
                        isDirty = true;
                    }
                    try { if (tmp.exists()) tmp.delete(); } catch (Throwable ignored) {}
                    FileLog.e(t);
                } finally {
                    if (fos != null) {
                        try { fos.close(); } catch (Throwable ignored) {}
                    }
                }
            }
        }

        private void loadFromFile() {
            if (context == null) return;
            FileInputStream fis = null;
            try {
                File file = new File(context.getFilesDir(), fileName);
                if (!file.exists()) {
                    if (accountKey != 0L) {
                        File legacy = new File(context.getFilesDir(), "music_stats_data.json");
                        if (legacy.exists()) {
                            file = legacy;
                        } else {
                            return;
                        }
                    } else {
                        return;
                    }
                }
                fis = new FileInputStream(file);
                ByteArrayOutputStream baos = new ByteArrayOutputStream((int) Math.max(256L, file.length()));
                byte[] buf = new byte[8192];
                int n;
                while ((n = fis.read(buf)) != -1) {
                    baos.write(buf, 0, n);
                }
                fis.close();
                fis = null;
                String json = new String(baos.toByteArray(), StandardCharsets.UTF_8);
                JSONObject root = new JSONObject(json);

                synchronized (lock) {
                    totalSeconds = root.optLong("total_seconds", 0);
                    totalTracks = root.optInt("total_tracks", 0);
                    maxDayTracks = root.optInt("max_day_tracks", 0);
                    maxDayTracksDate = root.optString("max_day_tracks_date", "");
                    maxDaySeconds = root.optLong("max_day_seconds", 0);
                    maxDaySecondsDate = root.optString("max_day_seconds_date", "");

                    daysMap.clear();
                    syncedPlayIds.clear();
                    JSONArray syncedArr = root.optJSONArray("synced_play_ids");
                    if (syncedArr != null) {
                        for (int i = 0; i < syncedArr.length(); i++) {
                            String pid = syncedArr.optString(i);
                            if (!TextUtils.isEmpty(pid)) {
                                syncedPlayIds.add(pid);
                            }
                        }
                    }
                    JSONObject daysObj = root.optJSONObject("days");
                    if (daysObj != null) {
                        Iterator<String> keys = daysObj.keys();
                        while (keys.hasNext()) {
                            String k = keys.next();
                            JSONObject dObj = daysObj.getJSONObject(k);
                            DayData d = new DayData(k);
                            d.seconds = dObj.optLong("seconds", 0);
                            d.tracks = dObj.optInt("tracks", 0);

                            JSONArray songsArr = dObj.optJSONArray("songs");
                            if (songsArr != null) {
                                for (int i = 0; i < songsArr.length(); i++) {
                                    JSONObject sObj = songsArr.getJSONObject(i);
                                    SongItem s = new SongItem(
                                            sObj.optString("title", ""),
                                            sObj.optString("artist", ""),
                                            sObj.optLong("track_duration", 0)
                                    );
                                    s.playCount = sObj.optInt("count", 0);
                                    s.listenTimeSec = sObj.optLong("listen_time", sObj.optLong("duration", 0));
                                    s.dialogId = sObj.optLong("dialog_id", 0L);
                                    s.messageId = sObj.optInt("message_id", 0);
                                    s.sourceId = sObj.optString("source_id", "");
                                    s.trackUrl = sObj.optString("track_url", "");
                                    String songKey = (s.artist != null ? s.artist.trim() : "") + " - " + (s.title != null ? s.title.trim() : "");
                                    d.songs.put(songKey, s);
                                }
                            }
                            daysMap.put(k, d);
                        }
                    }
                    isDirty = false;
                }
            } catch (Throwable t) {
                FileLog.e(t);
            } finally {
                if (fis != null) {
                    try { fis.close(); } catch (Throwable ignored) {}
                }
            }
        }
    }

    public static class DayData {
        public String date;
        public long seconds = 0;
        public int tracks = 0;
        public Map<String, SongItem> songs = new HashMap<String, SongItem>();

        public DayData(String date) {
            this.date = date;
        }

        public DayData copy() {
            DayData c = new DayData(this.date);
            c.seconds = this.seconds;
            c.tracks = this.tracks;
            for (Map.Entry<String, SongItem> e : this.songs.entrySet()) {
                c.songs.put(e.getKey(), e.getValue().copy());
            }
            return c;
        }

        public List<SongItem> getTopSongs(int limit) {
            List<SongItem> list = new ArrayList<SongItem>();
            for (SongItem s : songs.values()) {
                if (s.playCount > 0 || s.listenTimeSec >= 15) {
                    list.add(s);
                }
            }
            Collections.sort(list, new Comparator<SongItem>() { // from class: com.exteraplugins.music_stats.Main.DayData.1
                @Override
                public int compare(SongItem a, SongItem b) {
                    int aCount = Math.max(a.playCount, a.listenTimeSec >= 20 ? 1 : 0);
                    int bCount = Math.max(b.playCount, b.listenTimeSec >= 20 ? 1 : 0);
                    if (bCount != aCount) {
                        return Integer.compare(bCount, aCount);
                    }
                    return Long.compare(b.listenTimeSec, a.listenTimeSec);
                }
            });
            if (limit > 0 && list.size() > limit) {
                return new ArrayList<SongItem>(list.subList(0, limit));
            }
            return list;
        }
    }

    public static class SongItem {
        public String title;
        public String artist;
        public int playCount = 0;
        public long listenTimeSec = 0;
        public long trackDurationSec = 0;
        public long dialogId = 0L;
        public int messageId = 0;
        public String sourceId = "";
        public String trackUrl = "";

        public SongItem(String title, String artist, long durationSec) {
            this.title = title != null ? title : "";
            this.artist = artist != null ? artist : "";
            this.trackDurationSec = durationSec;
            this.listenTimeSec = 0;
            this.playCount = 0;
            this.dialogId = 0L;
            this.messageId = 0;
            this.sourceId = "";
            this.trackUrl = "";
        }

        public boolean hasPlayableLink() {
            if (dialogId != 0L && messageId != 0) return true;
            if (!TextUtils.isEmpty(trackUrl)) return true;
            if (!TextUtils.isEmpty(sourceId) && sourceId.matches("^\\d+$")) return true;
            return false;
        }

        public SongItem copy() {
            SongItem c = new SongItem(this.title, this.artist, this.trackDurationSec);
            c.playCount = this.playCount;
            c.listenTimeSec = this.listenTimeSec;
            c.dialogId = this.dialogId;
            c.messageId = this.messageId;
            c.sourceId = this.sourceId;
            c.trackUrl = this.trackUrl;
            return c;
        }
    }

    public static class MonthData {
        public int year;
        public int month; // 0-11
        public long seconds = 0;
        public int tracks = 0;

        public MonthData(int year, int month) {
            this.year = year;
            this.month = month;
        }
    }

    public static class TrackStats {
        public String title = "";
        public String artist = "";
        public long trackDurationSec = 0;
        public int totalPlayCount = 0;
        public long totalListenTimeSec = 0;
        public String firstPlayedDate = null;
        public String lastPlayedDate = null;
        public int maxDayPlays = 0;
        public String maxDayPlaysDate = null;
        public int completionPercent = 0;
    }

    public static class ArtistItem {
        public String artist;
        public long totalSeconds = 0;
        public int totalTracks = 0;
        public int songsCount = 0;
        public final HashSet<String> songsSet = new HashSet<String>();

        public ArtistItem(String artist) {
            this.artist = artist != null ? artist : "";
        }
    }

    // =========================================================================
    // StatsTracker - Tracks real-time music playback and records listening
    // =========================================================================
    public static class StatsTracker {
        private long currentAccountKey = 0L;
        private static final StatsTracker INSTANCE = new StatsTracker();
        private static final long COUNT_TRACK_THRESHOLD_MS = 20000L; // 20 sec to count track play

        private final Handler handler = new Handler(Looper.getMainLooper());
        private boolean isPlaying = false;
        private long lastCommitRealtime = 0;
        private long currentTrackElapsedMs = 0;
        private boolean currentTrackCounted = false;
        private long accumulatedListeningMs = 0;

        private String currentKey = "";
        private String currentTitle = "";
        private String currentArtist = "";
        private long currentDurationSec = 0;
        private long currentDialogId = 0L;
        private int currentMessageId = 0;
        private boolean currentMsgLinked = false;

        private final Runnable tickRunnable = new Runnable() { // from class: com.exteraplugins.music_stats.Main.StatsTracker.1
            @Override
            public void run() {
                if (!isPlaying) return;
                flushActiveTimeToStore();
                handler.postDelayed(this, 5000L);
            }
        };

        public static StatsTracker getInstance() {
            return INSTANCE;
        }

        public synchronized void onStartProgressTimer(MessageObject mo) {
            if (!StatsStore.getInstance().isEnabled()) {
                stopCurrentSession();
                return;
            }
            if (mo == null || !mo.isMusic()) {
                stopCurrentSession();
                return;
            }

            String title = mo.getMusicTitle();
            String artist = mo.getMusicAuthor();
            if (TextUtils.isEmpty(title)) {
                if (mo.getDocument() != null) {
                    title = FileLoader.getDocumentFileName(mo.getDocument());
                }
                if (TextUtils.isEmpty(title)) {
                    title = isRussian() ? "Без названия" : "Unknown Track";
                }
            }
            if (TextUtils.isEmpty(artist)) {
                artist = isRussian() ? "Неизвестный исполнитель" : "Unknown Artist";
            }

            String trackKey = artist.trim() + " - " + title.trim();
            long now = SystemClock.elapsedRealtime();

            if (isPlaying && trackKey.equals(currentKey)) {
                // Same track continuing
                long delta = now - lastCommitRealtime;
                if (delta > 0) {
                    addTimeDelta(delta);
                }
                lastCommitRealtime = now;
                return;
            }

            // Switching or starting a new track
            if (isPlaying) {
                flushActiveTimeToStore();
                if (accumulatedListeningMs >= 500L) {
                    String todayStr = getTodayDateStr();
                    StatsStore.getInstance(currentAccountKey).addListeningTime(todayStr, 1L, currentTitle, currentArtist, currentDurationSec);
                    ensureCurrentTrackLinked(todayStr);
                }
                accumulatedListeningMs = 0;
            }

            isPlaying = true;
            lastCommitRealtime = now;
            currentTrackElapsedMs = 0;
            currentTrackCounted = false;
            currentKey = trackKey;
            currentTitle = title;
            currentArtist = artist;
            currentDurationSec = (long) mo.getDuration();
            currentAccountKey = getAccountKeyFor(mo.currentAccount);
            currentDialogId = mo.getDialogId();
            currentMessageId = mo.getId();
            currentMsgLinked = false;
            if (currentDialogId != 0L && currentMessageId != 0) {
                currentMsgLinked = StatsStore.getInstance(currentAccountKey).setTrackTelegramMessage(getTodayDateStr(), title, artist, currentDialogId, currentMessageId);
            }

            handler.removeCallbacks(tickRunnable);
            handler.postDelayed(tickRunnable, 5000L);
        }

        public synchronized void onStopProgressTimer() {
            if (!isPlaying) return;
            flushActiveTimeToStore();
            if (accumulatedListeningMs >= 500L) {
                String today = getTodayDateStr();
                StatsStore.getInstance(currentAccountKey).addListeningTime(today, 1L, currentTitle, currentArtist, currentDurationSec);
                ensureCurrentTrackLinked(today);
            }
            accumulatedListeningMs = 0;
            isPlaying = false;
            handler.removeCallbacks(tickRunnable);
            try {
                StatsStore store = StatsStore.getInstance(currentAccountKey);
                if (store.isDirty()) {
                    store.saveToFileAsync();
                }
            } catch (Throwable ignored) {}
            checkStreakMilestoneNotification();
        }

        public synchronized void stopCurrentSession() {
            if (isPlaying) {
                flushActiveTimeToStore();
                if (accumulatedListeningMs >= 500L) {
                    String today = getTodayDateStr();
                    StatsStore.getInstance(currentAccountKey).addListeningTime(today, 1L, currentTitle, currentArtist, currentDurationSec);
                    ensureCurrentTrackLinked(today);
                }
                accumulatedListeningMs = 0;
                isPlaying = false;
            }
            try {
                StatsStore store = StatsStore.getInstance(currentAccountKey);
                if (store.isDirty()) {
                    store.saveToFileAsync();
                }
            } catch (Throwable ignored) {}
            handler.removeCallbacks(tickRunnable);
            currentKey = "";
            currentTitle = "";
            currentArtist = "";
            currentDialogId = 0L;
            currentMessageId = 0;
            currentMsgLinked = false;
        }

        public synchronized void flushActiveTimeToStore() {
            if (!isPlaying) return;
            long now = SystemClock.elapsedRealtime();
            long delta = now - lastCommitRealtime;
            if (delta > 0) {
                addTimeDelta(delta);
                lastCommitRealtime = now;
            }
        }

        private float getCurrentPlaybackSpeed() {
            try {
                float speed = MediaController.getInstance().getPlaybackSpeed(true);
                if (speed >= 0.1f && speed <= 5.0f && !Float.isNaN(speed)) {
                    return speed;
                }
            } catch (Throwable ignored) {
            }
            return 1.0f;
        }

        private void addTimeDelta(long deltaMs) {
            float speed = getCurrentPlaybackSpeed();
            long effectiveDelta = (long) (deltaMs * speed);
            if (effectiveDelta <= 0 && deltaMs > 0 && speed > 0.05f) {
                effectiveDelta = deltaMs;
            }
            accumulatedListeningMs += effectiveDelta;
            long deltaSec = accumulatedListeningMs / 1000L;
            if (deltaSec > 0) {
                accumulatedListeningMs -= deltaSec * 1000L;
                String today = getTodayDateStr();
                StatsStore.getInstance(currentAccountKey).addListeningTime(today, deltaSec, currentTitle, currentArtist, currentDurationSec);
                ensureCurrentTrackLinked(today);
            }

            currentTrackElapsedMs += effectiveDelta;
            long threshold = COUNT_TRACK_THRESHOLD_MS;
            if (currentDurationSec > 0 && currentDurationSec < 30) {
                threshold = (long) (currentDurationSec * 1000 * 0.5);
            }

            if (currentTrackElapsedMs >= threshold && !currentTrackCounted) {
                currentTrackCounted = true;
                String today = getTodayDateStr();
                StatsStore.getInstance(currentAccountKey).recordTrackPlayed(today, currentTitle, currentArtist, currentDurationSec);
                ensureCurrentTrackLinked(today);
                checkStreakMilestoneNotification();
            }
        }

        private void ensureCurrentTrackLinked(String dateStr) {
            if (!currentMsgLinked && currentDialogId != 0L && currentMessageId != 0 && !TextUtils.isEmpty(currentTitle)) {
                currentMsgLinked = StatsStore.getInstance(currentAccountKey).setTrackTelegramMessage(dateStr, currentTitle, currentArtist, currentDialogId, currentMessageId);
            }
        }

        public synchronized boolean isCurrentlyPlayingMusic() {
            return isPlaying && (SystemClock.elapsedRealtime() - lastCommitRealtime < 3500);
        }

        public synchronized boolean isPlaying() {
            return isPlaying;
        }

        public synchronized String getCurrentTitle() {
            return currentTitle;
        }

        public synchronized String getCurrentArtist() {
            return currentArtist;
        }

        public synchronized String getCurrentPlayingTrackDesc() {
            if (!isPlaying || TextUtils.isEmpty(currentTitle)) return "";
            return currentArtist + " — " + currentTitle;
        }
    }

    // =========================================================================
    public static boolean isCurrentlyPlayingSong(String artist, String title) {
        if (TextUtils.isEmpty(title)) return false;
        try {
            MessageObject mo = MediaController.getInstance().getPlayingMessageObject();
            if (mo != null) {
                String moTitle = mo.getMusicTitle();
                String moArtist = mo.getMusicAuthor();
                if (moTitle != null && moTitle.trim().equalsIgnoreCase(title.trim())) {
                    if (TextUtils.isEmpty(artist) || TextUtils.isEmpty(moArtist) || moArtist.trim().equalsIgnoreCase(artist.trim())) {
                        return true;
                    }
                }
            }
        } catch (Throwable ignored) {}
        StatsTracker tr = StatsTracker.getInstance();
        if (tr != null && (tr.isCurrentlyPlayingMusic() || tr.isPlaying())) {
            String curTitle = tr.getCurrentTitle();
            String curArtist = tr.getCurrentArtist();
            if (curTitle != null && curTitle.trim().equalsIgnoreCase(title.trim())) {
                if (TextUtils.isEmpty(artist) || TextUtils.isEmpty(curArtist) || curArtist.trim().equalsIgnoreCase(artist.trim())) {
                    return true;
                }
            }
        }
        return false;
    }

    public static boolean isCurrentlyPlayingArtist(String artist) {
        if (TextUtils.isEmpty(artist)) return false;
        try {
            MessageObject mo = MediaController.getInstance().getPlayingMessageObject();
            if (mo != null) {
                String moArtist = mo.getMusicAuthor();
                if (moArtist != null && moArtist.trim().equalsIgnoreCase(artist.trim())) {
                    return true;
                }
            }
        } catch (Throwable ignored) {}
        StatsTracker tr = StatsTracker.getInstance();
        if (tr != null && (tr.isCurrentlyPlayingMusic() || tr.isPlaying())) {
            String curArtist = tr.getCurrentArtist();
            if (curArtist != null && curArtist.trim().equalsIgnoreCase(artist.trim())) {
                return true;
            }
        }
        return false;
    }

    public static String formatSongsCount(int count, boolean isRu) {
        if (!isRu) {
            return count + (count == 1 ? " song" : " songs");
        }
        int rem100 = count % 100;
        int rem10 = count % 10;
        if (rem100 >= 11 && rem100 <= 19) {
            return count + " песен";
        }
        if (rem10 == 1) {
            return count + " песня";
        }
        if (rem10 >= 2 && rem10 <= 4) {
            return count + " песни";
        }
        return count + " песен";
    }

    public static boolean saveBitmapToGallery(Context context, Bitmap bitmap, String baseName) {
        if (context == null || bitmap == null) return false;
        try {
            String fileName = baseName + "_" + System.currentTimeMillis() + ".png";
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
                ContentValues values = new ContentValues();
                values.put(MediaStore.Images.Media.DISPLAY_NAME, fileName);
                values.put(MediaStore.Images.Media.MIME_TYPE, "image/png");
                values.put(MediaStore.Images.Media.RELATIVE_PATH, Environment.DIRECTORY_PICTURES + "/MusicStats");
                values.put(MediaStore.Images.Media.IS_PENDING, 1);

                Uri uri = context.getContentResolver().insert(MediaStore.Images.Media.EXTERNAL_CONTENT_URI, values);
                if (uri != null) {
                    OutputStream os = context.getContentResolver().openOutputStream(uri);
                    if (os != null) {
                        bitmap.compress(Bitmap.CompressFormat.PNG, 100, os);
                        os.flush();
                        os.close();
                    }
                    values.clear();
                    values.put(MediaStore.Images.Media.IS_PENDING, 0);
                    context.getContentResolver().update(uri, values, null, null);
                    return true;
                }
            }

            File picturesDir = Environment.getExternalStoragePublicDirectory(Environment.DIRECTORY_PICTURES);
            File statsDir = new File(picturesDir, "MusicStats");
            if (!statsDir.exists()) statsDir.mkdirs();
            File outFile = new File(statsDir, fileName);
            FileOutputStream fos = new FileOutputStream(outFile);
            bitmap.compress(Bitmap.CompressFormat.PNG, 100, fos);
            fos.flush();
            fos.close();
            AndroidUtilities.addMediaToGallery(outFile);
            return true;
        } catch (Throwable t) {
            FileLog.e(t);
            try {
                File fallbackFile = AndroidUtilities.generatePicturePath();
                FileOutputStream fos = new FileOutputStream(fallbackFile);
                bitmap.compress(Bitmap.CompressFormat.PNG, 100, fos);
                fos.flush();
                fos.close();
                AndroidUtilities.addMediaToGallery(fallbackFile);
                return true;
            } catch (Throwable t2) {
                FileLog.e(t2);
                return false;
            }
        }
    }

    public static void shareBitmap(Context context, Bitmap bitmap, String fileName, boolean isRu) {
        if (context == null || bitmap == null) return;
        try {
            Uri shareUri = AndroidUtilities.getBitmapShareUri(bitmap, fileName + ".png", Bitmap.CompressFormat.PNG);
            if (shareUri != null) {
                Intent intent = new Intent(Intent.ACTION_SEND);
                intent.setType("image/png");
                intent.putExtra(Intent.EXTRA_STREAM, shareUri);
                intent.putExtra(Intent.EXTRA_TEXT, isRu ? "Подсчитано с Max Music Stats\nhttps://t.me/MaxExteraPlugins/181" : "Counted with Max Music Stats\nhttps://t.me/MaxExteraPlugins/181");
                intent.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
                Intent chooser = Intent.createChooser(intent, isRu ? "Поделиться статистикой" : "Share Statistics");
                chooser.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
                context.startActivity(chooser);
            }
        } catch (Throwable t) {
            FileLog.e(t);
        }
    }

    public static String truncateText(String text, Paint paint, float maxWidth) {
        if (text == null) return "";
        if (paint.measureText(text) <= maxWidth) return text;
        String ellipsis = "…";
        float ellipsisWidth = paint.measureText(ellipsis);
        int len = text.length();
        while (len > 0 && paint.measureText(text.substring(0, len)) + ellipsisWidth > maxWidth) {
            len--;
        }
        return text.substring(0, len) + ellipsis;
    }

    // UI: MusicStatsActivity (BaseFragment)
    // =========================================================================
    // Material Design 3 (M3 / Material You) Semantic Color Tokens & Helpers
    // Supports Android 12+ Dynamic Color with tonal M3 fallback
    // =========================================================================
    public static class M3Palette {
        public final boolean dark;
        public final int surface;
        public final int surfaceContainerLow;
        public final int surfaceContainer;
        public final int surfaceContainerHigh;
        public final int surfaceContainerHighest;

        public final int primary;
        public final int onPrimary;
        public final int primaryContainer;
        public final int onPrimaryContainer;

        public final int secondaryContainer;
        public final int onSecondaryContainer;

        public final int onSurface;
        public final int onSurfaceVariant;
        public final int outline;
        public final int outlineVariant;

        // Harmonized semantic accents for music stats
        public final int streakFg;
        public final int streakBg;
        public final int playingFg;
        public final int playingBg;

        private static int getSysColor(Context ctx, String name, int fallback) {
            if (ctx != null && Build.VERSION.SDK_INT >= 31) {
                try {
                    int id = ctx.getResources().getIdentifier(name, "color", "android");
                    if (id != 0) {
                        return ctx.getColor(id);
                    }
                } catch (Throwable ignored) {}
            }
            return fallback;
        }

        private static int blend(int color1, int color2, float ratio) {
            float inv = 1.0f - ratio;
            int r = (int) (Color.red(color1) * inv + Color.red(color2) * ratio);
            int g = (int) (Color.green(color1) * inv + Color.green(color2) * ratio);
            int b = (int) (Color.blue(color1) * inv + Color.blue(color2) * ratio);
            return Color.rgb(Math.min(255, Math.max(0, r)), Math.min(255, Math.max(0, g)), Math.min(255, Math.max(0, b)));
        }

        public static M3Palette resolve(Context ctx) {
            Context c = ctx != null ? ctx : ApplicationLoader.applicationContext;
            boolean isDark = Theme.isCurrentThemeDark();
            return new M3Palette(c, isDark);
        }

        private M3Palette(Context ctx, boolean isDark) {
            this.dark = isDark;
            if (isDark) {
                int n900 = getSysColor(ctx, "system_neutral1_900", 0xFF191C20);
                int n800 = getSysColor(ctx, "system_neutral1_800", 0xFF2E3135);
                int n1000 = getSysColor(ctx, "system_neutral1_1000", 0xFF0C0E12);
                int n100 = getSysColor(ctx, "system_neutral1_100", 0xFFE2E2E9);
                int nv200 = getSysColor(ctx, "system_neutral2_200", 0xFFC4C6D0);
                int nv400 = getSysColor(ctx, "system_neutral2_400", 0xFF8E9099);
                int nv700 = getSysColor(ctx, "system_neutral2_700", 0xFF44474F);

                this.surface = blend(n900, n1000, 0.55f);
                this.surfaceContainerLow = blend(n900, n1000, 0.25f);
                this.surfaceContainer = n900;
                this.surfaceContainerHigh = blend(n900, n800, 0.45f);
                this.surfaceContainerHighest = blend(n900, n800, 0.85f);

                this.primary = getSysColor(ctx, "system_accent1_200", 0xFFB0C6FF);
                this.onPrimary = getSysColor(ctx, "system_accent1_800", 0xFF002D6E);
                this.primaryContainer = getSysColor(ctx, "system_accent1_700", 0xFF28437F);
                this.onPrimaryContainer = getSysColor(ctx, "system_accent1_100", 0xFFD9E2FF);

                this.secondaryContainer = getSysColor(ctx, "system_accent2_700", 0xFF3E4759);
                this.onSecondaryContainer = getSysColor(ctx, "system_accent2_100", 0xFFDAE2F9);

                this.onSurface = n100;
                this.onSurfaceVariant = nv200;
                this.outline = nv400;
                this.outlineVariant = nv700;

                this.streakFg = 0xFFFFB25E;
                this.streakBg = 0x2EFF9500;
                this.playingFg = 0xFF5EE0A0;
                this.playingBg = 0x2834D399;
            } else {
                int n10 = getSysColor(ctx, "system_neutral1_10", 0xFFFBFBFF);
                int n50 = getSysColor(ctx, "system_neutral1_50", 0xFFF0F1F8);
                int n100 = getSysColor(ctx, "system_neutral1_100", 0xFFE3E5EE);
                int n900 = getSysColor(ctx, "system_neutral1_900", 0xFF1A1B20);
                int nv700 = getSysColor(ctx, "system_neutral2_700", 0xFF45464F);
                int nv500 = getSysColor(ctx, "system_neutral2_500", 0xFF757780);
                int nv200 = getSysColor(ctx, "system_neutral2_200", 0xFFC5C6D0);

                this.surface = blend(n10, n50, 0.25f);
                this.surfaceContainerLow = blend(n10, n50, 0.55f);
                this.surfaceContainer = n50;
                this.surfaceContainerHigh = blend(n50, n100, 0.50f);
                this.surfaceContainerHighest = n100;

                this.primary = getSysColor(ctx, "system_accent1_600", 0xFF3E5AA9);
                this.onPrimary = 0xFFFFFFFF;
                this.primaryContainer = getSysColor(ctx, "system_accent1_100", 0xFFD9E2FF);
                this.onPrimaryContainer = getSysColor(ctx, "system_accent1_900", 0xFF001945);

                this.secondaryContainer = getSysColor(ctx, "system_accent2_100", 0xFFDAE2F9);
                this.onSecondaryContainer = getSysColor(ctx, "system_accent2_900", 0xFF131C2B);

                this.onSurface = n900;
                this.onSurfaceVariant = nv700;
                this.outline = nv500;
                this.outlineVariant = nv200;

                this.streakFg = 0xFFC25E00;
                this.streakBg = 0x1FED6C02;
                this.playingFg = 0xFF147A4B;
                this.playingBg = 0x1E10B981;
            }
        }
    }

    public static Drawable createM3Ripple(int bgColor, int rippleColor, float topRadiusDp, float bottomRadiusDp, int strokeColor) {
        float tR = AndroidUtilities.dp(topRadiusDp);
        float bR = AndroidUtilities.dp(bottomRadiusDp);
        float[] radii = new float[] { tR, tR, tR, tR, bR, bR, bR, bR };

        GradientDrawable content = new GradientDrawable();
        content.setColor(bgColor);
        content.setCornerRadii(radii);
        if (strokeColor != 0) {
            content.setStroke(AndroidUtilities.dp(1), strokeColor);
        }

        GradientDrawable mask = new GradientDrawable();
        mask.setColor(0xFFFFFFFF);
        mask.setCornerRadii(radii);

        return new RippleDrawable(ColorStateList.valueOf(rippleColor), content, mask);
    }

    public static GradientDrawable createM3Shape(int bgColor, float topRadiusDp, float bottomRadiusDp, int strokeColor) {
        float tR = AndroidUtilities.dp(topRadiusDp);
        float bR = AndroidUtilities.dp(bottomRadiusDp);
        GradientDrawable gd = new GradientDrawable();
        gd.setColor(bgColor);
        gd.setCornerRadii(new float[] { tR, tR, tR, tR, bR, bR, bR, bR });
        if (strokeColor != 0) {
            gd.setStroke(AndroidUtilities.dp(1), strokeColor);
        }
        return gd;
    }

    public static void styleActionBarM3(ActionBar ab, Context ctx) {
        if (ab == null) return;
        M3Palette pal = M3Palette.resolve(ctx);
        ab.setBackgroundColor(pal.surface);
        ab.setTitleColor(pal.onSurface);
        ab.setItemsColor(pal.onSurface, false);
        ab.setItemsBackgroundColor(pal.surfaceContainerHigh, false);
        ab.setCastShadows(false);
    }

    public static int getBottomNavInset() {
        try {
            return AndroidUtilities.navigationBarHeight;
        } catch (Throwable ignored) {
            return 0;
        }
    }

    // =========================================================================
    public static class MusicStatsActivity extends BaseFragment {
        public static WeakReference<MusicStatsActivity> currentActivityRef = null;

        public static SharedPreferences getTabPreferences() {
            StatsStore store = StatsStore.getInstance();
            if (store != null) {
                SharedPreferences p = store.getPreferences();
                if (p != null) return p;
            }
            if (ApplicationLoader.applicationContext != null) {
                return ApplicationLoader.applicationContext.getSharedPreferences("music_stats_prefs", 0);
            }
            return null;
        }

        public static boolean isTabThemeDark() {
            return Theme.isCurrentThemeDark();
        }

        public static M3Palette getM3Palette(Context ctx) {
            return M3Palette.resolve(ctx);
        }

        public static M3Palette getM3Palette() {
            return M3Palette.resolve(ApplicationLoader.applicationContext);
        }

        public static int getAccentColor() {
            return getM3Palette().primary;
        }

        private static int blendColors(int base, int overlay, float ratio) {
            float inv = 1.0f - ratio;
            int r = Math.round(Color.red(base) * inv + Color.red(overlay) * ratio);
            int g = Math.round(Color.green(base) * inv + Color.green(overlay) * ratio);
            int b = Math.round(Color.blue(base) * inv + Color.blue(overlay) * ratio);
            return Color.rgb(Math.max(0, Math.min(255, r)), Math.max(0, Math.min(255, g)), Math.max(0, Math.min(255, b)));
        }

        public static int getTabBgColor() {
            return getM3Palette().surface;
        }

        public static int getCardBgColor() {
            return getM3Palette().surfaceContainer;
        }

        public static int getCardBorderColor() {
            return 0;
        }

        public static int getTileBgColor() {
            return getM3Palette().surfaceContainerHigh;
        }

        public static int getTextPrimaryColor() {
            return getM3Palette().onSurface;
        }

        public static int getTextSecondaryColor() {
            return getM3Palette().onSurfaceVariant;
        }

        public static int getDividerColor() {
            return getM3Palette().outlineVariant;
        }

        public static GradientDrawable createCardDrawable(int radiusDp) {
            return createM3Shape(getCardBgColor(), radiusDp, radiusDp, getCardBorderColor());
        }

        public static GradientDrawable createCardDrawable() {
            return createCardDrawable(22);
        }

        public static boolean isModernStyle() {
            return true;
        }

    

    public static void showCustomDropdown(Context context, View anchor, String[] items, int selectedIndex, final OnDropdownSelectedListener listener) {
        showCustomDropdown(context, anchor, items, selectedIndex, false, listener);
    }

    // Нативное меню хоста (ItemOptions) вместо собственного PopupWindow.
    public static void showCustomDropdown(Context context, View anchor, String[] items, int selectedIndex, boolean forceUpward, final OnDropdownSelectedListener listener) {
        if (anchor == null || items == null) return;
        try {
            BaseFragment fragment = LaunchActivity.getLastFragment();
            if (fragment == null) return;
            ItemOptions options = ItemOptions.makeOptions(fragment, anchor);
            for (int i = 0; i < items.length; i++) {
                final int index = i;
                options.addChecked(i == selectedIndex, items[i], new Runnable() {
                    @Override
                    public void run() {
                        if (listener != null) {
                            listener.onSelected(index);
                        }
                    }
                });
            }
            options.show();
        } catch (Throwable t) {
            FileLog.e(t);
        }
    }

    public static GradientDrawable createSquircleDrawable(int color, int radiusDp) {
            GradientDrawable gd = new GradientDrawable();
            gd.setColor(color);
            gd.setCornerRadius(AndroidUtilities.dp(radiusDp));
            return gd;
        }

        public static GradientDrawable createSquircleDrawable(int color, int strokeColor, float strokeWidthDp, int radiusDp) {
            GradientDrawable gd = new GradientDrawable();
            gd.setColor(color);
            gd.setCornerRadius(AndroidUtilities.dp(radiusDp));
            if (strokeWidthDp > 0 && strokeColor != 0) {
                gd.setStroke(AndroidUtilities.dp(strokeWidthDp), strokeColor);
            }
            return gd;
        }
        private static final int PERIOD_WEEK = 0;
        private static final int PERIOD_MONTH = 1;
        private static final int PERIOD_YEAR = 2;

        private static final int METRIC_TIME = 0;
        private static final int METRIC_TRACKS = 1;

        private int selectedPeriod = PERIOD_WEEK;
        private int selectedMetric = METRIC_TIME;

        private TextView streakCountTv;
        private TextView streakSuffixTv;
        private LinearLayout streakDaysRow;

        private TextView todayTimeTv;
        private TextView todayTracksTv;
        private TextView nowPlayingTv;
        private LinearLayout nowPlayingBox;

        private StatsChartView chartView;
        private TextView chartSummaryTv;

        private static final int SONGS_TAB_TODAY = 0;
        private static final int SONGS_TAB_ALL_TIME = 1;
        private static final int SONGS_TAB_CUSTOM_DATE = 2;
        private int selectedSongsTab = SONGS_TAB_TODAY;
        private String selectedCustomDate = "";

        private LinearLayout lastSyncCard;
        private LinearLayout lastSyncItemsContainer;
        private TextCell lastSyncBtn;

        private static final int ARTISTS_TAB_MONTH = 0;
        private static final int ARTISTS_TAB_ALL_TIME = 1;
        private int selectedArtistsTab = ARTISTS_TAB_MONTH;

        private LinearLayout topSongsContainer;
        private TextView emptyTopSongsTv;
        private TextCell showAllSongsBtn;

        private static final int COLLECTION_WEEKLY = 0;
        private static final int COLLECTION_PAST = 1;
        private TextCheckCell colCheck;
        private TextInfoPrivacyCell colDescCell;
        private LinearLayout colTilesContainer;
        private TextCell weeklyCell;
        private TextCell pastCell;

        private LinearLayout favoriteArtistsContainer;
        private TextView emptyFavoriteArtistsTv;
        private TextCell showAllArtistsBtn;

        private TextView recordTracksValTv;
        private TextView recordTracksDateTv;
        private TextView recordTimeValTv;
        private TextView recordTimeDateTv;

        private TextView totalTimeValTv;
        private TextView totalTracksValTv;
        private TextView totalDaysValTv;

        private final Handler uiHandler = new Handler(Looper.getMainLooper());
        private ScrollView scrollView;
        private LinearLayout content;
        private final Runnable liveUpdateRunnable = new Runnable() { // from class: com.exteraplugins.music_stats.Main.MusicStatsActivity.1
            @Override
            public void run() {
                if (fragmentView != null && isAttachedToWindow()) {
                    boolean playing = StatsTracker.getInstance().isCurrentlyPlayingMusic();
                    if (playing) {
                        StatsTracker.getInstance().flushActiveTimeToStore();
                        updateLiveStats();
                        updateStreakCard();
                        updateChartData();
                        updateTopSongs();
                        updateFavoriteArtists();
                        updateCollectionsCard();
                        updateRecords();
                        updateAllTimeStats();
                    } else {
                        if (nowPlayingBox != null && nowPlayingBox.getVisibility() == View.VISIBLE) {
                            nowPlayingBox.setVisibility(View.GONE);
                            updateTopSongs();
                            updateFavoriteArtists();
                        }
                    }
                    uiHandler.postDelayed(this, 1000L);
                }
            }
        };

        private boolean isAttachedToWindow() {
            return fragmentView != null && fragmentView.getWindowToken() != null;
        }

        @Override
        public View createView(Context context) {
            currentActivityRef = new WeakReference<MusicStatsActivity>(this);
            if (actionBar == null) {
                actionBar = createActionBar(context);
            }
            actionBar.setBackButtonDrawable(new BackDrawable(false));
            actionBar.setTitle(isRussian() ? "Статистика музыки" : "Max Music Stats");
            styleActionBarM3(actionBar, context);

            ActionBarMenu menu = actionBar.createMenu();
            int shareIconRes = getResDrawable("msg_share", "ic_ab_share", "share_round", "msg_share_filled", "share_outline");
            if (shareIconRes != 0) {
                menu.addItem(2, shareIconRes);
            }
            int settingsIconRes = getResDrawable("msg_settings_old", "msg_settings", "menu_settings", "settings_outline", "ic_settings", "header_settings", "ic_ab_other");
            if (settingsIconRes != 0) {
                menu.addItem(1, settingsIconRes);
            }

            actionBar.setActionBarMenuOnItemClick(new ActionBar.ActionBarMenuOnItemClick() {
                @Override
                public void onItemClick(int id) {
                    if (id == -1) {
                        finishFragment();
                    } else if (id == 1) {
                        triggerOpenExternalPlatforms();
                    } else if (id == 2) {
                        presentFragment(new ShareStatsActivity());
                    }
                }
            });

            scrollView = new ScrollView(context);
            scrollView.setFillViewport(true);
            scrollView.setClipToPadding(false);
            scrollView.setVerticalScrollBarEnabled(false);
            scrollView.setBackgroundColor(getTabBgColor());
            fragmentView = scrollView;

            content = new LinearLayout(context);
            content.setOrientation(LinearLayout.VERTICAL);
            content.setClipToPadding(false);
            content.setPadding(
                AndroidUtilities.dp(16),
                AndroidUtilities.dp(12),
                AndroidUtilities.dp(16),
                AndroidUtilities.dp(28) + getBottomNavInset()
            );
            scrollView.addView(content, LayoutHelper.createFrame(MP, WC));

            rebuildAllCards(context);
            uiHandler.postDelayed(liveUpdateRunnable, 1000L);

            return fragmentView;
        }

        @Override
        public void onResume() {
            super.onResume();
            refreshAllUI();
        }

        @Override
        public void onFragmentDestroy() {
            super.onFragmentDestroy();
            uiHandler.removeCallbacks(liveUpdateRunnable);
            if (currentActivityRef != null && currentActivityRef.get() == this) {
                currentActivityRef = null;
            }
        }


        private void rebuildAllCards(Context context) {
            if (content == null || context == null) return;
            content.removeAllViews();
            if (scrollView != null) {
                scrollView.setBackgroundColor(getTabBgColor());
            }
            if (fragmentView != null) {
                fragmentView.setBackgroundColor(getTabBgColor());
            }
            if (actionBar != null) {
                styleActionBarM3(actionBar, context);
            }

            // Year Review Banner at the very top (Appears on January 1st and remains through January)
            Calendar calNow = Calendar.getInstance();
            boolean isJanuary = (calNow.get(Calendar.MONTH) == Calendar.JANUARY);
            if (isJanuary) {
                int revYr = calNow.get(Calendar.YEAR) - 1;
                buildYearReviewBanner(context, content, revYr);
            }

            buildStreakCard(context, content);

            // Card 2: Today
            buildTodayCard(context, content);

            // Card 2.5: Last Sync (if any external service is connected)
            buildLastSyncCard(context, content);

            // Card 3: Interactive Chart
            buildChartCard(context, content);

            // Card 4: Top Songs of Today
            buildTopSongsCard(context, content);

            // Card 5: Favorite Artists of All Time
            buildFavoriteArtistsCard(context, content);

            // Card 5.5: Подборки (Collections)
            buildCollectionsCard(context, content);

            // Card 6: Records
            buildRecordsCard(context, content);

            // Card 7: All-time Stats
            buildAllTimeCard(context, content);

            // Card 8: Share Stats Banner Card
            buildShareBannerCard(context, content);

            refreshAllUI();
        }

        // ---- Material Design 3 (M3 / Material You) Cards, Pills & Helpers ----

        public static LinearLayout createSectionContainer(Context context) {
            M3Palette pal = getM3Palette(context);
            LinearLayout container = new LinearLayout(context);
            container.setOrientation(LinearLayout.VERTICAL);
            container.setBackground(createM3Shape(pal.surfaceContainer, 22, 22, 0));
            if (Build.VERSION.SDK_INT >= 21) {
                container.setElevation(0f);
                container.setClipToOutline(true);
            }
            return container;
        }

        public static TextCell createCell(Context context) {
            M3Palette pal = getM3Palette(context);
            TextCell cell = new TextCell(context);
            int ripple = (pal.onSurface & 0x00FFFFFF) | 0x18000000;
            cell.setBackground(createM3Ripple(Color.TRANSPARENT, ripple, 0, 0, 0));
            return cell;
        }

        public static TextCell createActionCell(Context context, CharSequence text, final View.OnClickListener onClick) {
            TextCell cell = createCell(context);
            cell.setColors(Theme.key_windowBackgroundWhiteBlueText4, Theme.key_windowBackgroundWhiteBlueText4);
            cell.setText(text, false);
            cell.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    v.performHapticFeedback(HapticFeedbackConstants.KEYBOARD_TAP);
                    if (onClick != null) onClick.onClick(v);
                }
            });
            return cell;
        }

        public static HeaderCell createHeaderCell(Context context, CharSequence title) {
            M3Palette pal = getM3Palette(context);
            HeaderCell header = new HeaderCell(context);
            header.setBackgroundColor(Color.TRANSPARENT);
            header.setText(title);
            try {
                if (header.getTextView() != null) {
                    header.getTextView().setTextColor(pal.primary);
                }
            } catch (Throwable ignored) {}
            return header;
        }

        public static TextView createHeaderChip(Context context, CharSequence text) {
            M3Palette pal = getM3Palette(context);
            TextView chip = new TextView(context);
            chip.setText(text);
            chip.setAllCaps(false);
            chip.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 12.5f);
            chip.setTypeface(AndroidUtilities.bold());
            chip.setTextColor(pal.onPrimaryContainer);
            int ripple = (pal.onPrimaryContainer & 0x00FFFFFF) | 0x22000000;
            chip.setBackground(createM3Ripple(pal.primaryContainer, ripple, 999, 999, 0));
            chip.setPadding(AndroidUtilities.dp(12), AndroidUtilities.dp(6), AndroidUtilities.dp(12), AndroidUtilities.dp(6));
            chip.setGravity(Gravity.CENTER);
            chip.setSingleLine(true);
            chip.setClickable(true);
            chip.setFocusable(true);
            return chip;
        }

        public static LinearLayout createHeaderWithChipsRow(Context context, CharSequence title, View... chips) {
            LinearLayout row = new LinearLayout(context);
            row.setOrientation(LinearLayout.HORIZONTAL);
            row.setGravity(Gravity.CENTER_VERTICAL);
            HeaderCell header = createHeaderCell(context, title);
            row.addView(header, new LinearLayout.LayoutParams(0, WC, 1.0f));
            if (chips != null && chips.length > 0) {
                LinearLayout chipsBox = new LinearLayout(context);
                chipsBox.setOrientation(LinearLayout.HORIZONTAL);
                chipsBox.setGravity(Gravity.CENTER_VERTICAL);
                chipsBox.setPadding(0, AndroidUtilities.dp(6), AndroidUtilities.dp(16), 0);
                for (int i = 0; i < chips.length; i++) {
                    if (chips[i] == null) continue;
                    chipsBox.addView(chips[i], LayoutHelper.createLinear(WC, WC, i > 0 ? 6 : 0, 0, 0, 0));
                }
                row.addView(chipsBox, LayoutHelper.createLinear(WC, WC));
            }
            return row;
        }

        public static TextInfoPrivacyCell createFooterCell(Context context, CharSequence text) {
            M3Palette pal = getM3Palette(context);
            TextInfoPrivacyCell cell = new TextInfoPrivacyCell(context);
            cell.setBackgroundColor(Color.TRANSPARENT);
            cell.setText(text);
            try {
                if (cell.getTextView() != null) {
                    cell.getTextView().setTextColor(pal.onSurfaceVariant);
                }
            } catch (Throwable ignored) {}
            return cell;
        }

        public static void addSection(Context context, LinearLayout parent, View section) {
            parent.addView(section, LayoutHelper.createLinear(MP, WC, 0, 0, 0, 12));
        }

        public static void setRowSubtitle(TextCell cell, CharSequence subtitle) {
            cell.heightDp = 60;
            cell.setSubtitle(subtitle);
        }

        public static void applySegmentedTabStyle(TextView tv, boolean selected) {
            if (tv == null) return;
            M3Palette pal = getM3Palette(tv.getContext());
            tv.setAllCaps(false);
            if (selected) {
                int ripple = (pal.onPrimary & 0x00FFFFFF) | 0x22000000;
                tv.setBackground(createM3Ripple(pal.primary, ripple, 999, 999, 0));
                tv.setTextColor(pal.onPrimary);
                tv.setTypeface(AndroidUtilities.bold());
            } else {
                int ripple = (pal.onSurface & 0x00FFFFFF) | 0x18000000;
                tv.setBackground(createM3Ripple(Color.TRANSPARENT, ripple, 999, 999, 0));
                tv.setTextColor(pal.onSurfaceVariant);
                tv.setTypeface(Typeface.create("sans-serif-medium", Typeface.NORMAL));
            }
        }

        public static LinearLayout createSegmentedTrack(Context context) {
            M3Palette pal = getM3Palette(context);
            LinearLayout track = new LinearLayout(context);
            track.setOrientation(LinearLayout.HORIZONTAL);
            track.setBackground(createM3Shape(pal.surfaceContainerHigh, 999, 999, 0));
            track.setPadding(AndroidUtilities.dp(4), AndroidUtilities.dp(4), AndroidUtilities.dp(4), AndroidUtilities.dp(4));
            return track;
        }

        private void buildYearReviewBanner(final Context context, LinearLayout parent, final int reviewYear) {
            if (context == null || parent == null) return;
            boolean isRu = isRussian();
            M3Palette pal = getM3Palette(context);

            LinearLayout banner = new LinearLayout(context);
            banner.setOrientation(LinearLayout.VERTICAL);
            int rippleColor = (pal.onPrimaryContainer & 0x00FFFFFF) | 0x1F000000;
            banner.setBackground(createM3Ripple(pal.primaryContainer, rippleColor, 28, 28, 0));
            banner.setPadding(AndroidUtilities.dp(20), AndroidUtilities.dp(18), AndroidUtilities.dp(20), AndroidUtilities.dp(18));
            banner.setClickable(true);
            banner.setFocusable(true);

            LinearLayout topRow = new LinearLayout(context);
            topRow.setOrientation(LinearLayout.HORIZONTAL);
            topRow.setGravity(Gravity.CENTER_VERTICAL);

            TextView titleTv = new TextView(context);
            titleTv.setText((isRu ? "Итоги года " : "Year in Review ") + reviewYear);
            titleTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 18);
            titleTv.setTypeface(AndroidUtilities.bold());
            titleTv.setTextColor(pal.onPrimaryContainer);
            topRow.addView(titleTv, new LinearLayout.LayoutParams(0, WC, 1.0f));

            TextView btnView = new TextView(context);
            btnView.setText(isRu ? "Смотреть →" : "Explore →");
            btnView.setAllCaps(false);
            btnView.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13);
            btnView.setTypeface(AndroidUtilities.bold());
            btnView.setTextColor(pal.onPrimary);
            int btnRipple = (pal.onPrimary & 0x00FFFFFF) | 0x26000000;
            btnView.setBackground(createM3Ripple(pal.primary, btnRipple, 999, 999, 0));
            btnView.setPadding(AndroidUtilities.dp(14), AndroidUtilities.dp(8), AndroidUtilities.dp(14), AndroidUtilities.dp(8));
            topRow.addView(btnView, LayoutHelper.createLinear(WC, WC));
            banner.addView(topRow);

            TextView subTv = new TextView(context);
            subTv.setText(isRu ? "Ваша персональная музыкальная история и рекорды уже готовы!" : "Your personal music story and records are ready to explore!");
            subTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13);
            subTv.setTextColor((pal.onPrimaryContainer & 0x00FFFFFF) | 0xCC000000);
            subTv.setPadding(0, AndroidUtilities.dp(8), 0, 0);
            banner.addView(subTv);

            View.OnClickListener clickListener = new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    v.performHapticFeedback(HapticFeedbackConstants.KEYBOARD_TAP);
                    try {
                        BaseFragment lastFrag = LaunchActivity.getLastFragment();
                        if (lastFrag != null) {
                            lastFrag.presentFragment(new YearReviewActivity(reviewYear));
                        }
                    } catch (Throwable t) {
                        FileLog.e(t);
                    }
                }
            };
            banner.setOnClickListener(clickListener);
            btnView.setOnClickListener(clickListener);
            parent.addView(banner, LayoutHelper.createLinear(MP, WC, 0, 0, 0, 12));
        }

        private void buildStreakCard(final Context context, LinearLayout parent) {
            boolean isRu = isRussian();
            LinearLayout container = createSectionContainer(context);

            TextView shareChip = createHeaderChip(context, isRu ? "Поделиться" : "Share");
            shareChip.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    shareStreakToChat();
                }
            });
            container.addView(createHeaderWithChipsRow(context, isRu ? "Ударный режим" : "Streak", shareChip), LayoutHelper.createLinear(MP, WC));

            LinearLayout statRow = new LinearLayout(context);
            statRow.setOrientation(LinearLayout.HORIZONTAL);
            statRow.setGravity(Gravity.CENTER_VERTICAL);

            streakCountTv = new TextView(context);
            streakCountTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 32);
            streakCountTv.setTypeface(AndroidUtilities.bold());
            streakCountTv.setTextColor(0xFFF97316);
            statRow.addView(streakCountTv, LayoutHelper.createLinear(WC, WC));

            streakSuffixTv = new TextView(context);
            streakSuffixTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 15);
            streakSuffixTv.setTypeface(AndroidUtilities.bold());
            streakSuffixTv.setTextColor(getTextSecondaryColor());
            statRow.addView(streakSuffixTv, LayoutHelper.createLinear(0, WC, 1.0f, 8, 0, 0, 0));

            container.addView(statRow, LayoutHelper.createLinear(MP, WC, 21, 2, 21, 8));

            streakDaysRow = new LinearLayout(context);
            streakDaysRow.setOrientation(LinearLayout.VERTICAL);
            container.addView(streakDaysRow, LayoutHelper.createLinear(MP, WC, 14, 0, 14, 12));

            addSection(context, parent, container);
        }

        private void buildTodayCard(Context context, LinearLayout parent) {
            final boolean isRu = isRussian();
            LinearLayout container = createSectionContainer(context);
            container.addView(createHeaderCell(context, isRu ? "Сегодня" : "Today"), LayoutHelper.createLinear(MP, WC));

            // Live Now Playing Banner (M3 tonal playing pill)
            M3Palette pal = getM3Palette(context);
            int greenCol = pal.playingFg;
            nowPlayingBox = new LinearLayout(context);
            nowPlayingBox.setOrientation(LinearLayout.HORIZONTAL);
            nowPlayingBox.setGravity(Gravity.CENTER_VERTICAL);
            int playingRipple = (greenCol & 0x00FFFFFF) | 0x26000000;
            nowPlayingBox.setBackground(createM3Ripple(pal.playingBg, playingRipple, 999, 999, 0));
            nowPlayingBox.setClickable(true);
            nowPlayingBox.setFocusable(true);
            nowPlayingBox.setPadding(AndroidUtilities.dp(14), AndroidUtilities.dp(10), AndroidUtilities.dp(14), AndroidUtilities.dp(10));
            nowPlayingBox.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    v.performHapticFeedback(HapticFeedbackConstants.KEYBOARD_TAP);
                    pyOpenAudioPlayer(v.getContext());
                }
            });

            int hpIcon = getResDrawable("msg_voice_headphones", "ic_play", "msg_filled_data_music");
            if (hpIcon != 0) {
                ImageView iv = new ImageView(context);
                iv.setImageResource(hpIcon);
                iv.setColorFilter(new PorterDuffColorFilter(greenCol, PorterDuff.Mode.SRC_IN));
                iv.setScaleType(ImageView.ScaleType.CENTER_INSIDE);
                nowPlayingBox.addView(iv, LayoutHelper.createLinear(18, 18, 0, 0, 8, 0));
            }
            nowPlayingTv = new TextView(context);
            nowPlayingTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13.5f);
            nowPlayingTv.setTextColor(greenCol);
            nowPlayingTv.setTypeface(AndroidUtilities.bold());
            nowPlayingTv.setSingleLine(true);
            nowPlayingTv.setEllipsize(TextUtils.TruncateAt.END);
            nowPlayingBox.addView(nowPlayingTv, new LinearLayout.LayoutParams(0, WC, 1.0f));
            int arrowRes = getResDrawable("msg_arrowright", "msg_arrow_forward");
            if (arrowRes != 0) {
                ImageView arr = new ImageView(context);
                arr.setImageResource(arrowRes);
                arr.setColorFilter(new PorterDuffColorFilter(greenCol, PorterDuff.Mode.SRC_IN));
                nowPlayingBox.addView(arr, LayoutHelper.createLinear(16, 16, 6, 0, 0, 0));
            }
            nowPlayingBox.setVisibility(View.GONE);
            container.addView(nowPlayingBox, LayoutHelper.createLinear(MP, WC, 21, 4, 21, 10));

            // 2-column KPI Overview Grid (StatisticActivity$OverviewCell pattern)
            LinearLayout row = new LinearLayout(context);
            row.setOrientation(LinearLayout.HORIZONTAL);
            row.setPadding(AndroidUtilities.dp(21), AndroidUtilities.dp(4), AndroidUtilities.dp(21), AndroidUtilities.dp(16));

            LinearLayout timeTile = new LinearLayout(context);
            timeTile.setOrientation(LinearLayout.VERTICAL);
            timeTile.setBackground(createM3Shape(getTileBgColor(), 18, 18, 0));
            timeTile.setPadding(AndroidUtilities.dp(16), AndroidUtilities.dp(14), AndroidUtilities.dp(16), AndroidUtilities.dp(14));

            todayTimeTv = new TextView(context);
            todayTimeTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 24);
            todayTimeTv.setTypeface(AndroidUtilities.bold());
            todayTimeTv.setTextColor(getAccentColor());
            timeTile.addView(todayTimeTv);

            TextView timeLabel = new TextView(context);
            timeLabel.setText(isRu ? "Минут с музыкой" : "Minutes with music");
            timeLabel.setAllCaps(false);
            timeLabel.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 12);
            timeLabel.setTypeface(AndroidUtilities.bold());
            timeLabel.setTextColor(getTextSecondaryColor());
            timeLabel.setPadding(0, AndroidUtilities.dp(4), 0, 0);
            timeTile.addView(timeLabel);

            row.addView(timeTile, new LinearLayout.LayoutParams(0, WC, 1.0f));
            row.addView(new View(context), LayoutHelper.createLinear(10, MP));

            LinearLayout tracksTile = new LinearLayout(context);
            tracksTile.setOrientation(LinearLayout.VERTICAL);
            tracksTile.setClickable(true);
            tracksTile.setFocusable(true);
            int tileRipple = (pal.onSurface & 0x00FFFFFF) | 0x18000000;
            tracksTile.setBackground(createM3Ripple(getTileBgColor(), tileRipple, 18, 18, 0));
            tracksTile.setPadding(AndroidUtilities.dp(16), AndroidUtilities.dp(14), AndroidUtilities.dp(16), AndroidUtilities.dp(14));
            tracksTile.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    v.performHapticFeedback(HapticFeedbackConstants.KEYBOARD_TAP);
                    presentFragment(new FullTopSongsActivity(0));
                }
            });

            todayTracksTv = new TextView(context);
            todayTracksTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 24);
            todayTracksTv.setTypeface(AndroidUtilities.bold());
            todayTracksTv.setTextColor(getAccentColor());
            tracksTile.addView(todayTracksTv);

            TextView tracksLabel = new TextView(context);
            tracksLabel.setText(isRu ? "Прослушано треков ›" : "Tracks played ›");
            tracksLabel.setAllCaps(false);
            tracksLabel.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 12);
            tracksLabel.setTypeface(AndroidUtilities.bold());
            tracksLabel.setTextColor(getTextSecondaryColor());
            tracksLabel.setPadding(0, AndroidUtilities.dp(4), 0, 0);
            tracksTile.addView(tracksLabel);

            row.addView(tracksTile, new LinearLayout.LayoutParams(0, WC, 1.0f));
            container.addView(row, LayoutHelper.createLinear(MP, WC));

            addSection(context, parent, container);
        }
        private void buildLastSyncCard(final Context context, LinearLayout parent) {
            SharedPreferences prefs = getTabPreferences();
            if (prefs == null && context != null) {
                prefs = context.getSharedPreferences("music_stats_prefs", 0);
            }
            boolean ymConn = prefs != null && (prefs.getBoolean("sync_ym_connected", false) || !TextUtils.isEmpty(prefs.getString("yandex_token", "")));
            boolean spConn = prefs != null && (prefs.getBoolean("sync_spotify_connected", false) || !TextUtils.isEmpty(prefs.getString("spotify_token", "")) || !TextUtils.isEmpty(prefs.getString("spotify_sp_dc", "")));
            boolean ytmConn = prefs != null && (prefs.getBoolean("sync_ytm_connected", false) || !TextUtils.isEmpty(prefs.getString("ytm_cookie", "")));

            if (!ymConn && !spConn && !ytmConn) {
                lastSyncCard = null;
                return;
            }

            final boolean isRu = isRussian();
            lastSyncCard = createSectionContainer(context);
            lastSyncCard.addView(createHeaderCell(context, isRu ? "Внешние сервисы" : "External Services"), LayoutHelper.createLinear(MP, WC));

            lastSyncItemsContainer = new LinearLayout(context);
            lastSyncItemsContainer.setOrientation(LinearLayout.VERTICAL);
            lastSyncCard.addView(lastSyncItemsContainer, LayoutHelper.createLinear(MP, WC));

            lastSyncBtn = createActionCell(context, isRu ? "Синхронизировать сейчас" : "Sync Now", new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    lastSyncBtn.setText(isRu ? "Синхронизация..." : "Syncing...", false);
                    lastSyncBtn.setAlpha(0.6f);
                    lastSyncBtn.setEnabled(false);
                    triggerSyncAllServices();
                    AndroidUtilities.runOnUIThread(new Runnable() {
                        @Override
                        public void run() {
                            if (lastSyncBtn != null) {
                                lastSyncBtn.setText(isRu ? "Синхронизировать сейчас" : "Sync Now", false);
                                lastSyncBtn.setAlpha(1.0f);
                                lastSyncBtn.setEnabled(true);
                            }
                            updateLastSyncCard();
                        }
                    }, 4000L);
                }
            });
            int retryIcon = getResDrawable("msg_retry", "msg_topic_restart");
            if (retryIcon != 0) {
                lastSyncBtn.setColorfulIcon(0xFF3B82F6, 0xFF2563EB, retryIcon);
            }
            lastSyncCard.addView(lastSyncBtn, LayoutHelper.createLinear(MP, WC));

            updateLastSyncCard();
            addSection(context, parent, lastSyncCard);
        }

        private void updateLastSyncCard() {
            if (lastSyncCard == null || lastSyncItemsContainer == null) return;
            Context context = lastSyncItemsContainer.getContext();
            lastSyncItemsContainer.removeAllViews();
            boolean isRu = isRussian();

            SharedPreferences prefs = getTabPreferences();
            if (prefs == null && context != null) {
                prefs = context.getSharedPreferences("music_stats_prefs", 0);
            }
            if (prefs == null) return;

            boolean ymConn = prefs.getBoolean("sync_ym_connected", false) || !TextUtils.isEmpty(prefs.getString("yandex_token", ""));
            boolean spConn = prefs.getBoolean("sync_spotify_connected", false) || !TextUtils.isEmpty(prefs.getString("spotify_token", "")) || !TextUtils.isEmpty(prefs.getString("spotify_sp_dc", ""));
            boolean ytmConn = prefs.getBoolean("sync_ytm_connected", false) || !TextUtils.isEmpty(prefs.getString("ytm_cookie", ""));

            if (!ymConn && !spConn && !ytmConn) {
                lastSyncCard.setVisibility(View.GONE);
                return;
            }
            lastSyncCard.setVisibility(View.VISIBLE);

            class SvcRowItem {
                String name;
                long lastTime;
                int cTop, cBot;
                SvcRowItem(String n, long t, int c1, int c2) { name = n; lastTime = t; cTop = c1; cBot = c2; }
            }
            List<SvcRowItem> rows = new ArrayList<SvcRowItem>();
            if (ymConn) {
                rows.add(new SvcRowItem(isRu ? "Яндекс Музыка" : "Yandex Music", prefs.getLong("sync_ym_last_time", 0L), 0xFFFFCC00, 0xFFFF9500));
            }
            if (spConn) {
                rows.add(new SvcRowItem("Spotify", prefs.getLong("sync_spotify_last_time", 0L), 0xFF1DB954, 0xFF15803D));
            }
            if (ytmConn) {
                rows.add(new SvcRowItem("YouTube Music", prefs.getLong("sync_ytm_last_time", 0L), 0xFFEF4444, 0xFFB91C1C));
            }

            View.OnClickListener openPlatforms = new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    triggerOpenExternalPlatforms();
                }
            };
            int musicIcon = getResDrawable("msg_filled_data_music", "filled_widget_music", "files_music");
            for (int i = 0; i < rows.size(); i++) {
                SvcRowItem r = rows.get(i);
                TextCell row = createCell(context);
                if (musicIcon != 0) {
                    row.setTextAndValueAndColorfulIcon(r.name, formatSyncTime(r.lastTime, isRu), false, musicIcon, r.cTop, r.cBot, true);
                } else {
                    row.setTextAndValue(r.name, formatSyncTime(r.lastTime, isRu), true);
                }
                row.setOnClickListener(openPlatforms);
                lastSyncItemsContainer.addView(row, LayoutHelper.createLinear(MP, WC));
            }
            if (rows.size() > 0) {
                TextCell manageRow = createCell(context);
                int setIcon = getResDrawable("msg_settings", "msg_settings_old");
                manageRow.setText(isRu ? "Настроить площадки" : "Manage Platforms", true);
                if (setIcon != 0) {
                    manageRow.setColorfulIcon(0xFF64748B, 0xFF475569, setIcon);
                }
                manageRow.setOnClickListener(openPlatforms);
                lastSyncItemsContainer.addView(manageRow, LayoutHelper.createLinear(MP, WC));
            }
        }
        private static String formatSyncTime(long timestamp, boolean isRu) {
            if (timestamp <= 0) {
                return isRu ? "Не синхронизировано" : "Not synced yet";
            }
            Calendar nowCal = Calendar.getInstance();
            Calendar syncCal = Calendar.getInstance();
            syncCal.setTimeInMillis(timestamp);

            SimpleDateFormat timeFmt = new SimpleDateFormat("HH:mm", Locale.US);
            String timeStr = timeFmt.format(syncCal.getTime());

            boolean isToday = (nowCal.get(Calendar.YEAR) == syncCal.get(Calendar.YEAR)
                    && nowCal.get(Calendar.DAY_OF_YEAR) == syncCal.get(Calendar.DAY_OF_YEAR));
            if (isToday) {
                return isRu ? ("Сегодня, " + timeStr) : ("Today, " + timeStr);
            }

            Calendar yestCal = (Calendar) nowCal.clone();
            yestCal.add(Calendar.DAY_OF_YEAR, -1);
            boolean isYesterday = (yestCal.get(Calendar.YEAR) == syncCal.get(Calendar.YEAR)
                    && yestCal.get(Calendar.DAY_OF_YEAR) == syncCal.get(Calendar.DAY_OF_YEAR));
            if (isYesterday) {
                return isRu ? ("Вчера, " + timeStr) : ("Yesterday, " + timeStr);
            }

            SimpleDateFormat dateFmt = new SimpleDateFormat(isRu ? "dd.MM, HH:mm" : "MMM d, HH:mm", isRu ? Locale.forLanguageTag("ru") : Locale.US);
            return dateFmt.format(syncCal.getTime());
        }

        private void buildChartCard(final Context context, LinearLayout parent) {
            final boolean isRu = isRussian();
            LinearLayout container = createSectionContainer(context);

            final String[] periodShort = isRu ? new String[]{"Неделя ▾", "Месяц ▾", "Год ▾"} : new String[]{"Week ▾", "Month ▾", "Year ▾"};
            final String[] periodItems = isRu ? new String[]{"За неделю", "За месяц", "За год"} : new String[]{"Past week", "Past month", "Past year"};
            final String[] metricShort = isRu ? new String[]{"По времени ▾", "По трекам ▾"} : new String[]{"By time ▾", "By tracks ▾"};
            final String[] metricItems = isRu ? new String[]{"По времени", "По трекам"} : new String[]{"By time", "By tracks"};

            final TextView periodChip = createHeaderChip(context, periodShort[selectedPeriod]);
            periodChip.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(final View v) {
                    showCustomDropdown(context, v, periodItems, selectedPeriod, new OnDropdownSelectedListener() {
                        @Override
                        public void onSelected(int index) {
                            selectedPeriod = index;
                            periodChip.setText(periodShort[selectedPeriod]);
                            updateChartData();
                        }
                    });
                }
            });

            final TextView metricChip = createHeaderChip(context, metricShort[selectedMetric]);
            metricChip.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(final View v) {
                    showCustomDropdown(context, v, metricItems, selectedMetric, new OnDropdownSelectedListener() {
                        @Override
                        public void onSelected(int index) {
                            selectedMetric = index;
                            metricChip.setText(metricShort[selectedMetric]);
                            updateChartData();
                        }
                    });
                }
            });

            container.addView(createHeaderWithChipsRow(context, isRu ? "График активности" : "Activity Chart", periodChip, metricChip), LayoutHelper.createLinear(MP, WC));

            // Canvas Chart View
            chartView = new StatsChartView(context);
            container.addView(chartView, LayoutHelper.createLinear(MP, 190, 14, 6, 14, 6));

            chartSummaryTv = new TextView(context);
            chartSummaryTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 12.5f);
            chartSummaryTv.setTextColor(getTextSecondaryColor());
            chartSummaryTv.setGravity(Gravity.CENTER);
            container.addView(chartSummaryTv, LayoutHelper.createLinear(MP, WC, 21, 2, 21, 14));

            updateChartData();
            addSection(context, parent, container);
        }

        private void buildTopSongsCard(final Context context, LinearLayout parent) {
            final boolean isRu = isRussian();
            LinearLayout container = createSectionContainer(context);

            final TextView songTabChip = createHeaderChip(context, getSongTabLabel(isRu) + " ▾");
            songTabChip.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(final View v) {
                    String[] items = isRu
                        ? new String[]{"За сегодня", "За все время", "Выбрать дату в календаре..."}
                        : new String[]{"Today", "All time", "Select date in calendar..."};
                    showCustomDropdown(context, v, items, selectedSongsTab, new OnDropdownSelectedListener() {
                        @Override
                        public void onSelected(int index) {
                            if (index == 0) {
                                selectedSongsTab = SONGS_TAB_TODAY;
                            } else if (index == 1) {
                                selectedSongsTab = SONGS_TAB_ALL_TIME;
                            } else {
                                StreakCalendarDialog.show(context, selectedCustomDate, new OnDateSelectedListener() {
                                    @Override
                                    public void onDateSelected(String dateStr) {
                                        selectedSongsTab = SONGS_TAB_CUSTOM_DATE;
                                        selectedCustomDate = dateStr;
                                        songTabChip.setText(getSongTabLabel(isRu) + " ▾");
                                        updateTopSongs();
                                    }
                                });
                                return;
                            }
                            songTabChip.setText(getSongTabLabel(isRu) + " ▾");
                            updateTopSongs();
                        }
                    });
                }
            });
            container.addView(createHeaderWithChipsRow(context, isRu ? "Топ песен" : "Top Tracks", songTabChip), LayoutHelper.createLinear(MP, WC));

            emptyTopSongsTv = new TextView(context);
            emptyTopSongsTv.setText(isRu ? "Пока нет прослушанных треков." : "No tracks listened yet.");
            emptyTopSongsTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 14);
            emptyTopSongsTv.setTextColor(getTextSecondaryColor());
            emptyTopSongsTv.setGravity(Gravity.CENTER);
            emptyTopSongsTv.setPadding(0, AndroidUtilities.dp(18), 0, AndroidUtilities.dp(18));
            container.addView(emptyTopSongsTv);

            topSongsContainer = new LinearLayout(context);
            topSongsContainer.setOrientation(LinearLayout.VERTICAL);
            container.addView(topSongsContainer, LayoutHelper.createLinear(MP, WC));

            showAllSongsBtn = createActionCell(context, isRu ? "Показать все" : "Show All", new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    presentFragment(new FullTopSongsActivity(selectedSongsTab, selectedCustomDate));
                }
            });
            showAllSongsBtn.setVisibility(View.GONE);
            container.addView(showAllSongsBtn, LayoutHelper.createLinear(MP, WC));

            addSection(context, parent, container);
        }

        private String getSongTabLabel(boolean isRu) {
            if (selectedSongsTab == SONGS_TAB_CUSTOM_DATE) {
                return formatDateChip(selectedCustomDate, isRu);
            }
            return selectedSongsTab == SONGS_TAB_TODAY ? (isRu ? "За сегодня" : "Today") : (isRu ? "За все время" : "All time");
        }

        private void buildFavoriteArtistsCard(final Context context, LinearLayout parent) {
            final boolean isRu = isRussian();
            LinearLayout container = createSectionContainer(context);

            final String[] artistTabNames = isRu ? new String[]{"За месяц", "За все время"} : new String[]{"This month", "All time"};
            final TextView artistTabChip = createHeaderChip(context, artistTabNames[selectedArtistsTab] + " ▾");
            artistTabChip.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(final View v) {
                    showCustomDropdown(context, v, artistTabNames, selectedArtistsTab, new OnDropdownSelectedListener() {
                        @Override
                        public void onSelected(int index) {
                            selectedArtistsTab = index;
                            artistTabChip.setText(artistTabNames[selectedArtistsTab] + " ▾");
                            updateFavoriteArtists();
                        }
                    });
                }
            });
            container.addView(createHeaderWithChipsRow(context, isRu ? "Любимые исполнители" : "Favorite Artists", artistTabChip), LayoutHelper.createLinear(MP, WC));

            emptyFavoriteArtistsTv = new TextView(context);
            emptyFavoriteArtistsTv.setText(isRu ? "Пока нет данных об исполнителях." : "No artist statistics yet.");
            emptyFavoriteArtistsTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 14);
            emptyFavoriteArtistsTv.setTextColor(getTextSecondaryColor());
            emptyFavoriteArtistsTv.setGravity(Gravity.CENTER);
            emptyFavoriteArtistsTv.setPadding(0, AndroidUtilities.dp(18), 0, AndroidUtilities.dp(18));
            container.addView(emptyFavoriteArtistsTv);

            favoriteArtistsContainer = new LinearLayout(context);
            favoriteArtistsContainer.setOrientation(LinearLayout.VERTICAL);
            container.addView(favoriteArtistsContainer, LayoutHelper.createLinear(MP, WC));

            showAllArtistsBtn = createActionCell(context, isRu ? "Показать всех" : "Show All", new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    presentFragment(new FullTopArtistsActivity());
                }
            });
            showAllArtistsBtn.setVisibility(View.GONE);
            container.addView(showAllArtistsBtn, LayoutHelper.createLinear(MP, WC));

            addSection(context, parent, container);
        }

        private void buildCollectionsCard(Context context, LinearLayout parent) {
            final boolean isRu = isRussian();
            LinearLayout container = createSectionContainer(context);

            colCheck = new TextCheckCell(context);
            M3Palette colPal = getM3Palette(context);
            colCheck.setBackground(createM3Ripple(Color.TRANSPARENT, (colPal.onSurface & 0x00FFFFFF) | 0x18000000, 0, 0, 0));
            int mixIcon = getResDrawable("filled_widget_music", "msg_filled_data_music", "files_music");
            if (mixIcon != 0) {
                colCheck.setColorfullIcon(0xFF8B5CF6, mixIcon);
            }
            colCheck.setTextAndCheck(isRu ? "Подборки" : "Mixes & Playlists", StatsStore.isCollectionsEnabled(), false);
            colCheck.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    boolean next = !colCheck.isChecked();
                    colCheck.setChecked(next);
                    StatsStore.setCollectionsEnabled(next);
                    updateCollectionsCard();
                }
            });
            container.addView(colCheck, LayoutHelper.createLinear(MP, WC));

            colTilesContainer = new LinearLayout(context);
            colTilesContainer.setOrientation(LinearLayout.VERTICAL);
            container.addView(colTilesContainer, LayoutHelper.createLinear(MP, WC));

            weeklyCell = createCell(context);
            weeklyCell.setText(isRu ? "Любимые" : "Favorites", true);
            int fireIcon = getResDrawable("filled_fire", "msg_mini_fireon");
            if (fireIcon != 0) {
                weeklyCell.setColorfulIcon(0xFFFF6B35, 0xFFF7931E, fireIcon);
            }
            weeklyCell.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    presentFragment(new FullCollectionActivity(0));
                }
            });
            colTilesContainer.addView(weeklyCell, LayoutHelper.createLinear(MP, WC));

            pastCell = createCell(context);
            pastCell.setText(isRu ? "Прошлое" : "Flashback", false);
            int clockIcon = getResDrawable("menu_premium_clock", "msg_stories_timer");
            if (clockIcon != 0) {
                pastCell.setColorfulIcon(0xFF6366F1, 0xFF8B5CF6, clockIcon);
            }
            pastCell.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    presentFragment(new FullCollectionActivity(1));
                }
            });
            colTilesContainer.addView(pastCell, LayoutHelper.createLinear(MP, WC));

            parent.addView(container, LayoutHelper.createLinear(MP, WC, 0, 0, 0, 4));
            colDescCell = createFooterCell(context, "");
            parent.addView(colDescCell, LayoutHelper.createLinear(MP, WC, 0, 0, 0, 8));
            updateCollectionsCard();
        }

        private void updateCollectionsCard() {
            if (colDescCell == null || colTilesContainer == null) return;
            boolean isRu = isRussian();
            boolean enabled = StatsStore.isCollectionsEnabled();

            if (colCheck != null && colCheck.isChecked() != enabled) {
                colCheck.setChecked(enabled);
            }
            if (colCheck != null) {
                colCheck.setDivider(enabled);
            }
            if (!enabled) {
                colDescCell.setText(isRu
                    ? "Включите подборки, чтобы плагин сохранял ссылки на треки и автоматически собирал плейлисты."
                    : "Enable collections so the plugin saves track links and generates playlists.");
                colTilesContainer.setVisibility(View.GONE);
            } else {
                colDescCell.setText(isRu
                    ? "Персональные плейлисты из вашей истории прослушивания"
                    : "Personal playlists from your listening history");
                colTilesContainer.setVisibility(View.VISIBLE);

                List<SongItem> wList = StatsStore.getInstance().getWeeklyFavorites(50);
                List<SongItem> pList = StatsStore.getInstance().getPastFavorites(50);
                int wCount = (wList != null) ? wList.size() : 0;
                int pCount = (pList != null) ? pList.size() : 0;

                if (weeklyCell != null) {
                    setRowSubtitle(weeklyCell, StatsStore.formatTracksCount(wCount, isRu) + (isRu ? " • Часто играли за 7 дней" : " • Most played in 7 days"));
                }
                if (pastCell != null) {
                    setRowSubtitle(pastCell, StatsStore.formatTracksCount(pCount, isRu) + (isRu ? " • Забытые фавориты" : " • Forgotten favorites"));
                }
            }
        }

        private void buildRecordsCard(Context context, LinearLayout parent) {
            boolean isRu = isRussian();
            LinearLayout container = createSectionContainer(context);
            container.addView(createHeaderCell(context, isRu ? "Личные рекорды" : "Personal Records"), LayoutHelper.createLinear(MP, WC));

            LinearLayout row = new LinearLayout(context);
            row.setOrientation(LinearLayout.HORIZONTAL);
            row.setPadding(AndroidUtilities.dp(21), AndroidUtilities.dp(4), AndroidUtilities.dp(21), AndroidUtilities.dp(16));

            LinearLayout tracksTile = new LinearLayout(context);
            tracksTile.setOrientation(LinearLayout.VERTICAL);
            tracksTile.setBackground(createM3Shape(getTileBgColor(), 18, 18, 0));
            tracksTile.setPadding(AndroidUtilities.dp(16), AndroidUtilities.dp(14), AndroidUtilities.dp(16), AndroidUtilities.dp(14));

            recordTracksValTv = new TextView(context);
            recordTracksValTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 20);
            recordTracksValTv.setTypeface(AndroidUtilities.bold());
            recordTracksValTv.setTextColor(getAccentColor());
            tracksTile.addView(recordTracksValTv);

            TextView tracksLabel = new TextView(context);
            tracksLabel.setText(isRu ? "Треков за день" : "Tracks in a day");
            tracksLabel.setAllCaps(false);
            tracksLabel.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 12);
            tracksLabel.setTypeface(AndroidUtilities.bold());
            tracksLabel.setTextColor(getTextSecondaryColor());
            tracksLabel.setPadding(0, AndroidUtilities.dp(4), 0, 0);
            tracksTile.addView(tracksLabel);

            recordTracksDateTv = new TextView(context);
            recordTracksDateTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 11.5f);
            recordTracksDateTv.setTextColor(getTextSecondaryColor());
            recordTracksDateTv.setPadding(0, AndroidUtilities.dp(2), 0, 0);
            tracksTile.addView(recordTracksDateTv);

            row.addView(tracksTile, new LinearLayout.LayoutParams(0, WC, 1.0f));
            row.addView(new View(context), LayoutHelper.createLinear(10, MP));

            LinearLayout timeTile = new LinearLayout(context);
            timeTile.setOrientation(LinearLayout.VERTICAL);
            timeTile.setBackground(createM3Shape(getTileBgColor(), 18, 18, 0));
            timeTile.setPadding(AndroidUtilities.dp(16), AndroidUtilities.dp(14), AndroidUtilities.dp(16), AndroidUtilities.dp(14));

            recordTimeValTv = new TextView(context);
            recordTimeValTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 20);
            recordTimeValTv.setTypeface(AndroidUtilities.bold());
            recordTimeValTv.setTextColor(getAccentColor());
            timeTile.addView(recordTimeValTv);

            TextView timeLabel = new TextView(context);
            timeLabel.setText(isRu ? "Времени за день" : "Time in a day");
            timeLabel.setAllCaps(false);
            timeLabel.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 12);
            timeLabel.setTypeface(AndroidUtilities.bold());
            timeLabel.setTextColor(getTextSecondaryColor());
            timeLabel.setPadding(0, AndroidUtilities.dp(4), 0, 0);
            timeTile.addView(timeLabel);

            recordTimeDateTv = new TextView(context);
            recordTimeDateTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 11.5f);
            recordTimeDateTv.setTextColor(getTextSecondaryColor());
            recordTimeDateTv.setPadding(0, AndroidUtilities.dp(2), 0, 0);
            timeTile.addView(recordTimeDateTv);

            row.addView(timeTile, new LinearLayout.LayoutParams(0, WC, 1.0f));
            container.addView(row, LayoutHelper.createLinear(MP, WC));

            addSection(context, parent, container);
        }

        private LinearLayout createStatColumn(Context context, String label) {
            LinearLayout col = new LinearLayout(context);
            col.setOrientation(LinearLayout.VERTICAL);
            col.setGravity(Gravity.CENTER);
            col.setBackground(createM3Shape(getTileBgColor(), 18, 18, 0));
            col.setPadding(AndroidUtilities.dp(8), AndroidUtilities.dp(12), AndroidUtilities.dp(8), AndroidUtilities.dp(12));

            TextView lbl = new TextView(context);
            lbl.setText(label);
            lbl.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 11);
            lbl.setTypeface(AndroidUtilities.bold());
            lbl.setTextColor(getTextSecondaryColor());
            lbl.setGravity(Gravity.CENTER);
            lbl.setSingleLine(true);
            col.addView(lbl);

            TextView val = new TextView(context);
            val.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 17);
            val.setTypeface(AndroidUtilities.bold());
            val.setTextColor(getAccentColor());
            val.setGravity(Gravity.CENTER);
            val.setPadding(0, AndroidUtilities.dp(4), 0, 0);
            col.addView(val);

            return col;
        }

        private void buildAllTimeCard(Context context, LinearLayout parent) {
            boolean isRu = isRussian();
            LinearLayout container = createSectionContainer(context);
            container.addView(createHeaderCell(context, isRu ? "Общая статистика" : "All-Time Totals"), LayoutHelper.createLinear(MP, WC));

            LinearLayout row = new LinearLayout(context);
            row.setOrientation(LinearLayout.HORIZONTAL);
            row.setPadding(AndroidUtilities.dp(21), AndroidUtilities.dp(4), AndroidUtilities.dp(21), AndroidUtilities.dp(16));

            LinearLayout col1 = createStatColumn(context, isRu ? "Всего времени" : "Total Time");
            totalTimeValTv = (TextView) col1.getChildAt(1);
            row.addView(col1, new LinearLayout.LayoutParams(0, WC, 1.0f));

            row.addView(new View(context), LayoutHelper.createLinear(8, MP));

            LinearLayout col2 = createStatColumn(context, isRu ? "Всего треков" : "Total Tracks");
            totalTracksValTv = (TextView) col2.getChildAt(1);
            row.addView(col2, new LinearLayout.LayoutParams(0, WC, 1.0f));

            row.addView(new View(context), LayoutHelper.createLinear(8, MP));

            LinearLayout col3 = createStatColumn(context, isRu ? "Дней с музыкой" : "Active Days");
            totalDaysValTv = (TextView) col3.getChildAt(1);
            row.addView(col3, new LinearLayout.LayoutParams(0, WC, 1.0f));

            container.addView(row, LayoutHelper.createLinear(MP, WC));
            addSection(context, parent, container);
        }

        private void buildShareBannerCard(Context context, LinearLayout parent) {
            boolean isRu = isRussian();
            M3Palette pal = getM3Palette(context);

            LinearLayout hero = new LinearLayout(context);
            hero.setOrientation(LinearLayout.VERTICAL);
            int ripple = (pal.onPrimaryContainer & 0x00FFFFFF) | 0x1F000000;
            hero.setBackground(createM3Ripple(pal.primaryContainer, ripple, 28, 28, 0));
            hero.setPadding(AndroidUtilities.dp(20), AndroidUtilities.dp(18), AndroidUtilities.dp(20), AndroidUtilities.dp(18));
            hero.setClickable(true);
            hero.setFocusable(true);

            LinearLayout topRow = new LinearLayout(context);
            topRow.setOrientation(LinearLayout.HORIZONTAL);
            topRow.setGravity(Gravity.CENTER_VERTICAL);

            TextView titleTv = new TextView(context);
            titleTv.setText(isRu ? "Поделиться статистикой" : "Share Stats");
            titleTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 17);
            titleTv.setTypeface(AndroidUtilities.bold());
            titleTv.setTextColor(pal.onPrimaryContainer);
            topRow.addView(titleTv, new LinearLayout.LayoutParams(0, WC, 1.0f));

            TextView ctaBtn = new TextView(context);
            ctaBtn.setText(isRu ? "Создать →" : "Create →");
            ctaBtn.setAllCaps(false);
            ctaBtn.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13);
            ctaBtn.setTypeface(AndroidUtilities.bold());
            ctaBtn.setTextColor(pal.onPrimary);
            int btnRipple = (pal.onPrimary & 0x00FFFFFF) | 0x26000000;
            ctaBtn.setBackground(createM3Ripple(pal.primary, btnRipple, 999, 999, 0));
            ctaBtn.setPadding(AndroidUtilities.dp(14), AndroidUtilities.dp(8), AndroidUtilities.dp(14), AndroidUtilities.dp(8));
            topRow.addView(ctaBtn, LayoutHelper.createLinear(WC, WC));
            hero.addView(topRow);

            TextView subTv = new TextView(context);
            subTv.setText(isRu
                ? "Создайте красивую карточку со своими музыкальными итогами и поделитесь с друзьями"
                : "Create a stylish card with your music highlights to share with friends");
            subTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13);
            subTv.setTextColor((pal.onPrimaryContainer & 0x00FFFFFF) | 0xCC000000);
            subTv.setPadding(0, AndroidUtilities.dp(8), 0, 0);
            hero.addView(subTv);

            View.OnClickListener openShare = new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    v.performHapticFeedback(HapticFeedbackConstants.KEYBOARD_TAP);
                    presentFragment(new ShareStatsActivity());
                }
            };
            hero.setOnClickListener(openShare);
            ctaBtn.setOnClickListener(openShare);

            parent.addView(hero, LayoutHelper.createLinear(MP, WC, 0, 0, 0, 12));
        }
        public void refreshAllUI() {
            StatsTracker.getInstance().flushActiveTimeToStore();
            updateStreakCard();
            updateLiveStats();
            updateLastSyncCard();
            updateChartData();
            updateTopSongs();
            updateFavoriteArtists();
            updateCollectionsCard();
            updateRecords();
            updateAllTimeStats();
        }

        private void updateLiveStats() {
            String today = getTodayDateStr();
            DayData td = StatsStore.getInstance().getDayData(today);
            boolean isRu = isRussian();

            if (todayTimeTv != null) {
                long minutes = (td != null ? td.seconds : 0) / 60;
                todayTimeTv.setText(String.valueOf(minutes));
            }
            if (todayTracksTv != null) {
                todayTracksTv.setText(String.valueOf(td != null ? td.tracks : 0));
            }

            if (nowPlayingBox != null && nowPlayingTv != null) {
                boolean active = StatsTracker.getInstance().isCurrentlyPlayingMusic();
                if (active) {
                    nowPlayingBox.setVisibility(View.VISIBLE);
                    String desc = StatsTracker.getInstance().getCurrentPlayingTrackDesc();
                    nowPlayingTv.setText((isRu ? "Сейчас играет: " : "Now playing: ") + desc);
                } else {
                    nowPlayingBox.setVisibility(View.GONE);
                }
            }
        }

        private void updateChartData() {
            if (chartView == null) return;
            boolean isRu = isRussian();
            boolean isTime = (selectedMetric == METRIC_TIME);

            List<ChartBarItem> items = new ArrayList<ChartBarItem>();
            long periodTotal = 0;
            long periodCount = 0;

            if (selectedPeriod == PERIOD_WEEK) {
                List<DayData> days = StatsStore.getInstance().getDaysList(7);
                String today = getTodayDateStr();
                SimpleDateFormat dayFormat = new SimpleDateFormat(isRu ? "EE" : "EEE", isRu ? Locale.forLanguageTag("ru") : Locale.US);
                SimpleDateFormat parseSdf = new SimpleDateFormat("yyyy-MM-dd", Locale.US);

                for (DayData d : days) {
                    String label = "";
                    try {
                        Date dateObj = parseSdf.parse(d.date);
                        label = capitalizeFirst(dayFormat.format(dateObj));
                    } catch (Throwable ignored) {
                        label = d.date.substring(Math.max(0, d.date.length() - 2));
                    }
                    float val = isTime ? (d.seconds / 60.0f) : d.tracks;
                    String formatted = isTime ? formatMinutesOnly(d.seconds, isRu) : String.valueOf(d.tracks);
                    boolean isToday = d.date.equals(today);
                    items.add(new ChartBarItem(label, d.date, val, formatted, isToday));

                    periodTotal += isTime ? d.seconds : d.tracks;
                    periodCount++;
                }

                if (chartSummaryTv != null) {
                    long avg = periodCount > 0 ? (periodTotal / periodCount) : 0;
                    if (isTime) {
                        chartSummaryTv.setText((isRu ? "Всего за неделю: " : "Weekly Total: ") + formatDuration(periodTotal, isRu) +
                                (isRu ? " • В среднем: " : " • Daily Avg: ") + formatDuration(avg, isRu));
                    } else {
                        chartSummaryTv.setText((isRu ? "Всего за неделю: " : "Weekly Total: ") + formatTracksCount((int) periodTotal, isRu) +
                                (isRu ? " • В среднем: " : " • Daily Avg: ") + avg + (isRu ? " тр./день" : " tr./day"));
                    }
                }

            } else if (selectedPeriod == PERIOD_MONTH) {
                List<DayData> days = StatsStore.getInstance().getDaysList(30);
                String today = getTodayDateStr();

                for (int i = 0; i < days.size(); i++) {
                    DayData d = days.get(i);
                    String dayNum = d.date.substring(Math.max(0, d.date.length() - 2));
                    // Label every 5 days or first/last
                    String label = (i % 5 == 0 || i == days.size() - 1) ? dayNum : "";
                    float val = isTime ? (d.seconds / 60.0f) : d.tracks;
                    String formatted = isTime ? formatMinutesOnly(d.seconds, isRu) : String.valueOf(d.tracks);
                    boolean isToday = d.date.equals(today);
                    items.add(new ChartBarItem(label, d.date, val, formatted, isToday));

                    periodTotal += isTime ? d.seconds : d.tracks;
                    periodCount++;
                }

                if (chartSummaryTv != null) {
                    long avg = periodCount > 0 ? (periodTotal / periodCount) : 0;
                    if (isTime) {
                        chartSummaryTv.setText((isRu ? "Всего за 30 дней: " : "30-Day Total: ") + formatDuration(periodTotal, isRu) +
                                (isRu ? " • В среднем: " : " • Daily Avg: ") + formatDuration(avg, isRu));
                    } else {
                        chartSummaryTv.setText((isRu ? "Всего за 30 дней: " : "30-Day Total: ") + formatTracksCount((int) periodTotal, isRu) +
                                (isRu ? " • В среднем: " : " • Daily Avg: ") + avg + (isRu ? " тр./день" : " tr./day"));
                    }
                }

            } else { // YEAR
                List<MonthData> months = StatsStore.getInstance().getYearMonthsList();
                Calendar cal = Calendar.getInstance();
                int curMonth = cal.get(Calendar.MONTH);
                String[] monthNamesRu = new String[]{"Янв", "Фев", "Мар", "Апр", "Май", "Июн", "Июл", "Авг", "Сен", "Окт", "Ноя", "Дек"};
                String[] monthNamesEn = new String[]{"Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"};

                for (MonthData m : months) {
                    String label = isRu ? monthNamesRu[m.month] : monthNamesEn[m.month];
                    float val = isTime ? (m.seconds / 3600.0f) : m.tracks; // Hours for yearly chart
                    String formatted = isTime ? String.format(Locale.US, "%.1f ч", val) : String.valueOf(m.tracks);
                    if (!isRu && isTime) formatted = String.format(Locale.US, "%.1f h", val);
                    boolean isCurrentMonth = (m.month == curMonth);
                    items.add(new ChartBarItem(label, label, val, formatted, isCurrentMonth));

                    periodTotal += isTime ? m.seconds : m.tracks;
                    if (m.month <= curMonth) periodCount++;
                }

                if (chartSummaryTv != null) {
                    long avg = periodCount > 0 ? (periodTotal / periodCount) : 0;
                    if (isTime) {
                        chartSummaryTv.setText((isRu ? "Всего за год: " : "Yearly Total: ") + formatDuration(periodTotal, isRu) +
                                (isRu ? " • В среднем: " : " • Monthly Avg: ") + formatDuration(avg, isRu) + (isRu ? "/мес" : "/mo"));
                    } else {
                        chartSummaryTv.setText((isRu ? "Всего за год: " : "Yearly Total: ") + formatTracksCount((int) periodTotal, isRu) +
                                (isRu ? " • В среднем: " : " • Monthly Avg: ") + avg + (isRu ? " тр./мес" : " tr./mo"));
                    }
                }
            }

            chartView.setData(items, isTime);
        }

        private void updateStreakCard() {
            if (streakCountTv == null || streakDaysRow == null) return;
            boolean isRu = isRussian();
            int streak = StatsStore.getInstance().calculateCurrentStreak();
            if (isModernStyle() && streakSuffixTv != null) {
                streakCountTv.setText(String.valueOf(streak));
                streakSuffixTv.setText(formatStreakDaysSuffix(streak, isRu));
            } else {
                streakCountTv.setText(formatStreakDays(streak, isRu));
            }
            populateStreakMonthGrid(streakDaysRow, isRu);
        }

        private void populateStreakMonthGrid(LinearLayout container, boolean isRu) {
            if (container == null) return;
            Context context = container.getContext();
            container.removeAllViews();

            Calendar nowCal = Calendar.getInstance();
            SimpleDateFormat daySdf = new SimpleDateFormat("yyyy-MM-dd", Locale.US);
            String todayStr = daySdf.format(nowCal.getTime());

            Calendar cal = (Calendar) nowCal.clone();
            cal.setFirstDayOfWeek(Calendar.MONDAY);
            int dow = cal.get(Calendar.DAY_OF_WEEK);
            int diffToMonday = (dow == Calendar.SUNDAY) ? 6 : (dow - Calendar.MONDAY);
            cal.add(Calendar.DAY_OF_MONTH, -diffToMonday);

            String[] dowRu = new String[]{"Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"};
            String[] dowEn = new String[]{"Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"};

            LinearLayout weekRow = new LinearLayout(context);
            weekRow.setOrientation(LinearLayout.HORIZONTAL);
            weekRow.setPadding(0, AndroidUtilities.dp(4), 0, AndroidUtilities.dp(8));

            M3Palette pal = getM3Palette(context);
            int strokeGrey = pal.outlineVariant;
            int strokeOrange = pal.streakFg;
            int fillTodayBlue = pal.primaryContainer;

            boolean todayListened = false;
            long todaySeconds = 0;

            for (int i = 0; i < 7; i++) {
                final String dStr = daySdf.format(cal.getTime());
                int dayOfMonth = cal.get(Calendar.DAY_OF_MONTH);
                boolean isToday = dStr.equals(todayStr);
                boolean isFuture = cal.after(nowCal) && !isToday;

                DayData dd = StatsStore.getInstance().getDayData(dStr);
                boolean listened = (dd != null && (dd.seconds >= 15 || dd.tracks > 0));
                if (isToday && listened) {
                    todayListened = true;
                    todaySeconds = dd.seconds;
                }

                LinearLayout dayCol = new LinearLayout(context);
                dayCol.setOrientation(LinearLayout.VERTICAL);
                dayCol.setGravity(Gravity.CENTER);

                TextView dowTv = new TextView(context);
                dowTv.setText(isRu ? dowRu[i] : dowEn[i]);
                dowTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 11);
                dowTv.setTypeface(Typeface.DEFAULT_BOLD);
                dowTv.setTextColor(isToday ? getAccentColor() : getTextSecondaryColor());
                dowTv.setGravity(Gravity.CENTER);
                dayCol.addView(dowTv, LayoutHelper.createLinear(WC, WC, 0, 0, 0, 4));

                TextView numTv = new TextView(context);
                numTv.setText(String.valueOf(dayOfMonth));
                numTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13);
                numTv.setTypeface(Typeface.DEFAULT_BOLD);
                numTv.setGravity(Gravity.CENTER);

                GradientDrawable gd = new GradientDrawable();
                gd.setCornerRadius(AndroidUtilities.dp(999));
                if (isToday) {
                    gd.setColor(fillTodayBlue);
                } else if (listened) {
                    gd.setColor(pal.streakBg);
                } else {
                    gd.setColor(pal.surfaceContainerHigh);
                }

                if (listened) {
                    gd.setStroke(AndroidUtilities.dp(1.5f), strokeOrange);
                    numTv.setTextColor(isToday ? pal.onPrimaryContainer : strokeOrange);
                } else if (isToday) {
                    numTv.setTextColor(pal.onPrimaryContainer);
                } else {
                    numTv.setTextColor(getTextSecondaryColor());
                }

                if (isFuture) {
                    dayCol.setAlpha(0.35f);
                } else {
                    dayCol.setAlpha(1.0f);
                }

                numTv.setBackground(gd);
                dayCol.addView(numTv, LayoutHelper.createLinear(36, 36));

                final String finalDate = dStr;
                dayCol.setOnClickListener(new View.OnClickListener() {
                    @Override
                    public void onClick(View v) {
                        StreakCalendarDialog.show(v.getContext(), finalDate);
                    }
                });

                weekRow.addView(dayCol, new LinearLayout.LayoutParams(0, WC, 1.0f));

                cal.add(Calendar.DAY_OF_MONTH, 1);
            }
            container.addView(weekRow, LayoutHelper.createLinear(MP, WC));
        }

        public static String formatDateChip(String dateStr, boolean isRu) {
            if (TextUtils.isEmpty(dateStr)) return isRu ? "Дата" : "Date";
            try {
                String[] p = dateStr.split("-");
                int m = Integer.parseInt(p[1]) - 1;
                int d = Integer.parseInt(p[2]);
                String[] shortMonthsRu = new String[]{"янв", "фев", "мар", "апр", "мая", "июн", "июл", "авг", "сен", "окт", "ноя", "дек"};
                String[] shortMonthsEn = new String[]{"Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"};
                return d + " " + (isRu ? shortMonthsRu[m] : shortMonthsEn[m]);
            } catch (Exception ex) {
                return dateStr;
            }
        }

        private void updateTopSongs() {
            if (topSongsContainer == null) return;
            Context context = topSongsContainer.getContext();
            boolean isRu = isRussian();
            List<SongItem> topSongs;
            if (selectedSongsTab == SONGS_TAB_TODAY) {
                String today = getTodayDateStr();
                DayData td = StatsStore.getInstance().getDayData(today);
                topSongs = td != null ? td.getTopSongs(5) : new ArrayList<SongItem>();
            } else if (selectedSongsTab == SONGS_TAB_CUSTOM_DATE) {
                DayData td = StatsStore.getInstance().getDayData(selectedCustomDate);
                topSongs = td != null ? td.getTopSongs(5) : new ArrayList<SongItem>();
            } else {
                topSongs = StatsStore.getInstance().getTopSongsAllTime(5);
            }

            if (emptyTopSongsTv != null) {
                emptyTopSongsTv.setVisibility(topSongs.isEmpty() ? View.VISIBLE : View.GONE);
            }
            if (showAllSongsBtn != null) {
                showAllSongsBtn.setVisibility(topSongs.isEmpty() ? View.GONE : View.VISIBLE);
            }

            if (topSongs.isEmpty()) {
                topSongsContainer.removeAllViews();
                return;
            }

            int maxPlays = 1;
            for (SongItem s : topSongs) {
                int p = Math.max(s.playCount, s.listenTimeSec >= 20 ? 1 : 0);
                if (p > maxPlays) maxPlays = p;
            }

            if (topSongsContainer.getChildCount() == topSongs.size()) {
                boolean canReuse = true;
                for (int i = 0; i < topSongs.size(); i++) {
                    View v = topSongsContainer.getChildAt(i);
                    SongRowHolder h = (v != null && v.getTag() instanceof SongRowHolder) ? (SongRowHolder) v.getTag() : null;
                    if (h == null || !h.title.equals(topSongs.get(i).title) || !h.artist.equals(topSongs.get(i).artist)) {
                        canReuse = false;
                        break;
                    }
                }
                if (canReuse) {
                    for (int i = 0; i < topSongs.size(); i++) {
                        SongItem s = topSongs.get(i);
                        SongRowHolder h = (SongRowHolder) topSongsContainer.getChildAt(i).getTag();
                        h.bindSong(i, s, maxPlays, isRu, true, true);
                    }
                    return;
                }
            }

            topSongsContainer.removeAllViews();
            for (int i = 0; i < topSongs.size(); i++) {
                final SongItem s = topSongs.get(i);
                SongRowHolder holder = SongRowHolder.create(context, s.title, s.artist);
                holder.bindSong(i, s, maxPlays, isRu, true, true);
                View row = holder.root;

                final String fTitle = s.title;
                final String fArtist = s.artist;
                final long fDur = s.trackDurationSec;
                final Context fCtx = context;
                row.setOnClickListener(new View.OnClickListener() {
                    @Override
                    public void onClick(View v) {
                        showTrackStatsDialog(fTitle, fArtist, fDur, fCtx);
                    }
                });
                final SongItem finalSong = s;
                row.setOnLongClickListener(new View.OnLongClickListener() {
                    @Override
                    public boolean onLongClick(View v) {
                        showTrackOptions(MusicStatsActivity.this, v, finalSong, fCtx);
                        return true;
                    }
                });
                topSongsContainer.addView(row, LayoutHelper.createLinear(MP, WC));
            }
        }

        public static String formatSongSub(SongItem s, boolean isRu) {
            StringBuilder sb = new StringBuilder();
            if (s.playCount > 0) {
                sb.append(s.playCount).append(isRu ? " раз" : "x");
                if (s.listenTimeSec > 0) {
                    sb.append(" • ").append(formatTrackDuration(s.listenTimeSec));
                }
            } else {
                sb.append(formatTrackDuration(s.listenTimeSec));
            }
            int percent = calculateCompletionPercent(s.listenTimeSec, s.playCount, s.trackDurationSec);
            if (percent > 0) {
                sb.append(" • ").append(percent).append("%");
            }
            return sb.toString();
        }

        private void updateFavoriteArtists() {
            if (favoriteArtistsContainer == null) return;
            Context context = favoriteArtistsContainer.getContext();
            boolean isRu = isRussian();
            List<ArtistItem> artists;
            if (selectedArtistsTab == ARTISTS_TAB_MONTH) {
                Calendar nowCal = Calendar.getInstance();
                artists = StatsStore.getInstance().getTopArtistsForMonth(nowCal.get(Calendar.YEAR), nowCal.get(Calendar.MONTH), 5);
            } else {
                artists = StatsStore.getInstance().getTopArtists(5);
            }

            if (emptyFavoriteArtistsTv != null) {
                emptyFavoriteArtistsTv.setVisibility(artists.isEmpty() ? View.VISIBLE : View.GONE);
            }
            if (showAllArtistsBtn != null) {
                showAllArtistsBtn.setVisibility(artists.isEmpty() ? View.GONE : View.VISIBLE);
            }

            if (artists.isEmpty()) {
                favoriteArtistsContainer.removeAllViews();
                return;
            }

            long maxSec = 1;
            for (ArtistItem a : artists) {
                if (a.totalSeconds > maxSec) maxSec = a.totalSeconds;
            }

            if (favoriteArtistsContainer.getChildCount() == artists.size()) {
                boolean canReuse = true;
                for (int i = 0; i < artists.size(); i++) {
                    View v = favoriteArtistsContainer.getChildAt(i);
                    ArtistRowHolder h = (v != null && v.getTag() instanceof ArtistRowHolder) ? (ArtistRowHolder) v.getTag() : null;
                    if (h == null || !h.artist.equals(artists.get(i).artist)) {
                        canReuse = false;
                        break;
                    }
                }
                if (canReuse) {
                    for (int i = 0; i < artists.size(); i++) {
                        ArtistItem a = artists.get(i);
                        ArtistRowHolder h = (ArtistRowHolder) favoriteArtistsContainer.getChildAt(i).getTag();
                        h.bindArtist(i, a, maxSec, isRu, true, true);
                    }
                    return;
                }
            }

            favoriteArtistsContainer.removeAllViews();
            for (int i = 0; i < artists.size(); i++) {
                final ArtistItem a = artists.get(i);
                ArtistRowHolder holder = ArtistRowHolder.create(context, a.artist);
                holder.bindArtist(i, a, maxSec, isRu, true, true);
                final String finalArtistName = a.artist;
                holder.root.setOnClickListener(new View.OnClickListener() {
                    @Override
                    public void onClick(View v) {
                        showArtistStatsDialog(finalArtistName, v.getContext());
                    }
                });
                favoriteArtistsContainer.addView(holder.root, LayoutHelper.createLinear(MP, WC));
            }
        }

        private static String formatArtistSub(ArtistItem a, boolean isRu) {
            int trackCount = a.songsCount;
            if (isRu) {
                String trkStr = formatTracksCount(trackCount, true);
                if (a.totalTracks > 0) {
                    return trkStr + " • " + a.totalTracks + " прослуш.";
                }
                return trkStr;
            } else {
                String trkStr = formatTracksCount(trackCount, false);
                if (a.totalTracks > 0) {
                    return trkStr + " • " + a.totalTracks + " plays";
                }
                return trkStr;
            }
        }

        private void updateRecords() {
            boolean isRu = isRussian();
            int maxTracks = StatsStore.getInstance().getMaxDayTracks();
            String maxTracksDate = StatsStore.getInstance().getMaxDayTracksDate();
            long maxTime = StatsStore.getInstance().getMaxDaySeconds();
            String maxTimeDate = StatsStore.getInstance().getMaxDaySecondsDate();

            if (recordTracksValTv != null) {
                recordTracksValTv.setText(maxTracks > 0 ? formatTracksCount(maxTracks, isRu) : (isRu ? "Нет данных" : "No data"));
            }
            if (recordTracksDateTv != null) {
                recordTracksDateTv.setText(!TextUtils.isEmpty(maxTracksDate) ? formatRecordDate(maxTracksDate, isRu) : "—");
            }
            if (recordTimeValTv != null) {
                recordTimeValTv.setText(maxTime > 0 ? formatDuration(maxTime, isRu) : (isRu ? "Нет данных" : "No data"));
            }
            if (recordTimeDateTv != null) {
                recordTimeDateTv.setText(!TextUtils.isEmpty(maxTimeDate) ? formatRecordDate(maxTimeDate, isRu) : "—");
            }
        }

        private void updateAllTimeStats() {
            boolean isRu = isRussian();
            long totSec = StatsStore.getInstance().getTotalSeconds();
            int totTrk = StatsStore.getInstance().getTotalTracks();
            int totDays = StatsStore.getInstance().getActiveDaysCount();

            if (totalTimeValTv != null) {
                totalTimeValTv.setText(formatDuration(totSec, isRu));
            }
            if (totalTracksValTv != null) {
                totalTracksValTv.setText(String.valueOf(totTrk));
            }
            if (totalDaysValTv != null) {
                totalDaysValTv.setText(String.valueOf(totDays));
            }
        }
    }

    // =========================================================================
    // Chart Bar Model & Custom Canvas View
    // =========================================================================
    public static class ChartBarItem {
        public String label;
        public String fullDate;
        public float value;
        public String formattedValue;
        public boolean isToday;

        public ChartBarItem(String label, String fullDate, float value, String formattedValue, boolean isToday) {
            this.label = label;
            this.fullDate = fullDate;
            this.value = value;
            this.formattedValue = formattedValue;
            this.isToday = isToday;
        }
    }

    public static class StatsChartView extends View {
        private final List<ChartBarItem> items = new ArrayList<ChartBarItem>();
        private boolean isTimeMetric = true;
        private int selectedIndex = -1;

        private final Paint barPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
        private final Paint textPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
        private final Paint gridPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
        private final Paint tooltipPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
        private final RectF rectF = new RectF();

        public StatsChartView(Context context) {
            super(context);
            textPaint.setTextAlign(Paint.Align.CENTER);
            tooltipPaint.setColor(Color.parseColor("#DD202020"));
            gridPaint.setColor(Color.parseColor("#15000000"));
            gridPaint.setStrokeWidth(AndroidUtilities.dp(1));
        }

        private float touchDownX = 0;
        private float touchDownY = 0;

        public void setData(List<ChartBarItem> newItems, boolean isTime) {
            this.items.clear();
            this.items.addAll(newItems);
            this.isTimeMetric = isTime;
            if (this.selectedIndex >= this.items.size()) {
                this.selectedIndex = -1;
            }
            invalidate();
        }

        @Override
        public boolean onTouchEvent(MotionEvent event) {
            if (items.isEmpty()) return super.onTouchEvent(event);
            int action = event.getAction();
            float x = event.getX();
            float y = event.getY();

            if (action == MotionEvent.ACTION_DOWN) {
                touchDownX = x;
                touchDownY = y;
                int w = getWidth() - getPaddingLeft() - getPaddingRight();
                float barSlot = (float) w / items.size();
                int idx = (int) ((x - getPaddingLeft()) / barSlot);
                if (idx >= 0 && idx < items.size()) {
                    selectedIndex = idx;
                    invalidate();
                }
                getParent().requestDisallowInterceptTouchEvent(true);
                return true;
            } else if (action == MotionEvent.ACTION_MOVE) {
                float dx = Math.abs(x - touchDownX);
                float dy = Math.abs(y - touchDownY);
                if (dx > AndroidUtilities.dp(6) || dy > AndroidUtilities.dp(6)) {
                    int w = getWidth() - getPaddingLeft() - getPaddingRight();
                    float barSlot = (float) w / items.size();
                    int idx = (int) ((x - getPaddingLeft()) / barSlot);
                    if (idx >= 0 && idx < items.size()) {
                        if (selectedIndex != idx) {
                            selectedIndex = idx;
                            invalidate();
                        }
                    }
                }
                return true;
            } else if (action == MotionEvent.ACTION_UP) {
                float dx = Math.abs(x - touchDownX);
                float dy = Math.abs(y - touchDownY);
                int w = getWidth() - getPaddingLeft() - getPaddingRight();
                float barSlot = (float) w / items.size();
                int idx = (int) ((x - getPaddingLeft()) / barSlot);

                // If tapped the same bar again, toggle it off; otherwise keep selected
                if (dx < AndroidUtilities.dp(8) && dy < AndroidUtilities.dp(8)) {
                    if (idx < 0 || idx >= items.size()) {
                        selectedIndex = -1;
                    }
                }
                getParent().requestDisallowInterceptTouchEvent(false);
                invalidate();
                return true;
            } else if (action == MotionEvent.ACTION_CANCEL) {
                getParent().requestDisallowInterceptTouchEvent(false);
                return true;
            }
            return super.onTouchEvent(event);
        }

        @Override
        protected void onDraw(Canvas canvas) {
            super.onDraw(canvas);
            if (items.isEmpty()) return;

            int width = getWidth();
            int height = getHeight();
            int padLeft = AndroidUtilities.dp(12);
            int padRight = AndroidUtilities.dp(12);
            int padBottom = AndroidUtilities.dp(24);
            int padTop = AndroidUtilities.dp(30);

            float plotHeight = height - padTop - padBottom;
            float plotWidth = width - padLeft - padRight;

            float maxVal = 0.1f;
            for (ChartBarItem item : items) {
                if (item.value > maxVal) {
                    maxVal = item.value;
                }
            }

            // Draw horizontal grid lines (M3 outlineVariant)
            M3Palette pal = M3Palette.resolve(getContext());
            gridPaint.setColor((pal.outlineVariant & 0x00FFFFFF) | 0x80000000);
            float yBottom = height - padBottom;
            canvas.drawLine(padLeft, yBottom, width - padRight, yBottom, gridPaint);
            canvas.drawLine(padLeft, yBottom - plotHeight * 0.5f, width - padRight, yBottom - plotHeight * 0.5f, gridPaint);
            canvas.drawLine(padLeft, yBottom - plotHeight, width - padRight, yBottom - plotHeight, gridPaint);

            int n = items.size();
            float slotWidth = plotWidth / n;
            float barWidth = Math.max(AndroidUtilities.dp(4), Math.min(slotWidth * 0.65f, AndroidUtilities.dp(22)));

            int primaryColor = pal.primary;
            int inactiveColor = pal.surfaceContainerHighest;

            textPaint.setTextSize(AndroidUtilities.dp(10));
            textPaint.setTypeface(Typeface.DEFAULT);

            for (int i = 0; i < n; i++) {
                ChartBarItem item = items.get(i);
                float centerX = padLeft + (i + 0.5f) * slotWidth;

                float barH = (item.value / maxVal) * plotHeight;
                if (barH < AndroidUtilities.dp(3) && item.value > 0) {
                    barH = AndroidUtilities.dp(3);
                }

                float top = yBottom - barH;
                float left = centerX - barWidth * 0.5f;
                float right = centerX + barWidth * 0.5f;

                rectF.set(left, top, right, yBottom);

                if (i == selectedIndex || item.isToday) {
                    barPaint.setColor(primaryColor);
                } else if (item.value > 0) {
                    barPaint.setColor((primaryColor & 0x00FFFFFF) | 0x88000000);
                } else {
                    barPaint.setColor(inactiveColor);
                }

                float r = Math.min(barWidth * 0.5f, AndroidUtilities.dp(8));
                canvas.drawRoundRect(rectF, r, r, barPaint);

                // Bottom label
                if (!TextUtils.isEmpty(item.label)) {
                    textPaint.setColor(item.isToday ? primaryColor : pal.onSurfaceVariant);
                    textPaint.setTypeface(item.isToday ? Typeface.DEFAULT_BOLD : Typeface.DEFAULT);
                    canvas.drawText(item.label, centerX, height - AndroidUtilities.dp(6), textPaint);
                }

                // If bar is tall enough and few bars (week), draw value on top
                if (n <= 7 && item.value > 0 && selectedIndex == -1) {
                    textPaint.setColor(pal.onSurfaceVariant);
                    canvas.drawText(item.formattedValue, centerX, top - AndroidUtilities.dp(4), textPaint);
                }
            }

            // Draw Tooltip if touched (M3 capsule pill)
            if (selectedIndex >= 0 && selectedIndex < items.size()) {
                ChartBarItem item = items.get(selectedIndex);
                float centerX = padLeft + (selectedIndex + 0.5f) * slotWidth;

                String tipText = item.fullDate + ": " + item.formattedValue;
                textPaint.setTextSize(AndroidUtilities.dp(11));
                textPaint.setTypeface(Typeface.DEFAULT_BOLD);
                float textW = textPaint.measureText(tipText);
                float tipW = textW + AndroidUtilities.dp(18);
                float tipH = AndroidUtilities.dp(24);

                float tipLeft = centerX - tipW * 0.5f;
                if (tipLeft < padLeft) tipLeft = padLeft;
                if (tipLeft + tipW > width - padRight) tipLeft = width - padRight - tipW;
                float tipTop = AndroidUtilities.dp(3);

                rectF.set(tipLeft, tipTop, tipLeft + tipW, tipTop + tipH);
                tooltipPaint.setColor(pal.primaryContainer);
                canvas.drawRoundRect(rectF, tipH * 0.5f, tipH * 0.5f, tooltipPaint);

                textPaint.setColor(pal.onPrimaryContainer);
                canvas.drawText(tipText, rectF.centerX(), tipTop + AndroidUtilities.dp(16), textPaint);
            }
        }
    }

    // =========================================================================
    // Helpers: formatting & drawing
    // =========================================================================
    public static GradientDrawable createSquircleDrawable(int color, int radiusDp) {
        GradientDrawable gd = new GradientDrawable();
        gd.setColor(color);
        gd.setCornerRadius(AndroidUtilities.dp(radiusDp));
        return gd;
    }

    public static boolean isRussian() {
        int lang = Main.appLanguage;
        if (ApplicationLoader.applicationContext != null) {
            lang = ApplicationLoader.applicationContext
                    .getSharedPreferences("music_stats_prefs", 0)
                    .getInt("app_language", lang);
            Main.appLanguage = lang;
        }
        if (lang == 1) return true;
        if (lang == 2) return false;
        try {
            return LocaleController.getInstance().getCurrentLocale().getLanguage().startsWith("ru");
        } catch (Throwable ignored) {
            return Locale.getDefault().getLanguage().startsWith("ru");
        }
    }

    public static String getTodayDateStr() {
        return new SimpleDateFormat("yyyy-MM-dd", Locale.US).format(new Date());
    }

    public static String formatDuration(long totalSec, boolean isRu) {
        if (totalSec <= 0) {
            return isRu ? "0 мин" : "0 min";
        }
        long hours = totalSec / 3600L;
        long minutes = (totalSec % 3600L) / 60L;
        long seconds = totalSec % 60L;

        if (hours > 0) {
            if (isRu) {
                return hours + " ч " + minutes + " мин";
            } else {
                return hours + " h " + minutes + " min";
            }
        } else if (minutes > 0) {
            if (isRu) {
                return minutes + " мин " + seconds + " сек";
            } else {
                return minutes + " min " + seconds + " s";
            }
        } else {
            return seconds + (isRu ? " сек" : " s");
        }
    }

    public static String formatMinutesOnly(long totalSec, boolean isRu) {
        long m = totalSec / 60L;
        if (m >= 60) {
            float h = m / 60.0f;
            return String.format(Locale.US, "%.1f%s", h, isRu ? "ч" : "h");
        }
        return m + (isRu ? "м" : "m");
    }

    public static String formatTrackDuration(long sec) {
        long h = sec / 3600L;
        long m = (sec % 3600L) / 60L;
        long s = sec % 60L;
        if (h > 0) {
            return String.format(Locale.US, "%02d:%02d:%02d", h, m, s);
        }
        return String.format(Locale.US, "%02d:%02d", m, s);
    }

    public static String formatTracksCount(int count, boolean isRu) {
        if (!isRu) {
            return count + (count == 1 ? " track" : " tracks");
        }
        int rem100 = count % 100;
        int rem10 = count % 10;
        if (rem100 >= 11 && rem100 <= 19) {
            return count + " треков";
        }
        if (rem10 == 1) {
            return count + " трек";
        }
        if (rem10 >= 2 && rem10 <= 4) {
            return count + " трека";
        }
        return count + " треков";
    }

    public static String formatRecordDate(String dateStr, boolean isRu) {
        try {
            SimpleDateFormat parseSdf = new SimpleDateFormat("yyyy-MM-dd", Locale.US);
            Date d = parseSdf.parse(dateStr);
            SimpleDateFormat outSdf = new SimpleDateFormat(isRu ? "d MMMM yyyy г." : "MMMM d, yyyy", isRu ? Locale.forLanguageTag("ru") : Locale.US);
            return outSdf.format(d);
        } catch (Throwable ignored) {
            return dateStr;
        }
    }

    public static String capitalizeFirst(String s) {
        if (TextUtils.isEmpty(s)) return "";
        return Character.toUpperCase(s.charAt(0)) + s.substring(1);
    }

    public static GradientDrawable createPillDrawable(int color, int radiusPx) {
        GradientDrawable gd = new GradientDrawable();
        gd.setColor(color);
        gd.setCornerRadius(radiusPx);
        return gd;
    }

    public static int calculateCompletionPercent(long listenTimeSec, int playCount, long trackDurationSec) {
        if (trackDurationSec <= 0 || listenTimeSec <= 0) return 0;
        long divisor = (playCount > 0 ? (playCount * trackDurationSec) : trackDurationSec);
        return (int) Math.min(100, Math.round((listenTimeSec * 100.0f) / divisor));
    }

    public static boolean playSongInTelegram(SongItem song, Context context) {
        if (song == null) return false;
        long dId = song.dialogId;
        int mId = song.messageId;
        if (dId == 0L || mId == 0) {
            SongItem found = StatsStore.getInstance().findSongWithTelegramMessage(song.title, song.artist);
            if (found != null) {
                dId = found.dialogId;
                mId = found.messageId;
            }
        }
        if (dId != 0L && mId != 0) {
            try {
                int account = UserConfig.selectedAccount;
                Object msg = MessagesStorage.getInstance(account).getMessage(dId, (long) mId);
                if (msg == null) {
                    msg = MessagesStorage.getInstance(account).getMessage((long) mId, dId);
                }
                if (msg != null) {
                    MessageObject playMo = newMessageObjectCompat(account, msg, false, false);
                    boolean ok = playMo != null && MediaController.getInstance().playMessage(playMo);
                    if (ok) {
                        return true;
                    }
                }
            } catch (Throwable t) {
                FileLog.e(t);
            }
        }
        return false;
    }

    public static boolean playLocalAudioFile(File file, String title, String artist, long durationSec) {
        return CollectionPlayer.sendAndPlayInSavedMessages(file, title, artist, durationSec);
    }

    public static class CollectionPlayer {
        private static final List<SongItem> queue = new ArrayList<SongItem>();
        private static int currentIndex = -1;
        private static int activeCollectionType = -1;
        private static boolean autoPlayNext = true;
        private static boolean shuffleMode = false;

        private static int activeSavedAccount = -1;
        private static long activeSavedDialogId = 0L;
        private static int activeSavedMsgId = 0;
        private static String pendingAttachPath = null;
        private static long pendingSentAtMs = 0L;
        private static final Set<Integer> pendingDeleteLocalIds = new HashSet<Integer>();
        private static float lastObservedProgress = 0f;
        private static boolean ignoreNextReset = false;
        private static int observedAccount = -1;

        private static final NotificationCenter.NotificationCenterDelegate ncDelegate = new NotificationCenter.NotificationCenterDelegate() {
            @Override
            public void didReceivedNotification(int id, int account, Object... args) {
                if (id == NotificationCenter.didReceiveNewMessages) {
                    if (args != null && args.length >= 2 && args[0] instanceof Long && args[1] instanceof ArrayList) {
                        long did = (Long) args[0];
                        if (did == activeSavedDialogId && pendingAttachPath != null) {
                            @SuppressWarnings("unchecked")
                            ArrayList<MessageObject> arr = (ArrayList<MessageObject>) args[1];
                            long now = System.currentTimeMillis();
                            for (int i = arr.size() - 1; i >= 0; i--) {
                                MessageObject m = arr.get(i);
                                if (m == null || m.messageOwner == null) continue;
                                boolean pathMatch = pendingAttachPath.equals(m.messageOwner.attachPath);
                                boolean recentMusic = m.isMusic() && m.messageOwner.out && (now - pendingSentAtMs < 15000L);
                                if (pathMatch || recentMusic) {
                                    pendingAttachPath = null;
                                    activeSavedMsgId = m.getId();
                                    lastObservedProgress = 0f;
                                    ignoreNextReset = false;
                                    MediaController.getInstance().playMessage(m);
                                    notifyPlayerUiChanged();
                                    break;
                                }
                            }
                        }
                    }
                } else if (id == NotificationCenter.messageReceivedByServer) {
                    if (args != null && args.length >= 2 && args[0] instanceof Integer && args[1] instanceof Integer) {
                        int oldId = (Integer) args[0];
                        int newId = (Integer) args[1];
                        if (oldId == activeSavedMsgId && newId != 0) {
                            activeSavedMsgId = newId;
                        }
                        if (pendingDeleteLocalIds.remove(oldId) && newId != 0) {
                            deleteSavedMessageById(activeSavedAccount >= 0 ? activeSavedAccount : account, activeSavedDialogId, newId);
                        }
                    }
                } else if (id == NotificationCenter.messagePlayingProgressDidChanged) {
                    if (args != null && args.length >= 2 && args[0] instanceof Integer && args[1] instanceof Float) {
                        int msgId = (Integer) args[0];
                        float prog = (Float) args[1];
                        MessageObject playing = MediaController.getInstance().getPlayingMessageObject();
                        if ((activeSavedMsgId != 0 && msgId == activeSavedMsgId) || (playing != null && playing.getId() == msgId && isCurrentQueueSong(playing))) {
                            lastObservedProgress = prog;
                        }
                    }
                } else if (id == NotificationCenter.messagePlayingDidReset) {
                    if (args != null && args.length >= 1 && args[0] instanceof Integer) {
                        int msgId = (Integer) args[0];
                        boolean wasActiveSaved = (activeSavedMsgId != 0 && msgId == activeSavedMsgId);
                        if (wasActiveSaved) {
                            deleteActiveSavedMessage();
                        }
                        boolean shouldAdvance = !ignoreNextReset && autoPlayNext && lastObservedProgress >= 0.88f && !queue.isEmpty() && currentIndex >= 0;
                        ignoreNextReset = false;
                        lastObservedProgress = 0f;
                        if (shouldAdvance) {
                            AndroidUtilities.runOnUIThread(new Runnable() {
                                @Override
                                public void run() {
                                    playNext(ApplicationLoader.applicationContext);
                                }
                            });
                        } else {
                            notifyPlayerUiChanged();
                        }
                    }
                } else if (id == NotificationCenter.messagePlayingPlayStateChanged) {
                    notifyPlayerUiChanged();
                }
            }
        };

        private static boolean isCurrentQueueSong(MessageObject mo) {
            if (mo == null || currentIndex < 0 || currentIndex >= queue.size()) return false;
            SongItem s = queue.get(currentIndex);
            if (s == null || TextUtils.isEmpty(s.title)) return false;
            String t = mo.getMusicTitle();
            return t != null && t.trim().equalsIgnoreCase(s.title.trim());
        }

        private static void ensureObserver(final int account) {
            if (observedAccount == account) return;
            if (observedAccount >= 0) {
                try {
                    NotificationCenter prev = NotificationCenter.getInstance(observedAccount);
                    prev.removeObserver(ncDelegate, NotificationCenter.didReceiveNewMessages);
                    prev.removeObserver(ncDelegate, NotificationCenter.messageReceivedByServer);
                    prev.removeObserver(ncDelegate, NotificationCenter.messagePlayingProgressDidChanged);
                    prev.removeObserver(ncDelegate, NotificationCenter.messagePlayingDidReset);
                    prev.removeObserver(ncDelegate, NotificationCenter.messagePlayingPlayStateChanged);
                } catch (Throwable ignored) {}
            }
            observedAccount = account;
            try {
                NotificationCenter nc = NotificationCenter.getInstance(account);
                nc.addObserver(ncDelegate, NotificationCenter.didReceiveNewMessages);
                nc.addObserver(ncDelegate, NotificationCenter.messageReceivedByServer);
                nc.addObserver(ncDelegate, NotificationCenter.messagePlayingProgressDidChanged);
                nc.addObserver(ncDelegate, NotificationCenter.messagePlayingDidReset);
                nc.addObserver(ncDelegate, NotificationCenter.messagePlayingPlayStateChanged);
            } catch (Throwable ignored) {}
        }

        public static void unregisterObserver() {
            if (observedAccount >= 0) {
                try {
                    NotificationCenter prev = NotificationCenter.getInstance(observedAccount);
                    prev.removeObserver(ncDelegate, NotificationCenter.didReceiveNewMessages);
                    prev.removeObserver(ncDelegate, NotificationCenter.messageReceivedByServer);
                    prev.removeObserver(ncDelegate, NotificationCenter.messagePlayingProgressDidChanged);
                    prev.removeObserver(ncDelegate, NotificationCenter.messagePlayingDidReset);
                    prev.removeObserver(ncDelegate, NotificationCenter.messagePlayingPlayStateChanged);
                } catch (Throwable ignored) {}
                observedAccount = -1;
            }
        }

        private static void deleteSavedMessageById(int account, long dialogId, int msgId) {
            if (msgId == 0 || dialogId == 0L) return;
            if (msgId < 0) {
                pendingDeleteLocalIds.add(msgId);
                return;
            }
            try {
                ArrayList<Integer> ids = new ArrayList<Integer>();
                ids.add(msgId);
                MessagesController.getInstance(account).deleteMessages(ids, null, null, dialogId, 0, true, 0);
            } catch (Throwable t) {
                FileLog.e(t);
            }
        }

        public static void deleteActiveSavedMessage() {
            if (activeSavedMsgId != 0 && activeSavedDialogId != 0L && activeSavedAccount >= 0) {
                int idToDelete = activeSavedMsgId;
                activeSavedMsgId = 0;
                deleteSavedMessageById(activeSavedAccount, activeSavedDialogId, idToDelete);
            }
        }

        public static boolean sendAndPlayInSavedMessages(final File file, final String title, final String artist, final long durationSec) {
            if (file == null || !file.exists() || file.length() < 1000) return false;
            try {
                final int account = UserConfig.selectedAccount;
                final long savedDialogId = UserConfig.getInstance(account).getClientUserId();
                if (savedDialogId == 0L) return false;

                AndroidUtilities.runOnUIThread(new Runnable() {
                    @Override
                    public void run() {
                        try {
                            ensureObserver(account);
                            if (activeSavedMsgId != 0) {
                                ignoreNextReset = true;
                                deleteActiveSavedMessage();
                            }

                            Object msg = newTlInstanceCompat("org.telegram.tgnet.TLRPC$TL_message", "org.telegram.tlgen.TLGen_Message_message");
                            if (msg == null) return;
                            setFieldCompat(msg, "id", Integer.valueOf(-(int) ((System.currentTimeMillis() % 1000000L) + 1)));
                            setFieldCompat(msg, "dialog_id", Long.valueOf(savedDialogId));
                            Object peer = newTlInstanceCompat("org.telegram.tlgen.TLGen_Peer_peerUser", "org.telegram.tgnet.TLRPC$TL_peerUser");
                            if (peer != null) setFieldCompat(peer, "user_id", Long.valueOf(savedDialogId));
                            setFieldCompat(msg, "peer_id", peer);
                            Object from = newTlInstanceCompat("org.telegram.tlgen.TLGen_Peer_peerUser", "org.telegram.tgnet.TLRPC$TL_peerUser");
                            if (from != null) setFieldCompat(from, "user_id", Long.valueOf(savedDialogId));
                            setFieldCompat(msg, "from_id", from);
                            setFieldCompat(msg, "date", Integer.valueOf((int) (System.currentTimeMillis() / 1000L)));
                            setFieldCompat(msg, "out", Boolean.TRUE);
                            setFieldCompat(msg, "message", "");

                            Object media = newTlInstanceCompat("org.telegram.tgnet.TLRPC$TL_messageMediaDocument", "org.telegram.tlgen.TLGen_MessageMedia_messageMediaDocument");
                            Object doc = newTlInstanceCompat("org.telegram.tgnet.TLRPC$TL_document", "org.telegram.tlgen.TLGen_Document_document");
                            if (doc != null) {
                                setFieldCompat(doc, "id", Long.valueOf(0L));
                                setFieldCompat(doc, "mime_type", "audio/mpeg");
                                setFieldCompat(doc, "size", Long.valueOf(file.length()));
                                setFieldCompat(doc, "dc_id", Integer.valueOf(1));
                                Object attrsObj = getFieldCompat(doc, "attributes");
                                @SuppressWarnings({"rawtypes", "unchecked"})
                                List attrs = attrsObj instanceof List ? (List) attrsObj : null;
                                Object attr = newTlInstanceCompat("org.telegram.tgnet.TLRPC$TL_documentAttributeAudio", "org.telegram.tlgen.TLGen_DocumentAttribute_documentAttributeAudio");
                                if (attr != null && attrs != null) {
                                    setFieldCompat(attr, "title", !TextUtils.isEmpty(title) ? title : "Track");
                                    setFieldCompat(attr, "performer", !TextUtils.isEmpty(artist) ? artist : "Artist");
                                    setFieldCompat(attr, "duration", Integer.valueOf((int) Math.max(1, durationSec)));
                                    attrs.add(attr);
                                }
                                Object fnAttr = newTlInstanceCompat("org.telegram.tgnet.TLRPC$TL_documentAttributeFilename", "org.telegram.tlgen.TLGen_DocumentAttribute_documentAttributeFilename");
                                if (fnAttr != null && attrs != null) {
                                    setFieldCompat(fnAttr, "file_name", file.getName());
                                    attrs.add(fnAttr);
                                }
                            }
                            if (media != null) setFieldCompat(media, "document", doc);
                            setFieldCompat(msg, "media", media);
                            setFieldCompat(msg, "attachPath", file.getAbsolutePath());

                            MessageObject mo = newMessageObjectCompat(account, msg, false, false);
                            if (mo == null) return;
                            ArrayList<MessageObject> list = new ArrayList<MessageObject>();
                            list.add(mo);

                            pendingAttachPath = file.getAbsolutePath();
                            pendingSentAtMs = System.currentTimeMillis();
                            activeSavedAccount = account;
                            activeSavedDialogId = savedDialogId;

                            AccountInstance ai = AccountInstance.getInstance(account);
                            Method bestMethod = null;
                            for (Method m : SendMessagesHelper.class.getMethods()) {
                                if ("prepareSendingAudioDocuments".equals(m.getName())) {
                                    Class<?>[] types = m.getParameterTypes();
                                    if (types.length >= 15 && types[0] == AccountInstance.class && types[1] == ArrayList.class) {
                                        if (bestMethod == null || types.length < bestMethod.getParameterTypes().length) {
                                            bestMethod = m;
                                        }
                                    }
                                }
                            }
                            if (bestMethod != null) {
                                Class<?>[] types = bestMethod.getParameterTypes();
                                Object[] args = new Object[types.length];
                                args[0] = ai;
                                args[1] = list;
                                int longIdx = 0;
                                for (int i = 2; i < types.length; i++) {
                                    if (types[i] == CharSequence.class) {
                                        args[i] = "";
                                    } else if (types[i] == long.class) {
                                        args[i] = (longIdx == 0) ? savedDialogId : 0L;
                                        longIdx++;
                                    } else if (types[i] == boolean.class) {
                                        args[i] = false;
                                    } else if (types[i] == int.class) {
                                        args[i] = 0;
                                    } else {
                                        args[i] = null;
                                    }
                                }
                                bestMethod.invoke(null, args);
                            }
                        } catch (Throwable t) {
                            FileLog.e(t);
                        }
                    }
                });
                return true;
            } catch (Throwable t) {
                FileLog.e(t);
                return false;
            }
        }

        public static void setQueue(List<SongItem> songs, int collectionType) {
            queue.clear();
            if (songs != null) {
                queue.addAll(songs);
            }
            activeCollectionType = collectionType;
            if (currentIndex >= queue.size()) {
                currentIndex = queue.isEmpty() ? -1 : 0;
            }
        }

        public static void playQueueAt(List<SongItem> songs, int index, int collectionType, Context context) {
            if (songs == null || songs.isEmpty()) return;
            setQueue(songs, collectionType);
            if (index < 0 || index >= queue.size()) index = 0;
            currentIndex = index;
            ensureObserver(UserConfig.selectedAccount);
            ignoreNextReset = (MediaController.getInstance().getPlayingMessageObject() != null);
            lastObservedProgress = 0f;
            playOrHandleTrack(queue.get(currentIndex), context != null ? context : ApplicationLoader.applicationContext);
            notifyPlayerUiChanged();
        }

        public static void playNext(Context context) {
            if (queue.isEmpty()) return;
            if (shuffleMode && queue.size() > 1) {
                int nextIdx = new java.util.Random().nextInt(queue.size());
                if (nextIdx == currentIndex) {
                    nextIdx = (currentIndex + 1) % queue.size();
                }
                currentIndex = nextIdx;
            } else {
                currentIndex = (currentIndex + 1) % queue.size();
            }
            ensureObserver(UserConfig.selectedAccount);
            ignoreNextReset = (MediaController.getInstance().getPlayingMessageObject() != null);
            lastObservedProgress = 0f;
            playOrHandleTrack(queue.get(currentIndex), context != null ? context : ApplicationLoader.applicationContext);
            notifyPlayerUiChanged();
        }

        public static void playPrev(Context context) {
            if (queue.isEmpty()) return;
            if (currentIndex <= 0) {
                currentIndex = queue.size() - 1;
            } else {
                currentIndex--;
            }
            ensureObserver(UserConfig.selectedAccount);
            ignoreNextReset = (MediaController.getInstance().getPlayingMessageObject() != null);
            lastObservedProgress = 0f;
            playOrHandleTrack(queue.get(currentIndex), context != null ? context : ApplicationLoader.applicationContext);
            notifyPlayerUiChanged();
        }

        public static void togglePlayPause(List<SongItem> fallbackSongs, int collectionType, Context context) {
            MessageObject playing = MediaController.getInstance().getPlayingMessageObject();
            if (playing != null && (isCurrentQueueSong(playing) || (activeSavedMsgId != 0 && playing.getId() == activeSavedMsgId))) {
                if (MediaController.getInstance().isMessagePaused()) {
                    MediaController.getInstance().playMessage(playing);
                } else {
                    MediaController.getInstance().pauseMessage(playing);
                }
                notifyPlayerUiChanged();
                return;
            }
            if (queue.isEmpty() && fallbackSongs != null && !fallbackSongs.isEmpty()) {
                int startIdx = shuffleMode ? new java.util.Random().nextInt(fallbackSongs.size()) : 0;
                playQueueAt(fallbackSongs, startIdx, collectionType, context);
            } else if (!queue.isEmpty()) {
                int idx = currentIndex >= 0 && currentIndex < queue.size() ? currentIndex : 0;
                playQueueAt(queue, idx, activeCollectionType >= 0 ? activeCollectionType : collectionType, context);
            }
        }

        public static SongItem getCurrentSong() {
            if (currentIndex >= 0 && currentIndex < queue.size()) {
                return queue.get(currentIndex);
            }
            return null;
        }

        public static int getCurrentIndex() { return currentIndex; }
        public static int getQueueSize() { return queue.size(); }
        public static boolean isAutoPlayNext() { return autoPlayNext; }
        public static void toggleAutoPlayNext() { autoPlayNext = !autoPlayNext; notifyPlayerUiChanged(); }
        public static boolean isShuffleMode() { return shuffleMode; }
        public static void toggleShuffleMode() { shuffleMode = !shuffleMode; notifyPlayerUiChanged(); }

        private static void notifyPlayerUiChanged() {
            AndroidUtilities.runOnUIThread(new Runnable() {
                @Override
                public void run() {
                    if (FullCollectionActivity.currentRef != null) {
                        FullCollectionActivity act = FullCollectionActivity.currentRef.get();
                        if (act != null && act.updateListRunnable != null) {
                            act.updateListRunnable.run();
                        }
                    }
                }
            });
        }
    }

    private static final Set<String> downloadingTrackKeys = Collections.synchronizedSet(new HashSet<String>());

    public static String httpGet(String urlStr, String token) {
        InputStream is = null;
        try {
            URL url = new URL(urlStr);
            HttpURLConnection conn = (HttpURLConnection) url.openConnection();
            conn.setRequestMethod("GET");
            conn.setConnectTimeout(12000);
            conn.setReadTimeout(18000);
            if (!TextUtils.isEmpty(token)) {
                String clean = token.trim();
                if (!clean.toLowerCase().startsWith("oauth ")) {
                    clean = "OAuth " + clean;
                }
                conn.setRequestProperty("Authorization", clean);
            }
            conn.setRequestProperty("User-Agent", "YandexMusic/2024.08.1 (Android; Pixel 7)");
            conn.setRequestProperty("Accept", "application/json");
            int code = conn.getResponseCode();
            if (code >= 200 && code < 300) {
                is = conn.getInputStream();
                ByteArrayOutputStream baos = new ByteArrayOutputStream();
                byte[] buf = new byte[8192];
                int len;
                while ((len = is.read(buf)) != -1) {
                    baos.write(buf, 0, len);
                }
                return new String(baos.toByteArray(), "UTF-8");
            } else {
                FileLog.e("httpGet code=" + code + " for " + urlStr);
            }
        } catch (Throwable t) {
            FileLog.e(t);
        } finally {
            try { if (is != null) is.close(); } catch (Exception ignored) {}
        }
        return null;
    }

    public static void downloadFile(String urlStr, File destFile) throws Exception {
        InputStream is = null;
        FileOutputStream fos = null;
        try {
            URL url = new URL(urlStr);
            HttpURLConnection conn = (HttpURLConnection) url.openConnection();
            conn.setConnectTimeout(15000);
            conn.setReadTimeout(30000);
            conn.setInstanceFollowRedirects(true);
            conn.setRequestProperty("User-Agent", "YandexMusic/2024.08.1 (Android; Pixel 7)");
            int code = conn.getResponseCode();
            if (code == 301 || code == 302 || code == 303 || code == 307 || code == 308) {
                String loc = conn.getHeaderField("Location");
                if (!TextUtils.isEmpty(loc)) {
                    conn.disconnect();
                    url = new URL(loc);
                    conn = (HttpURLConnection) url.openConnection();
                    conn.setConnectTimeout(15000);
                    conn.setReadTimeout(30000);
                    conn.setRequestProperty("User-Agent", "YandexMusic/2024.08.1 (Android; Pixel 7)");
                }
            }
            is = conn.getInputStream();
            fos = new FileOutputStream(destFile);
            byte[] buf = new byte[16384];
            int len;
            while ((len = is.read(buf)) != -1) {
                fos.write(buf, 0, len);
            }
        } finally {
            try { if (is != null) is.close(); } catch (Exception ignored) {}
            try { if (fos != null) fos.close(); } catch (Exception ignored) {}
        }
    }

    public static String extractXmlTag(String xml, String tag) {
        if (TextUtils.isEmpty(xml)) return "";
        String start = "<" + tag + ">";
        String end = "</" + tag + ">";
        int s = xml.indexOf(start);
        if (s == -1) return "";
        int e = xml.indexOf(end, s);
        if (e == -1) return "";
        return xml.substring(s + start.length(), e).trim();
    }

    public static String md5Hex(String s) {
        try {
            MessageDigest md = MessageDigest.getInstance("MD5");
            byte[] digest = md.digest(s.getBytes("UTF-8"));
            StringBuilder sb = new StringBuilder();
            for (byte b : digest) {
                sb.append(String.format("%02x", b & 0xff));
            }
            return sb.toString();
        } catch (Exception e) {
            return "";
        }
    }

    private static String normalizeString(String s) {
        if (s == null) return "";
        String t = s.toLowerCase(Locale.US);
        t = t.replaceAll("[\\(\\[\\{][^\\)\\]\\}]*[\\)\\]\\}]", " ");
        t = t.replaceAll("[^a-zA-Z0-9а-яА-ЯёЁ]+", " ");
        return t.trim();
    }

    private static Set<String> getWordsSet(String s) {
        Set<String> set = new HashSet<String>();
        if (s == null || s.isEmpty()) return set;
        String[] parts = s.split("\\s+");
        for (String p : parts) {
            if (!p.isEmpty()) set.add(p);
        }
        return set;
    }

    private static int countOverlap(Set<String> a, Set<String> b) {
        if (a == null || b == null || a.isEmpty() || b.isEmpty()) return 0;
        int count = 0;
        for (String s : a) {
            if (b.contains(s)) count++;
        }
        return count;
    }

    public static JSONObject findBestMatchingTrack(JSONArray results, String targetTitle, String targetArtist, long targetDurSec) {
        if (results == null || results.length() == 0) return null;
        JSONObject bestObj = null;
        int bestScore = Integer.MIN_VALUE;

        String normTargetTitle = normalizeString(targetTitle);
        String normTargetArtist = normalizeString(targetArtist);
        String targetCombo = ((targetTitle != null ? targetTitle : "") + " " + (targetArtist != null ? targetArtist : "")).toLowerCase(Locale.US);

        for (int i = 0; i < results.length(); i++) {
            JSONObject trk = results.optJSONObject(i);
            if (trk == null) continue;

            String candTitle = trk.optString("title", "");
            String candVersion = trk.optString("version", "");
            String candFullTitle = (candTitle + " " + candVersion).trim();
            String normCandTitle = normalizeString(candTitle);
            String normCandFullTitle = normalizeString(candFullTitle);

            JSONArray artistsArr = trk.optJSONArray("artists");
            StringBuilder candArtistsSb = new StringBuilder();
            if (artistsArr != null) {
                for (int a = 0; a < artistsArr.length(); a++) {
                    JSONObject aObj = artistsArr.optJSONObject(a);
                    if (aObj != null) {
                        candArtistsSb.append(aObj.optString("name", "")).append(" ");
                    }
                }
            }
            String candArtistsStr = candArtistsSb.toString().trim();
            String normCandArtists = normalizeString(candArtistsStr);
            long candDurSec = trk.optLong("durationMs", 0L) / 1000L;

            int score = 0;

            // 1. Title matching
            if (!normTargetTitle.isEmpty() && normTargetTitle.equals(normCandTitle)) {
                score += 120;
            } else if (!normTargetTitle.isEmpty() && normTargetTitle.equals(normCandFullTitle)) {
                score += 100;
            } else if (!normTargetTitle.isEmpty() && normCandFullTitle.contains(normTargetTitle)) {
                score += 70;
            } else if (!normCandTitle.isEmpty() && normTargetTitle.contains(normCandTitle)) {
                score += 50;
            } else {
                Set<String> tWords = getWordsSet(normTargetTitle);
                Set<String> cWords = getWordsSet(normCandFullTitle);
                int overlap = countOverlap(tWords, cWords);
                if (!tWords.isEmpty() && overlap == tWords.size()) {
                    score += 60;
                } else if (overlap > 0) {
                    score += 25 * overlap;
                } else {
                    score -= 150;
                }
            }

            // 2. Artist matching
            if (!normTargetArtist.isEmpty() && !normCandArtists.isEmpty()) {
                if (normTargetArtist.equals(normCandArtists)) {
                    score += 120;
                } else if (normCandArtists.contains(normTargetArtist) || normTargetArtist.contains(normCandArtists)) {
                    score += 90;
                } else {
                    Set<String> tArtWords = getWordsSet(normTargetArtist);
                    Set<String> cArtWords = getWordsSet(normCandArtists);
                    int artOverlap = countOverlap(tArtWords, cArtWords);
                    if (artOverlap > 0) {
                        score += 35 * artOverlap;
                    } else {
                        score -= 120;
                    }
                }
            }

            // 3. Penalties for unwanted covers, tributes, karaoke
            String candCombo = (candFullTitle + " " + candArtistsStr).toLowerCase(Locale.US);
            String[] severePenalties = new String[]{"cover", "tribute", "karaoke", "originally performed", "tribute version"};
            for (String p : severePenalties) {
                if (candCombo.contains(p) && !targetCombo.contains(p)) {
                    score -= 150;
                }
            }
            String[] mildPenalties = new String[]{"remix", "live", "instrumental", "acoustic", "slowed", "reverb"};
            for (String p : mildPenalties) {
                if (candCombo.contains(p) && !targetCombo.contains(p)) {
                    score -= 40;
                }
            }

            // 4. Duration match
            if (targetDurSec > 0 && candDurSec > 0) {
                long diff = Math.abs(targetDurSec - candDurSec);
                if (diff <= 3) {
                    score += 50;
                } else if (diff <= 10) {
                    score += 30;
                } else if (diff <= 25) {
                    score += 10;
                } else if (diff > 60) {
                    score -= 60;
                } else if (diff > 120) {
                    score -= 120;
                }
            }

            // 5. Availability bonus
            if (trk.optBoolean("available", true)) {
                score += 20;
            }

            score -= (i * 2);

            if (score > bestScore) {
                bestScore = score;
                bestObj = trk;
            }
        }
        if (bestScore < 70) {
            return null;
        }
        return bestObj;
    }

    public static List<JSONObject> fetchYmTracksUniversal(String query, String ymToken) {
        List<JSONObject> list = new ArrayList<JSONObject>();
        if (TextUtils.isEmpty(query)) return list;
        Set<String> seenIds = new HashSet<String>();
        try {
            String searchUrl = "https://api.music.yandex.net/search?text=" + Uri.encode(query.trim()) + "&type=all&page=0";
            String jsonResp = httpGet(searchUrl, ymToken);
            if (!TextUtils.isEmpty(jsonResp)) {
                JSONObject root = new JSONObject(jsonResp);
                JSONObject result = root.optJSONObject("result");
                if (result != null) {
                    // 1. Direct tracks
                    JSONObject tracksObj = result.optJSONObject("tracks");
                    JSONArray tracksArr = tracksObj != null ? tracksObj.optJSONArray("results") : null;
                    if (tracksArr != null) {
                        for (int i = 0; i < tracksArr.length(); i++) {
                            JSONObject trk = tracksArr.optJSONObject(i);
                            if (trk != null) {
                                String id = trk.optString("id");
                                if (!TextUtils.isEmpty(id) && !seenIds.contains(id)) {
                                    seenIds.add(id);
                                    list.add(trk);
                                }
                            }
                        }
                    }

                    // 2. Best result
                    JSONObject best = result.optJSONObject("best");
                    if (best != null) {
                        String bType = best.optString("type");
                        JSONObject bRes = best.optJSONObject("result");
                        if (bRes != null) {
                            if ("track".equalsIgnoreCase(bType)) {
                                String id = bRes.optString("id");
                                if (!TextUtils.isEmpty(id) && !seenIds.contains(id)) {
                                    seenIds.add(id);
                                    list.add(0, bRes);
                                }
                            } else if ("album".equalsIgnoreCase(bType)) {
                                long aid = bRes.optLong("id", 0L);
                                if (aid > 0) {
                                    fetchAlbumTracks(aid, ymToken, seenIds, list);
                                }
                            }
                        }
                    }

                    // 3. Albums (especially singles)
                    JSONObject albumsObj = result.optJSONObject("albums");
                    JSONArray albumsArr = albumsObj != null ? albumsObj.optJSONArray("results") : null;
                    if (albumsArr != null) {
                        for (int i = 0; i < Math.min(albumsArr.length(), 4); i++) {
                            JSONObject alb = albumsArr.optJSONObject(i);
                            if (alb != null) {
                                long aid = alb.optLong("id", 0L);
                                if (aid > 0 && list.size() < 12) {
                                    fetchAlbumTracks(aid, ymToken, seenIds, list);
                                }
                            }
                        }
                    }
                }
            }
        } catch (Throwable t) {
            FileLog.e(t);
        }
        return list;
    }

    private static void fetchAlbumTracks(long aid, String ymToken, Set<String> seenIds, List<JSONObject> list) {
        try {
            String aUrl = "https://api.music.yandex.net/albums/" + aid + "/with-tracks";
            String aResp = httpGet(aUrl, ymToken);
            if (!TextUtils.isEmpty(aResp)) {
                JSONObject aRoot = new JSONObject(aResp);
                JSONObject aRes = aRoot.optJSONObject("result");
                JSONArray vols = aRes != null ? aRes.optJSONArray("volumes") : null;
                if (vols != null) {
                    for (int v = 0; v < vols.length(); v++) {
                        JSONArray vol = vols.optJSONArray(v);
                        if (vol != null) {
                            for (int t = 0; t < vol.length(); t++) {
                                JSONObject trk = vol.optJSONObject(t);
                                if (trk != null) {
                                    String id = trk.optString("id");
                                    if (!TextUtils.isEmpty(id) && !seenIds.contains(id)) {
                                        seenIds.add(id);
                                        list.add(trk);
                                    }
                                }
                            }
                        }
                    }
                }
            }
        } catch (Throwable ignored) {}
    }

    public static void downloadAndPlayYmTrack(final SongItem s, final String ymToken, final File targetFile, final Context context) {
        final String trackKey = (s.artist + " - " + s.title).trim();
        final boolean isRu = isRussian();

        if (downloadingTrackKeys.contains(trackKey)) {
            Toast.makeText(context, isRu ? "Трек уже загружается..." : "Track is already downloading...", Toast.LENGTH_SHORT).show();
            return;
        }
        downloadingTrackKeys.add(trackKey);
        Toast.makeText(context, isRu ? "⏳ Загрузка трека из Яндекс Музыки..." : "⏳ Loading track from Yandex Music...", Toast.LENGTH_SHORT).show();

        new Thread(new Runnable() {
            @Override
            public void run() {
                boolean success = false;
                try {
                    String trackId = s.sourceId;
                    if (TextUtils.isEmpty(trackId)) {
                        trackId = StatsStore.getInstance().findSongSourceId(s.title, s.artist);
                    }
                    if (!TextUtils.isEmpty(trackId) && trackId.startsWith("ym_")) {
                        String[] parts = trackId.split("_");
                        if (parts.length >= 3 && parts[2].matches("^\\d+.*")) {
                            trackId = parts[2];
                        }
                    }
                    if (!TextUtils.isEmpty(trackId) && trackId.contains(":")) {
                        trackId = trackId.split(":")[0];
                    }
                    if (!TextUtils.isEmpty(trackId) && !trackId.matches("^\\d+$")) {
                        trackId = null;
                    }

                    if (TextUtils.isEmpty(trackId)) {
                        String cleanTitle = (s.title != null ? s.title : "").replaceAll("[\\(\\[\\{][^\\)\\]\\}]*[\\)\\]\\}]", "").trim();
                        String firstArtist = "";
                        if (!TextUtils.isEmpty(s.artist)) {
                            String[] aParts = s.artist.split("[,&;/]|\\bfeat\\.?\\b|\\bft\\.?\\b");
                            if (aParts.length > 0) {
                                firstArtist = aParts[0].trim();
                            }
                        }

                        JSONObject bestTrk = null;

                        // Try 1: primary artist + clean title
                        if (!TextUtils.isEmpty(firstArtist) && !TextUtils.isEmpty(cleanTitle)) {
                            String q1 = (firstArtist + " " + cleanTitle).replaceAll("[,;]", " ").replaceAll("\\s+", " ").trim();
                            List<JSONObject> cands1 = fetchYmTracksUniversal(q1, ymToken);
                            if (!cands1.isEmpty()) {
                                JSONArray arr = new JSONArray(cands1);
                                bestTrk = findBestMatchingTrack(arr, s.title, s.artist, s.trackDurationSec);
                            }
                        }

                        // Try 2: full artist + full title
                        if (bestTrk == null) {
                            String q2 = ((s.artist != null ? s.artist : "") + " " + (s.title != null ? s.title : "")).replaceAll("[,;]", " ").replaceAll("\\s+", " ").trim();
                            List<JSONObject> cands2 = fetchYmTracksUniversal(q2, ymToken);
                            if (!cands2.isEmpty()) {
                                JSONArray arr = new JSONArray(cands2);
                                bestTrk = findBestMatchingTrack(arr, s.title, s.artist, s.trackDurationSec);
                            }
                        }

                        // Try 3: clean title only
                        if (bestTrk == null && !TextUtils.isEmpty(cleanTitle)) {
                            List<JSONObject> cands3 = fetchYmTracksUniversal(cleanTitle, ymToken);
                            if (!cands3.isEmpty()) {
                                JSONArray arr = new JSONArray(cands3);
                                bestTrk = findBestMatchingTrack(arr, s.title, s.artist, s.trackDurationSec);
                            }
                        }

                        if (bestTrk != null) {
                            trackId = bestTrk.optString("id");
                        }
                    }

                    if (!TextUtils.isEmpty(trackId)) {
                        s.sourceId = trackId;
                        s.trackUrl = "https://music.yandex.ru/track/" + trackId;
                        try {
                            StatsStore.getInstance().updateSongLink(s.title, s.artist, trackId, s.trackUrl, s.dialogId, s.messageId);
                        } catch (Throwable ignored) {}
                    }

                    if (TextUtils.isEmpty(trackId)) {
                        AndroidUtilities.runOnUIThread(new Runnable() {
                            @Override
                            public void run() {
                                downloadingTrackKeys.remove(trackKey);
                                Toast.makeText(context, isRu ? "Трек не найден в Яндекс Музыке" : "Track not found in Yandex Music", Toast.LENGTH_SHORT).show();
                                showTrackOptions(null, null, s, context);
                            }
                        });
                        return;
                    }

                    String infoUrl = "https://api.music.yandex.net/tracks/" + trackId + "/download-info";
                    String infoResp = httpGet(infoUrl, ymToken);
                    if (TextUtils.isEmpty(infoResp)) throw new Exception("Empty download-info");

                    JSONObject infoRoot = new JSONObject(infoResp);
                    JSONArray infoArr = infoRoot.optJSONArray("result");
                    if (infoArr == null || infoArr.length() == 0) throw new Exception("No download info results");

                    String bestDownloadUrl = null;
                    int maxBitrate = 0;
                    for (int i = 0; i < infoArr.length(); i++) {
                        JSONObject obj = infoArr.getJSONObject(i);
                        if ("mp3".equalsIgnoreCase(obj.optString("codec"))) {
                            int br = obj.optInt("bitrateInKbps", 0);
                            if (br >= maxBitrate) {
                                maxBitrate = br;
                                bestDownloadUrl = obj.optString("downloadInfoUrl");
                            }
                        }
                    }
                    if (TextUtils.isEmpty(bestDownloadUrl)) {
                        bestDownloadUrl = infoArr.getJSONObject(0).optString("downloadInfoUrl");
                    }

                    String xmlResp = httpGet(bestDownloadUrl, ymToken);
                    String host = extractXmlTag(xmlResp, "host");
                    String path = extractXmlTag(xmlResp, "path");
                    String ts = extractXmlTag(xmlResp, "ts");
                    String saltVal = extractXmlTag(xmlResp, "s");

                    if (TextUtils.isEmpty(host) || TextUtils.isEmpty(path) || TextUtils.isEmpty(ts) || TextUtils.isEmpty(saltVal)) {
                        throw new Exception("Invalid download XML");
                    }

                    String secretSalt = "XGRaBW9FXlekgb0rPuRange";
                    String pathWithoutSlash = path.startsWith("/") ? path.substring(1) : path;
                    String sign = md5Hex(secretSalt + pathWithoutSlash + saltVal);
                    String directMp3Url = "https://" + host + "/get-mp3/" + sign + "/" + ts + path;

                    File tmpFile = new File(targetFile.getAbsolutePath() + ".tmp");
                    downloadFile(directMp3Url, tmpFile);
                    if (tmpFile.exists() && tmpFile.length() > 30000) {
                        if (targetFile.exists()) targetFile.delete();
                        tmpFile.renameTo(targetFile);
                        success = true;
                    }
                } catch (Throwable t) {
                    FileLog.e(t);
                } finally {
                    downloadingTrackKeys.remove(trackKey);
                }

                final boolean finalSuccess = success;
                AndroidUtilities.runOnUIThread(new Runnable() {
                    @Override
                    public void run() {
                        if (finalSuccess && targetFile.exists()) {
                            boolean ok = playLocalAudioFile(targetFile, s.title, s.artist, s.trackDurationSec);
                            if (ok) {
                                Toast.makeText(context, isRu ? "▶ Воспроизведение в Telegram" : "▶ Playing in Telegram", Toast.LENGTH_SHORT).show();
                            } else {
                                showTrackOptions(null, null, s, context);
                            }
                        } else {
                            Toast.makeText(context, isRu ? "Не удалось загрузить трек из Яндекс Музыки" : "Failed to download track from Yandex Music", Toast.LENGTH_SHORT).show();
                            showTrackOptions(null, null, s, context);
                        }
                    }
                });
            }
        }).start();
    }

    public static void playOrHandleTrack(final SongItem s, final Context context) {
        if (s == null || context == null) return;
        final boolean isRu = isRussian();

        // 1. Try to play via cached Telegram message
        if (s.dialogId == 0L && !TextUtils.isEmpty(s.trackUrl) && s.trackUrl.startsWith("tg:")) {
            String[] parts = s.trackUrl.split(":");
            if (parts.length >= 3) {
                try {
                    s.dialogId = Long.parseLong(parts[1]);
                    s.messageId = Integer.parseInt(parts[2]);
                } catch (Throwable ignored) {}
            }
        }
        if (s.dialogId == 0L) {
            SongItem tgSong = StatsStore.getInstance().findSongWithTelegramMessage(s.title, s.artist);
            if (tgSong != null) {
                s.dialogId = tgSong.dialogId;
                s.messageId = tgSong.messageId;
            }
        }
        if (s.dialogId != 0L && s.messageId != 0) {
            if (playSongInTelegram(s, context)) {
                try {
                    Toast.makeText(context, isRu ? "▶ Воспроизведение в Telegram" : "▶ Playing in Telegram", Toast.LENGTH_SHORT).show();
                } catch (Throwable ignored) {}
                return;
            }
        }

        // 2. Check sourceId from store or Yandex Music URL if not present
        if (TextUtils.isEmpty(s.sourceId)) {
            String srcId = StatsStore.getInstance().findSongSourceId(s.title, s.artist);
            if (!TextUtils.isEmpty(srcId)) {
                s.sourceId = srcId;
            }
        }
        if ((TextUtils.isEmpty(s.sourceId) || !s.sourceId.matches("^\\d+$"))
                && !TextUtils.isEmpty(s.trackUrl)
                && s.trackUrl.startsWith("https://music.yandex.ru/track/")) {
            String tid = s.trackUrl.substring("https://music.yandex.ru/track/".length()).trim();
            if (tid.contains("/")) tid = tid.split("/")[0];
            if (tid.matches("^\\d+$")) {
                s.sourceId = tid;
            }
        }

        // 3. Play from local cache or download/search and play inside Telegram
        File cacheDir = new File(ApplicationLoader.applicationContext.getCacheDir(), "ym_tracks");
        if (!cacheDir.exists()) cacheDir.mkdirs();
        String safeName = (s.artist + "_" + s.title).replaceAll("[^a-zA-Z0-9а-яА-ЯёЁ_\\-]", "_") + ".mp3";
        final File localFile = new File(cacheDir, safeName);
        if (localFile.exists() && localFile.length() > 30000) {
            boolean ok = playLocalAudioFile(localFile, s.title, s.artist, s.trackDurationSec);
            if (ok) {
                try {
                    Toast.makeText(context, isRu ? "▶ Воспроизведение в Telegram" : "▶ Playing in Telegram", Toast.LENGTH_SHORT).show();
                } catch (Throwable ignored) {}
                return;
            }
        }

        SharedPreferences prefs = ApplicationLoader.applicationContext.getSharedPreferences("music_stats_prefs", 0);
        final String ymToken = (prefs != null) ? prefs.getString("yandex_token", "") : "";
        downloadAndPlayYmTrack(s, ymToken, localFile, context);
    }

    public static void showTrackOptions(final BaseFragment fragment, final View anchorView, final SongItem s, final Context context) {
        if (s == null || context == null) return;
        final boolean isRu = isRussian();
        try {
            BaseFragment frag = fragment != null ? fragment : LaunchActivity.getLastFragment();
            View anchor = anchorView;
            if (anchor == null && frag != null) {
                anchor = frag.getFragmentView();
            }
            if (frag != null && anchor != null) {
                ItemOptions opt = ItemOptions.makeOptions(frag, anchor);
                String displayTitle = (s.title != null ? s.title : "");
                String displayArtist = (s.artist != null ? s.artist : "");
                opt.addText(displayTitle + (!displayArtist.isEmpty() ? (" — " + displayArtist) : ""), 14);
                opt.addGap();

                int playIcon = getResDrawable("msg_play", "ic_play", "play_arrow", "msg_round_play_m");
                opt.add(playIcon, isRu ? "Воспроизвести" : "Play", new Runnable() {
                    @Override
                    public void run() {
                        playOrHandleTrack(s, context);
                    }
                });

                int searchIcon = getResDrawable("msg_search", "ic_search", "search");
                opt.add(searchIcon, isRu ? "Выбрать из Яндекс Музыки" : "Choose from Yandex Music", new Runnable() {
                    @Override
                    public void run() {
                        showYmSearchResultsDialog(s, context);
                    }
                });

                int linkIcon = getResDrawable("msg_link", "ic_link", "link");
                opt.add(linkIcon, isRu ? "Ввести ссылку / ID вручную" : "Enter link / ID manually", new Runnable() {
                    @Override
                    public void run() {
                        showManualLinkDialog(s, context);
                    }
                });

                int retryIcon = getResDrawable("msg_retry", "ic_retry", "refresh");
                opt.add(retryIcon, isRu ? "Скачать заново (автопоиск)" : "Re-download (auto search)", new Runnable() {
                    @Override
                    public void run() {
                        StatsStore.getInstance().clearSongLink(s.title, s.artist);
                        s.sourceId = "";
                        s.trackUrl = "";
                        File cacheDir = new File(ApplicationLoader.applicationContext.getCacheDir(), "ym_tracks");
                        String safeName = (s.artist + "_" + s.title).replaceAll("[^a-zA-Z0-9а-яА-ЯёЁ_\\-]", "_") + ".mp3";
                        File localFile = new File(cacheDir, safeName);
                        if (localFile.exists()) localFile.delete();
                        SharedPreferences prefs = ApplicationLoader.applicationContext.getSharedPreferences("music_stats_prefs", 0);
                        String ymToken = (prefs != null) ? prefs.getString("yandex_token", "") : "";
                        downloadAndPlayYmTrack(s, ymToken, localFile, context);
                    }
                });

                int statsIcon = getResDrawable("msg_stats", "menu_stats", "ic_stats", "poll");
                opt.add(statsIcon, isRu ? "Статистика трека" : "Track statistics", new Runnable() {
                    @Override
                    public void run() {
                        showTrackStatsDialog(s.title, s.artist, s.trackDurationSec, context);
                    }
                });

                if (s.hasPlayableLink()) {
                    opt.addGap();
                    int delIcon = getResDrawable("msg_delete", "ic_delete", "menu_delete", "msg_trash");
                    opt.add(delIcon, isRu ? "Отвязать ссылку (убрать)" : "Unlink track (remove)", true, new Runnable() {
                        @Override
                        public void run() {
                            StatsStore.getInstance().clearSongLink(s.title, s.artist);
                            s.sourceId = "";
                            s.trackUrl = "";
                            s.dialogId = 0L;
                            s.messageId = 0;
                            Toast.makeText(context, isRu ? "Привязка трека удалена. Трек убран из подборок." : "Track unlinked and removed from mixes.", Toast.LENGTH_SHORT).show();
                            if (FullCollectionActivity.currentRef != null && FullCollectionActivity.currentRef.get() != null) {
                                Runnable r = FullCollectionActivity.currentRef.get().updateListRunnable;
                                if (r != null) r.run();
                            }
                        }
                    });
                }

                opt.show();
                return;
            }
        } catch (Throwable t) {
            FileLog.e(t);
        }
        showTrackActionDialog(s, context);
    }

    public static void showTrackActionDialog(final SongItem s, final Context context) {
        if (s == null || context == null) return;
        final boolean isRu = isRussian();
        CharSequence[] items = new CharSequence[]{
            isRu ? "Выбрать из поиска Яндекс Музыки" : "Choose from Yandex Music search",
            isRu ? "Ввести ссылку / ID вручную" : "Enter link or ID manually",
            isRu ? "Скачать заново (автопоиск)" : "Re-download (auto search)",
            isRu ? "Отвязать ссылку (убрать из подборок)" : "Unlink track (remove from mixes)",
            isRu ? "Найти аудио в Telegram" : "Search Audio in Telegram",
            isRu ? "Открыть на сайте Яндекс Музыки" : "Open on Yandex Music web",
            isRu ? "Статистика трека" : "Track Statistics"
        };
        AlertDialog.Builder builder = new AlertDialog.Builder(context);
        builder.setTitle(s.title + (TextUtils.isEmpty(s.artist) ? "" : (" — " + s.artist)));
        builder.setItems(items, new DialogInterface.OnClickListener() {
            @Override
            public void onClick(DialogInterface dialog, int which) {
                if (which == 0) {
                    showYmSearchResultsDialog(s, context);
                } else if (which == 1) {
                    showManualLinkDialog(s, context);
                } else if (which == 2) {
                    StatsStore.getInstance().clearSongLink(s.title, s.artist);
                    s.sourceId = "";
                    s.trackUrl = "";
                    File cacheDir = new File(ApplicationLoader.applicationContext.getCacheDir(), "ym_tracks");
                    String safeName = (s.artist + "_" + s.title).replaceAll("[^a-zA-Z0-9а-яА-ЯёЁ_\\-]", "_") + ".mp3";
                    File localFile = new File(cacheDir, safeName);
                    if (localFile.exists()) localFile.delete();
                    SharedPreferences prefs = ApplicationLoader.applicationContext.getSharedPreferences("music_stats_prefs", 0);
                    String ymToken = (prefs != null) ? prefs.getString("yandex_token", "") : "";
                    downloadAndPlayYmTrack(s, ymToken, localFile, context);
                } else if (which == 3) {
                    StatsStore.getInstance().clearSongLink(s.title, s.artist);
                    s.sourceId = "";
                    s.trackUrl = "";
                    s.dialogId = 0L;
                    s.messageId = 0;
                    Toast.makeText(context, isRu ? "Привязка трека удалена. Трек убран из подборок." : "Track unlinked and removed from mixes.", Toast.LENGTH_SHORT).show();
                    if (FullCollectionActivity.currentRef != null && FullCollectionActivity.currentRef.get() != null) {
                        Runnable r = FullCollectionActivity.currentRef.get().updateListRunnable;
                        if (r != null) r.run();
                    }
                } else if (which == 4) {
                    String query = (s.artist + " " + s.title).trim();
                    try {
                        Browser.openUrl(context, "tg://search?query=" + Uri.encode(query));
                    } catch (Throwable t) {
                        FileLog.e(t);
                    }
                } else if (which == 5) {
                    String query = (s.artist + " " + s.title).trim();
                    try {
                        Browser.openUrl(context, "https://music.yandex.ru/search?text=" + Uri.encode(query));
                    } catch (Throwable t) {
                        FileLog.e(t);
                    }
                } else if (which == 6) {
                    showTrackStatsDialog(s.title, s.artist, s.trackDurationSec, context);
                }
            }
        });
        builder.setNegativeButton(isRu ? "Закрыть" : "Close", null);
        builder.show();
    }

    public static void showYmSearchResultsDialog(final SongItem s, final Context context) {
        if (s == null || context == null) return;
        final boolean isRu = isRussian();
        SharedPreferences prefs = ApplicationLoader.applicationContext.getSharedPreferences("music_stats_prefs", 0);
        final String ymToken = (prefs != null) ? prefs.getString("yandex_token", "") : "";

        AlertDialog.Builder b = new AlertDialog.Builder(context);
        b.setTitle(isRu ? "Поиск в Яндекс Музыке" : "Search on Yandex Music");

        LinearLayout mainLayout = new LinearLayout(context);
        mainLayout.setOrientation(LinearLayout.VERTICAL);
        mainLayout.setPadding(AndroidUtilities.dp(20), AndroidUtilities.dp(8), AndroidUtilities.dp(20), AndroidUtilities.dp(4));

        LinearLayout searchRow = new LinearLayout(context);
        searchRow.setOrientation(LinearLayout.HORIZONTAL);
        searchRow.setGravity(Gravity.CENTER_VERTICAL);

        final EditTextBoldCursor searchEdit = new EditTextBoldCursor(context);
        searchEdit.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 15);
        searchEdit.setTextColor(Theme.getColor(Theme.key_dialogTextBlack));
        searchEdit.setHintColor(Theme.getColor(Theme.key_dialogTextHint));
        searchEdit.setCursorColor(Theme.getColor(Theme.key_dialogTextBlack));
        searchEdit.setCursorSize(AndroidUtilities.dp(20));
        searchEdit.setLineColors(Theme.getColor(Theme.key_windowBackgroundWhiteInputField), Theme.getColor(Theme.key_windowBackgroundWhiteInputFieldActivated), Theme.getColor(Theme.key_text_RedBold));
        searchEdit.setHint(isRu ? "Название трека или исполнитель" : "Track title or artist");
        String initQuery = ((s.artist != null ? s.artist : "") + " " + (s.title != null ? s.title : "")).replaceAll("[,;]", " ").replaceAll("\\s+", " ").trim();
        searchEdit.setText(initQuery);
        searchEdit.setSelection(searchEdit.getText().length());
        searchRow.addView(searchEdit, new LinearLayout.LayoutParams(0, WC, 1.0f));

        TextView btnSearch = new TextView(context);
        btnSearch.setText(isRu ? "Найти" : "Search");
        btnSearch.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 14);
        btnSearch.setTypeface(AndroidUtilities.bold());
        btnSearch.setTextColor(Theme.getColor(Theme.key_dialogTextBlue2));
        btnSearch.setPadding(AndroidUtilities.dp(12), AndroidUtilities.dp(8), AndroidUtilities.dp(12), AndroidUtilities.dp(8));
        btnSearch.setBackground(Theme.createSelectorDrawable(Theme.getColor(Theme.key_listSelector), 2));
        searchRow.addView(btnSearch, LayoutHelper.createLinear(WC, WC, 8, 0, 0, 0));

        mainLayout.addView(searchRow, LayoutHelper.createLinear(MP, WC, 0, 0, 0, 8));

        final ScrollView sv = new ScrollView(context);
        final LinearLayout listLayout = new LinearLayout(context);
        listLayout.setOrientation(LinearLayout.VERTICAL);
        sv.addView(listLayout, LayoutHelper.createFrame(MP, WC));
        mainLayout.addView(sv, new LinearLayout.LayoutParams(MP, AndroidUtilities.dp(300)));

        b.setView(mainLayout);
        b.setNegativeButton(isRu ? "Закрыть" : "Close", null);
        final AlertDialog dlg = b.create();

        final Runnable[] searchRunner = new Runnable[1];
        searchRunner[0] = new Runnable() {
            @Override
            public void run() {
                final String q = searchEdit.getText().toString().trim();
                if (TextUtils.isEmpty(q)) return;

                listLayout.removeAllViews();
                TextView loadingTv = new TextView(context);
                loadingTv.setText(isRu ? "Поиск..." : "Searching...");
                loadingTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 14);
                loadingTv.setTextColor(Theme.getColor(Theme.key_dialogTextGray2));
                loadingTv.setGravity(Gravity.CENTER);
                loadingTv.setPadding(0, AndroidUtilities.dp(24), 0, AndroidUtilities.dp(24));
                listLayout.addView(loadingTv, LayoutHelper.createLinear(MP, WC));

                new Thread(new Runnable() {
                    @Override
                    public void run() {
                        List<JSONObject> results = fetchYmTracksUniversal(q, ymToken);
                        if (results.isEmpty()) {
                            String clean = q.replaceAll("[\\(\\[\\{][^\\)\\]\\}]*[\\)\\]\\}]", "").trim();
                            if (!clean.equals(q) && !TextUtils.isEmpty(clean)) {
                                results = fetchYmTracksUniversal(clean, ymToken);
                            }
                        }
                        if (results.isEmpty() && !TextUtils.isEmpty(s.title)) {
                            results = fetchYmTracksUniversal(s.title, ymToken);
                        }
                        final List<JSONObject> finalResults = results;

                        AndroidUtilities.runOnUIThread(new Runnable() {
                            @Override
                            public void run() {
                                listLayout.removeAllViews();
                                if (finalResults.isEmpty()) {
                                    TextView emptyTv = new TextView(context);
                                    emptyTv.setText(isRu ? "Ничего не найдено. Попробуйте изменить запрос выше." : "Nothing found. Try changing the query above.");
                                    emptyTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13);
                                    emptyTv.setTextColor(Theme.getColor(Theme.key_dialogTextGray2));
                                    emptyTv.setGravity(Gravity.CENTER);
                                    emptyTv.setPadding(0, AndroidUtilities.dp(24), 0, AndroidUtilities.dp(24));
                                    listLayout.addView(emptyTv, LayoutHelper.createLinear(MP, WC));
                                    return;
                                }

                                int maxItems = Math.min(finalResults.size(), 20);
                                for (int i = 0; i < maxItems; i++) {
                                    final JSONObject trk = finalResults.get(i);
                                    if (trk == null) continue;

                                    final String candId = trk.optString("id");
                                    final String candTitle = trk.optString("title", "");
                                    final String candVer = trk.optString("version", "");
                                    final String fullTitle = TextUtils.isEmpty(candVer) ? candTitle : (candTitle + " (" + candVer + ")");

                                    JSONArray aArr = trk.optJSONArray("artists");
                                    StringBuilder aSb = new StringBuilder();
                                    if (aArr != null) {
                                        for (int a = 0; a < aArr.length(); a++) {
                                            JSONObject aObj = aArr.optJSONObject(a);
                                            if (aObj != null) {
                                                if (aSb.length() > 0) aSb.append(", ");
                                                aSb.append(aObj.optString("name", ""));
                                            }
                                        }
                                    }
                                    final String candArtists = aSb.toString();
                                    long durMs = trk.optLong("durationMs", 0L);
                                    String durStr = formatTrackDuration(durMs / 1000L);

                                    TextCell row = new TextCell(context, 4, true);
                                    row.setBackground(Theme.getSelectorDrawable(false));
                                    row.setTextAndValue(fullTitle, durStr, i < maxItems - 1);
                                    MusicStatsActivity.setRowSubtitle(row, candArtists);
                                    row.setOnClickListener(new View.OnClickListener() {
                                        @Override
                                        public void onClick(View v) {
                                            dlg.dismiss();
                                            StatsStore.getInstance().updateSongLink(s.title, s.artist, candId, "https://music.yandex.ru/track/" + candId, 0L, 0);
                                            s.sourceId = candId;
                                            s.trackUrl = "https://music.yandex.ru/track/" + candId;
                                            s.dialogId = 0L;
                                            s.messageId = 0;

                                            File cacheDir = new File(ApplicationLoader.applicationContext.getCacheDir(), "ym_tracks");
                                            String safeName = (s.artist + "_" + s.title).replaceAll("[^a-zA-Z0-9а-яА-ЯёЁ_\\-]", "_") + ".mp3";
                                            File localFile = new File(cacheDir, safeName);
                                            if (localFile.exists()) localFile.delete();

                                            Toast.makeText(context, (isRu ? "Привязан трек: " : "Linked track: ") + fullTitle, Toast.LENGTH_SHORT).show();
                                            downloadAndPlayYmTrack(s, ymToken, localFile, context);

                                            if (FullCollectionActivity.currentRef != null && FullCollectionActivity.currentRef.get() != null) {
                                                Runnable r = FullCollectionActivity.currentRef.get().updateListRunnable;
                                                if (r != null) r.run();
                                            }
                                        }
                                    });
                                    listLayout.addView(row, LayoutHelper.createLinear(MP, WC));
                                }
                            }
                        });
                    }
                }).start();
            }
        };

        btnSearch.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                searchRunner[0].run();
            }
        });

        dlg.show();
        searchRunner[0].run();
    }

    public static void showManualLinkDialog(final SongItem s, final Context context) {
        if (s == null || context == null) return;
        final boolean isRu = isRussian();
        AlertDialog.Builder b = new AlertDialog.Builder(context);
        b.setTitle(isRu ? "Привязать ссылку к треку" : "Attach link to track");

        LinearLayout l = new LinearLayout(context);
        l.setOrientation(LinearLayout.VERTICAL);
        l.setPadding(AndroidUtilities.dp(24), AndroidUtilities.dp(8), AndroidUtilities.dp(24), AndroidUtilities.dp(4));

        TextView hint = new TextView(context);
        hint.setText(isRu ? "Вставьте ссылку на трек из Яндекс Музыки (https://music.yandex.ru/track/...) или ID трека:" : "Paste link from Yandex Music (https://music.yandex.ru/track/...) or track ID:");
        hint.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13);
        hint.setTextColor(Theme.getColor(Theme.key_dialogTextGray2));
        hint.setPadding(0, 0, 0, AndroidUtilities.dp(10));
        l.addView(hint);

        final EditTextBoldCursor input = new EditTextBoldCursor(context);
        input.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 15);
        input.setTextColor(Theme.getColor(Theme.key_dialogTextBlack));
        input.setHintColor(Theme.getColor(Theme.key_dialogTextHint));
        input.setCursorColor(Theme.getColor(Theme.key_dialogTextBlack));
        input.setCursorSize(AndroidUtilities.dp(20));
        input.setLineColors(Theme.getColor(Theme.key_windowBackgroundWhiteInputField), Theme.getColor(Theme.key_windowBackgroundWhiteInputFieldActivated), Theme.getColor(Theme.key_text_RedBold));
        input.setHint("https://music.yandex.ru/track/...");
        if (!TextUtils.isEmpty(s.trackUrl)) {
            input.setText(s.trackUrl);
            input.setSelection(input.getText().length());
        }
        l.addView(input);

        b.setView(l);
        b.setNegativeButton(isRu ? "Отмена" : "Cancel", null);
        b.setPositiveButton(isRu ? "Сохранить" : "Save", new AlertDialog.OnButtonClickListener() {
            @Override
            public void onClick(AlertDialog dialog, int which) {
                String val = input.getText().toString().trim();
                if (TextUtils.isEmpty(val)) return;

                String trackId = "";
                String trackUrl = val;

                if (val.matches("^\\d+$")) {
                    trackId = val;
                    trackUrl = "https://music.yandex.ru/track/" + val;
                } else if (val.contains("music.yandex.ru/track/")) {
                    String part = val.substring(val.indexOf("music.yandex.ru/track/") + "music.yandex.ru/track/".length());
                    if (part.contains("?")) part = part.substring(0, part.indexOf("?"));
                    if (part.contains("/")) part = part.split("/")[0];
                    if (part.matches("^\\d+$")) {
                        trackId = part;
                        trackUrl = "https://music.yandex.ru/track/" + trackId;
                    }
                }

                StatsStore.getInstance().updateSongLink(s.title, s.artist, trackId, trackUrl, 0L, 0);
                s.sourceId = trackId;
                s.trackUrl = trackUrl;
                s.dialogId = 0L;
                s.messageId = 0;

                File cacheDir = new File(ApplicationLoader.applicationContext.getCacheDir(), "ym_tracks");
                String safeName = (s.artist + "_" + s.title).replaceAll("[^a-zA-Z0-9а-яА-ЯёЁ_\\-]", "_") + ".mp3";
                File localFile = new File(cacheDir, safeName);
                if (localFile.exists()) localFile.delete();

                Toast.makeText(context, isRu ? "Ссылка сохранена!" : "Link saved!", Toast.LENGTH_SHORT).show();

                if (!TextUtils.isEmpty(trackId)) {
                    SharedPreferences prefs = ApplicationLoader.applicationContext.getSharedPreferences("music_stats_prefs", 0);
                    String ymToken = (prefs != null) ? prefs.getString("yandex_token", "") : "";
                    downloadAndPlayYmTrack(s, ymToken, localFile, context);
                }

                if (FullCollectionActivity.currentRef != null && FullCollectionActivity.currentRef.get() != null) {
                    Runnable r = FullCollectionActivity.currentRef.get().updateListRunnable;
                    if (r != null) r.run();
                }
            }
        });
        b.create().show();
    }

    public static void showTrackStatsDialog(MessageObject mo, Context context) {
        if (mo == null) return;
        String title = mo.getMusicTitle();
        String artist = mo.getMusicAuthor();
        long dur = (long) mo.getDuration();
        showTrackStatsDialog(title, artist, dur, context);
    }

    public static View createTrashButton(final Context context) {
        FrameLayout btn = new FrameLayout(context);
        btn.setBackground(Theme.createSelectorDrawable(Theme.getColor(Theme.key_listSelector), 1));
        int redCol = Theme.getColor(Theme.key_text_RedBold);
        if (redCol == 0) redCol = 0xFFF43F5E;
        int resId = getResDrawable("msg_delete", "ic_delete", "msg_delete_filled", "menu_delete", "msg_trash");
        if (resId != 0) {
            ImageView iv = new ImageView(context);
            iv.setImageResource(resId);
            iv.setColorFilter(new PorterDuffColorFilter(redCol, PorterDuff.Mode.SRC_IN));
            iv.setScaleType(ImageView.ScaleType.CENTER_INSIDE);
            btn.addView(iv, LayoutHelper.createFrame(24, 24, Gravity.CENTER));
        } else {
            TextView tv = new TextView(context);
            tv.setText("🗑");
            tv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 16);
            tv.setTextColor(redCol);
            tv.setGravity(Gravity.CENTER);
            btn.addView(tv, LayoutHelper.createFrame(WC, WC, Gravity.CENTER));
        }
        return btn;
    }

    public static void showDeleteConfirmDialog(Context context, String title, String message, final Runnable onConfirm) {
        if (context == null) return;
        boolean isRu = isRussian();
        AlertDialog.Builder builder = new AlertDialog.Builder(context);
        builder.setTitle(title);
        builder.setMessage(message);
        builder.setPositiveButton(isRu ? "Удалить" : "Delete", new AlertDialog.OnButtonClickListener() {
            @Override
            public void onClick(AlertDialog dialog, int which) {
                if (onConfirm != null) {
                    onConfirm.run();
                }
            }
        });
        builder.setNegativeButton(isRu ? "Отмена" : "Cancel", null);
        AlertDialog dlg = builder.create();
        dlg.show();
        try {
            TextView btn = (TextView) dlg.getButton(DialogInterface.BUTTON_POSITIVE);
            if (btn != null) {
                int redCol = Theme.getColor(Theme.key_text_RedBold);
                btn.setTextColor(redCol != 0 ? redCol : 0xFFF43F5E);
            }
        } catch (Throwable ignored) {}
    }

    public static void onStatsDataChanged() {
        AndroidUtilities.runOnUIThread(new Runnable() {
            @Override
            public void run() {
                try {
                    if (MusicStatsActivity.currentActivityRef != null) {
                        MusicStatsActivity msa = MusicStatsActivity.currentActivityRef.get();
                        if (msa != null) {
                            msa.refreshAllUI();
                        }
                    }
                    if (FullTopSongsActivity.currentRef != null) {
                        FullTopSongsActivity fts = FullTopSongsActivity.currentRef.get();
                        if (fts != null && fts.updateListRunnable != null) {
                            fts.updateListRunnable.run();
                        }
                    }
                    if (FullTopArtistsActivity.currentRef != null) {
                        FullTopArtistsActivity fta = FullTopArtistsActivity.currentRef.get();
                        if (fta != null && fta.updateListRunnable != null) {
                            fta.updateListRunnable.run();
                        }
                    }
                } catch (Throwable t) {
                    FileLog.e(t);
                }
            }
        });
    }

    public static void pyOnStatsDataChanged() {
        onStatsDataChanged();
    }

    public static void showArtistStatsDialog(final String artist, final Context context) {
        if (context == null || TextUtils.isEmpty(artist)) return;
        try {
            BaseFragment lastFrag = LaunchActivity.getLastFragment();
            Activity act = (lastFrag != null && lastFrag.getParentActivity() != null) ? lastFrag.getParentActivity() : (context instanceof Activity ? (Activity) context : null);
            if (act == null && LaunchActivity.instance != null) {
                act = LaunchActivity.instance;
            }
            if (act == null) return;
            final Activity fAct = act;

            final boolean isRu = isRussian();
            final StatsStore.ArtistStats stats = StatsStore.getInstance().getArtistStats(artist);

            final AlertDialog.Builder b = new AlertDialog.Builder(fAct);
            final AlertDialog[] dlgRef = new AlertDialog[1];

            ScrollView sv = new ScrollView(fAct);
            sv.setVerticalScrollBarEnabled(false);

            LinearLayout l = new LinearLayout(fAct);
            l.setOrientation(LinearLayout.VERTICAL);
            l.setPadding(0, AndroidUtilities.dp(12), 0, AndroidUtilities.dp(8));
            sv.addView(l, LayoutHelper.createScroll(MP, WC, Gravity.TOP));

            LinearLayout headerRow = new LinearLayout(fAct);
            headerRow.setOrientation(LinearLayout.HORIZONTAL);
            headerRow.setGravity(Gravity.CENTER_VERTICAL);
            headerRow.setPadding(AndroidUtilities.dp(24), AndroidUtilities.dp(4), AndroidUtilities.dp(16), AndroidUtilities.dp(8));

            LinearLayout titleCol = new LinearLayout(fAct);
            titleCol.setOrientation(LinearLayout.VERTICAL);

            TextView artistTv = new TextView(fAct);
            artistTv.setText(artist);
            artistTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 18);
            artistTv.setTypeface(AndroidUtilities.bold());
            artistTv.setTextColor(Theme.getColor(Theme.key_dialogTextBlack));
            titleCol.addView(artistTv);

            TextView subTv = new TextView(fAct);
            subTv.setText(isRu ? "Исполнитель" : "Artist");
            subTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13);
            subTv.setTextColor(Theme.getColor(Theme.key_dialogTextBlue2));
            subTv.setPadding(0, AndroidUtilities.dp(2), 0, 0);
            titleCol.addView(subTv);

            headerRow.addView(titleCol, new LinearLayout.LayoutParams(0, WC, 1.0f));

            View trashBtn = createTrashButton(fAct);
            trashBtn.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    String confirmMsg = isRu
                        ? ("Вы точно хотите удалить всю статистику прослушиваний исполнителя «" + artist + "»?")
                        : ("Are you sure you want to delete all listening stats for \"" + artist + "\"?");
                    showDeleteConfirmDialog(fAct, isRu ? "Удалить статистику?" : "Delete statistics?", confirmMsg, new Runnable() {
                        @Override
                        public void run() {
                            StatsStore.getInstance().deleteArtistStats(artist);
                            if (dlgRef[0] != null) {
                                try {
                                    dlgRef[0].dismiss();
                                } catch (Throwable ignored) {}
                            }
                            Toast.makeText(fAct, isRu ? "Статистика исполнителя удалена" : "Artist stats deleted", Toast.LENGTH_SHORT).show();
                            onStatsDataChanged();
                        }
                    });
                }
            });
            headerRow.addView(trashBtn, LayoutHelper.createLinear(40, 40, 8, 0, 0, 0));
            l.addView(headerRow, LayoutHelper.createLinear(MP, WC));

            LinearLayout tilesRow = new LinearLayout(fAct);
            tilesRow.setOrientation(LinearLayout.HORIZONTAL);
            tilesRow.setPadding(AndroidUtilities.dp(20), AndroidUtilities.dp(4), AndroidUtilities.dp(20), AndroidUtilities.dp(8));

            LinearLayout tile1 = new LinearLayout(fAct);
            tile1.setOrientation(LinearLayout.VERTICAL);
            tile1.setBackground(Theme.createRoundRectDrawable(AndroidUtilities.dp(12), Theme.getColor(Theme.key_windowBackgroundGray)));
            tile1.setPadding(AndroidUtilities.dp(14), AndroidUtilities.dp(12), AndroidUtilities.dp(14), AndroidUtilities.dp(12));

            TextView l1 = new TextView(fAct);
            l1.setText(isRu ? "ВРЕМЯ МУЗЫКИ" : "MUSIC TIME");
            l1.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 11);
            l1.setTypeface(AndroidUtilities.bold());
            l1.setTextColor(Theme.getColor(Theme.key_dialogTextBlue2));
            tile1.addView(l1);
            TextView v1 = new TextView(fAct);
            v1.setText(formatTrackDuration(stats.totalListenTimeSec));
            v1.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 17);
            v1.setTypeface(AndroidUtilities.bold());
            v1.setTextColor(Theme.getColor(Theme.key_dialogTextBlack));
            v1.setPadding(0, AndroidUtilities.dp(2), 0, 0);
            tile1.addView(v1);

            LinearLayout tile2 = new LinearLayout(fAct);
            tile2.setOrientation(LinearLayout.VERTICAL);
            tile2.setBackground(Theme.createRoundRectDrawable(AndroidUtilities.dp(12), Theme.getColor(Theme.key_windowBackgroundGray)));
            tile2.setPadding(AndroidUtilities.dp(14), AndroidUtilities.dp(12), AndroidUtilities.dp(14), AndroidUtilities.dp(12));

            TextView l2 = new TextView(fAct);
            l2.setText(isRu ? "ТРЕКОВ В ТОПЕ" : "TRACKS IN TOP");
            l2.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 11);
            l2.setTypeface(AndroidUtilities.bold());
            l2.setTextColor(Theme.getColor(Theme.key_dialogTextBlue2));
            tile2.addView(l2);
            TextView v2 = new TextView(fAct);
            v2.setText(String.valueOf(stats.uniqueTracksCount) + (isRu ? " тр." : " tr."));
            v2.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 17);
            v2.setTypeface(AndroidUtilities.bold());
            v2.setTextColor(Theme.getColor(Theme.key_dialogTextBlack));
            v2.setPadding(0, AndroidUtilities.dp(2), 0, 0);
            tile2.addView(v2);

            tilesRow.addView(tile1, new LinearLayout.LayoutParams(0, WC, 1.0f));
            tilesRow.addView(new View(fAct), LayoutHelper.createLinear(10, MP));
            tilesRow.addView(tile2, new LinearLayout.LayoutParams(0, WC, 1.0f));
            l.addView(tilesRow, LayoutHelper.createLinear(MP, WC));

            HeaderCell topSongsHeader = new HeaderCell(fAct, Theme.key_dialogTextBlue2, 24, 6, false);
            topSongsHeader.setText(isRu ? "Топ песен исполнителя" : "Top Songs of Artist");
            l.addView(topSongsHeader, LayoutHelper.createLinear(MP, WC));

            List<SongItem> songs = StatsStore.getInstance().getTopSongsForArtist(artist, 10);
            if (songs.isEmpty()) {
                TextView empty = new TextView(fAct);
                empty.setText(isRu ? "Нет прослушанных треков" : "No tracks listened");
                empty.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 14);
                empty.setTextColor(Theme.getColor(Theme.key_dialogTextGray2));
                empty.setPadding(AndroidUtilities.dp(24), AndroidUtilities.dp(8), AndroidUtilities.dp(24), AndroidUtilities.dp(12));
                l.addView(empty);
            } else {
                for (int i = 0; i < songs.size(); i++) {
                    final SongItem s = songs.get(i);
                    TextCell row = new TextCell(fAct, 24, true);
                    row.setBackground(Theme.getSelectorDrawable(false));
                    row.setTextAndValue((i + 1) + ". " + s.title, formatTrackDuration(s.listenTimeSec), i < songs.size() - 1);
                    MusicStatsActivity.setRowSubtitle(row, s.playCount + (isRu ? " раз" : " plays"));
                    final Activity finalAct = fAct;
                    row.setOnClickListener(new View.OnClickListener() {
                        @Override
                        public void onClick(View v) {
                            showTrackStatsDialog(s.title, s.artist, s.trackDurationSec, finalAct);
                        }
                    });
                    l.addView(row, LayoutHelper.createLinear(MP, WC));
                }
            }

            b.setView(sv);
            b.setPositiveButton(isRu ? "Закрыть" : "Close", null);
            dlgRef[0] = b.create();
            dlgRef[0].show();
        } catch (Throwable t) {
            FileLog.e(t);
        }
    }

    public static void showTrackStatsDialog(String title, String artist, long durationSec, Context context) {
        try {
            if (context == null) {
                BaseFragment lastFrag = LaunchActivity.getLastFragment();
                if (lastFrag != null && lastFrag.getParentActivity() != null) {
                    context = lastFrag.getParentActivity();
                }
            }
            if (context == null) {
                context = ApplicationLoader.applicationContext;
            }
            Activity act = AndroidUtilities.findActivity(context);
            if (act != null) {
                context = act;
            }

            final boolean isRu = isRussian();
            final TrackStats stats = StatsStore.getInstance().getTrackStats(title, artist, durationSec);

            AlertDialog.Builder builder = new AlertDialog.Builder(context);
            final AlertDialog[] dlgRef = new AlertDialog[1];

            ScrollView sv = new ScrollView(context);
            sv.setVerticalScrollBarEnabled(false);

            LinearLayout layout = new LinearLayout(context);
            layout.setOrientation(LinearLayout.VERTICAL);
            layout.setPadding(0, AndroidUtilities.dp(12), 0, AndroidUtilities.dp(8));
            sv.addView(layout, LayoutHelper.createScroll(MP, WC, Gravity.TOP));

            LinearLayout headerRow = new LinearLayout(context);
            headerRow.setOrientation(LinearLayout.HORIZONTAL);
            headerRow.setGravity(Gravity.CENTER_VERTICAL);
            headerRow.setPadding(AndroidUtilities.dp(24), AndroidUtilities.dp(4), AndroidUtilities.dp(16), AndroidUtilities.dp(8));

            LinearLayout titleCol = new LinearLayout(context);
            titleCol.setOrientation(LinearLayout.VERTICAL);

            TextView titleTv = new TextView(context);
            titleTv.setText(stats.title);
            titleTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 18);
            titleTv.setTypeface(AndroidUtilities.bold());
            titleTv.setTextColor(Theme.getColor(Theme.key_dialogTextBlack));
            titleCol.addView(titleTv);

            TextView artistTv = new TextView(context);
            artistTv.setText(stats.artist);
            artistTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13);
            artistTv.setTextColor(Theme.getColor(Theme.key_dialogTextBlue2));
            artistTv.setPadding(0, AndroidUtilities.dp(2), 0, 0);
            titleCol.addView(artistTv);

            headerRow.addView(titleCol, new LinearLayout.LayoutParams(0, WC, 1.0f));

            View trashBtn = createTrashButton(context);
            final Context finalContext = context;
            final String fTitle = (stats != null && !TextUtils.isEmpty(stats.title)) ? stats.title : title;
            final String fArtist = (stats != null && !TextUtils.isEmpty(stats.artist)) ? stats.artist : artist;
            trashBtn.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    String confirmMsg = isRu
                        ? ("Вы точно хотите удалить всю статистику прослушиваний трека «" + fTitle + "»?")
                        : ("Are you sure you want to delete all listening stats for \"" + fTitle + "\"?");
                    showDeleteConfirmDialog(finalContext, isRu ? "Удалить статистику?" : "Delete statistics?", confirmMsg, new Runnable() {
                        @Override
                        public void run() {
                            StatsStore.getInstance().deleteTrackStats(fTitle, fArtist);
                            if (dlgRef[0] != null) {
                                try {
                                    dlgRef[0].dismiss();
                                } catch (Throwable ignored) {}
                            }
                            Toast.makeText(finalContext, isRu ? "Статистика трека удалена" : "Track stats deleted", Toast.LENGTH_SHORT).show();
                            onStatsDataChanged();
                        }
                    });
                }
            });
            headerRow.addView(trashBtn, LayoutHelper.createLinear(40, 40, 8, 0, 0, 0));
            layout.addView(headerRow, LayoutHelper.createLinear(MP, WC));

            LinearLayout percentBox = new LinearLayout(context);
            percentBox.setOrientation(LinearLayout.VERTICAL);
            percentBox.setBackground(Theme.createRoundRectDrawable(AndroidUtilities.dp(12), Theme.getColor(Theme.key_windowBackgroundGray)));
            percentBox.setPadding(AndroidUtilities.dp(14), AndroidUtilities.dp(12), AndroidUtilities.dp(14), AndroidUtilities.dp(12));

            LinearLayout pHeader = new LinearLayout(context);
            pHeader.setOrientation(LinearLayout.HORIZONTAL);
            TextView pLabel = new TextView(context);
            pLabel.setText(isRu ? "Прослушанный объём:" : "Listened volume:");
            pLabel.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 12.5f);
            pLabel.setTextColor(Theme.getColor(Theme.key_dialogTextGray));
            pHeader.addView(pLabel, new LinearLayout.LayoutParams(0, WC, 1.0f));

            TextView pVal = new TextView(context);
            pVal.setText(stats.completionPercent + "%");
            pVal.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 14);
            pVal.setTypeface(AndroidUtilities.bold());
            pVal.setTextColor(Theme.getColor(Theme.key_dialogTextBlue2));
            pHeader.addView(pVal);
            percentBox.addView(pHeader);

            int fillPercent = Math.max(0, Math.min(100, stats.completionPercent));
            LinearLayout barRow = new LinearLayout(context);
            barRow.setOrientation(LinearLayout.HORIZONTAL);
            barRow.setBackground(Theme.createRoundRectDrawable(AndroidUtilities.dp(3), Theme.getColor(Theme.key_divider)));
            View fill = new View(context);
            fill.setBackground(Theme.createRoundRectDrawable(AndroidUtilities.dp(3), Theme.getColor(Theme.key_dialogTextBlue2)));
            barRow.addView(fill, new LinearLayout.LayoutParams(0, AndroidUtilities.dp(6), fillPercent));
            barRow.addView(new View(context), new LinearLayout.LayoutParams(0, AndroidUtilities.dp(6), 100 - fillPercent));
            percentBox.addView(barRow, LayoutHelper.createLinear(MP, 6, 0, 8, 0, 0));
            layout.addView(percentBox, LayoutHelper.createLinear(MP, WC, 20, 4, 20, 6));

            TextCell playsCell = new TextCell(context, 24, true);
            playsCell.setTextAndValue(isRu ? "Всего прослушиваний" : "Total plays", stats.totalPlayCount + (isRu ? " раз" : "x"), true);
            layout.addView(playsCell, LayoutHelper.createLinear(MP, WC));

            TextCell timeCell = new TextCell(context, 24, true);
            boolean hasMore = stats.trackDurationSec > 0 || stats.firstPlayedDate != null || stats.lastPlayedDate != null || stats.maxDayPlays > 0;
            timeCell.setTextAndValue(isRu ? "Общее время музыки" : "Total listening time", formatDuration(stats.totalListenTimeSec, isRu), hasMore);
            layout.addView(timeCell, LayoutHelper.createLinear(MP, WC));

            if (stats.trackDurationSec > 0) {
                boolean more = stats.firstPlayedDate != null || stats.lastPlayedDate != null || stats.maxDayPlays > 0;
                TextCell c = new TextCell(context, 24, true);
                c.setTextAndValue(isRu ? "Длительность трека" : "Track duration", formatTrackDuration(stats.trackDurationSec), more);
                layout.addView(c, LayoutHelper.createLinear(MP, WC));
            }
            if (stats.firstPlayedDate != null) {
                boolean more = stats.lastPlayedDate != null || stats.maxDayPlays > 0;
                TextCell c = new TextCell(context, 24, true);
                c.setTextAndValue(isRu ? "Впервые прослушан" : "First listened", formatRecordDate(stats.firstPlayedDate, isRu), more);
                layout.addView(c, LayoutHelper.createLinear(MP, WC));
            }
            if (stats.lastPlayedDate != null) {
                boolean more = stats.maxDayPlays > 0;
                TextCell c = new TextCell(context, 24, true);
                c.setTextAndValue(isRu ? "В последний раз" : "Last listened", formatRecordDate(stats.lastPlayedDate, isRu), more);
                layout.addView(c, LayoutHelper.createLinear(MP, WC));
            }
            if (stats.maxDayPlays > 0) {
                String recVal = stats.maxDayPlays + (isRu ? " раз" : "x") + (stats.maxDayPlaysDate != null ? (" (" + formatRecordDate(stats.maxDayPlaysDate, isRu) + ")") : "");
                TextCell c = new TextCell(context, 24, true);
                c.setTextAndValue(isRu ? "Рекорд за день" : "Daily record", recVal, false);
                layout.addView(c, LayoutHelper.createLinear(MP, WC));
            }

            final String finalTitle = title;
            final String finalArtist = artist;
            final long finalDur = durationSec;
            final Context finalCtx = context;
            final AlertDialog dlg;
            builder.setView(sv);
            builder.setNeutralButton(isRu ? "Привязка трека" : "Track Link", new AlertDialog.OnButtonClickListener() {
                @Override
                public void onClick(AlertDialog dialog, int which) {
                    SongItem tempSong = new SongItem(finalTitle, finalArtist, finalDur);
                    tempSong.sourceId = StatsStore.getInstance().findSongSourceId(finalTitle, finalArtist);
                    SongItem tgSong = StatsStore.getInstance().findSongWithTelegramMessage(finalTitle, finalArtist);
                    if (tgSong != null) {
                        tempSong.dialogId = tgSong.dialogId;
                        tempSong.messageId = tgSong.messageId;
                    }
                    showTrackOptions(null, null, tempSong, finalCtx);
                }
            });
            builder.setPositiveButton(isRu ? "Закрыть" : "Close", null);
            dlg = builder.create();
            dlgRef[0] = dlg;
            dlg.show();
        } catch (Throwable t) {
            FileLog.e(t);
        }
    }

    public static class FullTopSongsActivity extends BaseFragment {
        public static WeakReference<FullTopSongsActivity> currentRef = null;
        public Runnable updateListRunnable;
        private int selectedTab = 0; // 0 = today, 1 = all time, 2 = custom date
        private String selectedCustomDate = "";
        private final Handler liveHandler = new Handler(Looper.getMainLooper());
        private Runnable liveTicker;

        @Override
        public void onFragmentDestroy() {
            super.onFragmentDestroy();
            liveHandler.removeCallbacksAndMessages(null);
            if (currentRef != null && currentRef.get() == this) {
                currentRef = null;
            }
        }

        public FullTopSongsActivity() {
            this(0, "");
        }

        public FullTopSongsActivity(int initialTab) {
            this(initialTab, "");
        }

        public FullTopSongsActivity(int initialTab, String initialDate) {
            this.selectedTab = initialTab;
            this.selectedCustomDate = initialDate != null ? initialDate : "";
        }

        public void setSelectedTab(int tab) {
            this.selectedTab = tab;
        }

        public void setSelectedCustomDate(String date) {
            this.selectedCustomDate = date != null ? date : "";
        }
        private LinearLayout songsContainer;
        private TextView emptyTv;

        @Override
        public View createView(final Context context) {
            if (actionBar == null) {
                actionBar = createActionBar(context);
            }
            actionBar.setBackButtonDrawable(new BackDrawable(false));
            actionBar.setTitle(isRussian() ? "Топ песен" : "Top Tracks");
            styleActionBarM3(actionBar, context);
            actionBar.setActionBarMenuOnItemClick(new ActionBar.ActionBarMenuOnItemClick() {
                @Override
                public void onItemClick(int id) {
                    if (id == -1) finishFragment();
                }
            });

            ScrollView scrollView = new ScrollView(context);
            scrollView.setFillViewport(true);
            scrollView.setClipToPadding(false);
            scrollView.setVerticalScrollBarEnabled(false);
            scrollView.setBackgroundColor(MusicStatsActivity.getTabBgColor());
            fragmentView = scrollView;

            LinearLayout content = new LinearLayout(context);
            content.setOrientation(LinearLayout.VERTICAL);
            content.setClipToPadding(false);
            content.setPadding(
                AndroidUtilities.dp(16),
                AndroidUtilities.dp(12),
                AndroidUtilities.dp(16),
                AndroidUtilities.dp(28) + getBottomNavInset()
            );
            scrollView.addView(content, LayoutHelper.createFrame(MP, WC));

            LinearLayout card = MusicStatsActivity.createSectionContainer(context);

            final String[] tabNames = isRussian() ? new String[]{"За сегодня ▾", "За все время ▾"} : new String[]{"Today ▾", "All time ▾"};
            final TextView dropdownChip = MusicStatsActivity.createHeaderChip(
                context,
                (selectedTab == 2 && !TextUtils.isEmpty(selectedCustomDate))
                    ? (MusicStatsActivity.formatDateChip(selectedCustomDate, isRussian()) + " ▾")
                    : tabNames[Math.min(selectedTab, 1)]
            );
            card.addView(MusicStatsActivity.createHeaderWithChipsRow(context, isRussian() ? "Список треков" : "Track list", dropdownChip), LayoutHelper.createLinear(MP, WC));

            emptyTv = new TextView(context);
            emptyTv.setText(isRussian() ? "Пока нет прослушанных треков." : "No tracks listened yet.");
            emptyTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 14);
            emptyTv.setTextColor(MusicStatsActivity.getTextSecondaryColor());
            emptyTv.setGravity(Gravity.CENTER);
            emptyTv.setPadding(0, AndroidUtilities.dp(24), 0, AndroidUtilities.dp(24));
            card.addView(emptyTv);

            songsContainer = new LinearLayout(context);
            songsContainer.setOrientation(LinearLayout.VERTICAL);
            card.addView(songsContainer, LayoutHelper.createLinear(MP, WC));
            MusicStatsActivity.addSection(context, content, card);

            final Runnable updateList = new Runnable() {
                @Override
                public void run() {
                    if (selectedTab == 2 && !TextUtils.isEmpty(selectedCustomDate)) {
                        dropdownChip.setText(MusicStatsActivity.formatDateChip(selectedCustomDate, isRussian()) + " ▾");
                    } else {
                        dropdownChip.setText(tabNames[Math.min(selectedTab, 1)]);
                    }

                    List<SongItem> songs;
                    if (selectedTab == 0) {
                        String today = getTodayDateStr();
                        DayData td = StatsStore.getInstance().getDayData(today);
                        songs = td != null ? td.getTopSongs(-1) : new ArrayList<SongItem>();
                    } else if (selectedTab == 2) {
                        DayData td = StatsStore.getInstance().getDayData(selectedCustomDate);
                        songs = td != null ? td.getTopSongs(-1) : new ArrayList<SongItem>();
                    } else {
                        songs = StatsStore.getInstance().getTopSongsAllTime(-1);
                    }

                    if (songs == null || songs.isEmpty()) {
                        songsContainer.removeAllViews();
                        emptyTv.setVisibility(View.VISIBLE);
                        songsContainer.setVisibility(View.GONE);
                        return;
                    }
                    emptyTv.setVisibility(View.GONE);
                    songsContainer.setVisibility(View.VISIBLE);

                    int maxPlays = 1;
                    for (SongItem s : songs) {
                        int p = Math.max(s.playCount, s.listenTimeSec >= 20 ? 1 : 0);
                        if (p > maxPlays) maxPlays = p;
                    }

                    boolean isRu = isRussian();
                    if (songsContainer.getChildCount() == songs.size()) {
                        boolean canReuse = true;
                        for (int i = 0; i < songs.size(); i++) {
                            View row = songsContainer.getChildAt(i);
                            SongRowHolder holder = (row != null && row.getTag() instanceof SongRowHolder) ? (SongRowHolder) row.getTag() : null;
                            if (holder == null || !holder.title.equals(songs.get(i).title) || !holder.artist.equals(songs.get(i).artist)) {
                                canReuse = false;
                                break;
                            }
                        }
                        if (canReuse) {
                            for (int i = 0; i < songs.size(); i++) {
                                SongItem s = songs.get(i);
                                SongRowHolder holder = (SongRowHolder) songsContainer.getChildAt(i).getTag();
                                holder.bindSong(i, s, maxPlays, isRu, false, i < songs.size() - 1);
                            }
                            return;
                        }
                    }

                    songsContainer.removeAllViews();
                    for (int i = 0; i < songs.size(); i++) {
                        final SongItem s = songs.get(i);
                        SongRowHolder holder = SongRowHolder.create(context, s.title, s.artist);
                        holder.bindSong(i, s, maxPlays, isRu, false, i < songs.size() - 1);
                        View row = holder.root;

                        final Context fCtx = context;
                        row.setOnClickListener(new View.OnClickListener() {
                            @Override
                            public void onClick(View v) {
                                showTrackStatsDialog(s.title, s.artist, s.trackDurationSec, fCtx);
                            }
                        });
                        row.setOnLongClickListener(new View.OnLongClickListener() {
                            @Override
                            public boolean onLongClick(View v) {
                                showTrackOptions(FullTopSongsActivity.this, v, s, fCtx);
                                return true;
                            }
                        });
                        songsContainer.addView(row, LayoutHelper.createLinear(MP, WC));
                    }
                }
            };

            final String[] popupItems = isRussian() ?
                new String[]{"За сегодня", "За все время", "Выбрать дату в календаре..."} :
                new String[]{"Today", "All time", "Select date in calendar..."};
            dropdownChip.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    MusicStatsActivity.showCustomDropdown(context, v, popupItems, selectedTab, new OnDropdownSelectedListener() {
                        @Override
                        public void onSelected(int index) {
                            if (index == 2) {
                                String initDate = (!TextUtils.isEmpty(selectedCustomDate)) ? selectedCustomDate : getTodayDateStr();
                                StreakCalendarDialog.show(context, initDate, new OnDateSelectedListener() {
                                    @Override
                                    public void onDateSelected(String dateStr) {
                                        selectedTab = 2;
                                        selectedCustomDate = dateStr;
                                        updateList.run();
                                    }
                                });
                            } else {
                                selectedTab = index;
                                updateList.run();
                            }
                        }
                    });
                }
            });

            currentRef = new WeakReference<FullTopSongsActivity>(this);
            updateListRunnable = updateList;
            updateList.run();

            liveTicker = new Runnable() {
                @Override
                public void run() {
                    if (fragmentView != null && fragmentView.getWindowToken() != null) {
                        updateList.run();
                        liveHandler.postDelayed(this, 1500L);
                    }
                }
            };
            liveHandler.postDelayed(liveTicker, 1500L);

            return fragmentView;
        }
    }

    public static class FullCollectionActivity extends BaseFragment {
        public static WeakReference<FullCollectionActivity> currentRef = null;
        public Runnable updateListRunnable;
        private final int collectionType; // 0 = weekly, 1 = past
        private LinearLayout tracksContainer;
        private TextView emptyTv;
        private TextView playerTitleTv;
        private TextView playerArtistTv;
        private TextView playerStatusTv;
        private TextView playerElapsedTv;
        private TextView playerTotalTv;
        private ImageView btnPlayPause;
        private ImageView btnShuffle;
        private ImageView btnAutoNext;
        private int playIconRes;
        private int pauseIconRes;
        private SeekBar playerSeekBar;
        private boolean isSeeking = false;
        private List<SongItem> currentSongs = new ArrayList<SongItem>();
        private final Handler playerHandler = new Handler(Looper.getMainLooper());
        private final Runnable progressTicker = new Runnable() {
            @Override
            public void run() {
                updatePlayerUi();
                playerHandler.postDelayed(this, 500L);
            }
        };

        public FullCollectionActivity(int type) {
            this.collectionType = type;
        }

        @Override
        public void onFragmentDestroy() {
            super.onFragmentDestroy();
            playerHandler.removeCallbacksAndMessages(null);
            if (currentRef != null && currentRef.get() == this) {
                currentRef = null;
            }
        }

        private String formatTimeMs(int sec) {
            if (sec < 0) sec = 0;
            int m = sec / 60;
            int s = sec % 60;
            return String.format(Locale.US, "%d:%02d", m, s);
        }

        @Override
        public View createView(final Context context) {
            currentRef = new WeakReference<FullCollectionActivity>(this);
            actionBar.setBackButtonDrawable(new BackDrawable(false));
            boolean isRu = isRussian();
            actionBar.setTitle(isRu ? (collectionType == 0 ? "Подборка: Любимые" : "Подборка: Прошлое") : (collectionType == 0 ? "Mix: Favorites" : "Mix: Flashback"));
            styleActionBarM3(actionBar, context);
            actionBar.setActionBarMenuOnItemClick(new ActionBar.ActionBarMenuOnItemClick() {
                @Override
                public void onItemClick(int id) {
                    if (id == -1) {
                        finishFragment();
                    }
                }
            });

            LinearLayout root = new LinearLayout(context);
            root.setOrientation(LinearLayout.VERTICAL);
            root.setBackgroundColor(MusicStatsActivity.getTabBgColor());
            fragmentView = root;

            // Player Card at the top
            LinearLayout playerCard = MusicStatsActivity.createSectionContainer(context);
            playerCard.setPadding(AndroidUtilities.dp(21), AndroidUtilities.dp(14), AndroidUtilities.dp(21), AndroidUtilities.dp(14));

            LinearLayout infoRow = new LinearLayout(context);
            infoRow.setOrientation(LinearLayout.HORIZONTAL);
            infoRow.setGravity(Gravity.CENTER_VERTICAL);

            FrameLayout coverBadge = new FrameLayout(context);
            GradientDrawable coverBg = new GradientDrawable(
                GradientDrawable.Orientation.TL_BR,
                collectionType == 0 ? new int[]{0xFFFF6B35, 0xFFF7931E} : new int[]{0xFF6366F1, 0xFF8B5CF6}
            );
            coverBg.setCornerRadius(AndroidUtilities.dp(14));
            coverBadge.setBackground(coverBg);
            int coverRes = getResDrawable(collectionType == 0 ? "filled_fire" : "menu_premium_clock", "msg_filled_data_music");
            if (coverRes != 0) {
                ImageView coverIv = new ImageView(context);
                coverIv.setImageResource(coverRes);
                coverIv.setColorFilter(new PorterDuffColorFilter(Color.WHITE, PorterDuff.Mode.SRC_IN));
                coverIv.setScaleType(ImageView.ScaleType.CENTER_INSIDE);
                coverBadge.addView(coverIv, LayoutHelper.createFrame(26, 26, Gravity.CENTER));
            }
            infoRow.addView(coverBadge, LayoutHelper.createLinear(50, 50, 0, 0, 12, 0));

            LinearLayout metaCol = new LinearLayout(context);
            metaCol.setOrientation(LinearLayout.VERTICAL);

            playerTitleTv = new TextView(context);
            playerTitleTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 15.5f);
            playerTitleTv.setTypeface(AndroidUtilities.bold());
            playerTitleTv.setTextColor(MusicStatsActivity.getTextPrimaryColor());
            playerTitleTv.setSingleLine(true);
            playerTitleTv.setEllipsize(TextUtils.TruncateAt.END);
            metaCol.addView(playerTitleTv);

            playerArtistTv = new TextView(context);
            playerArtistTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13);
            playerArtistTv.setTextColor(MusicStatsActivity.getTextSecondaryColor());
            playerArtistTv.setSingleLine(true);
            playerArtistTv.setEllipsize(TextUtils.TruncateAt.END);
            playerArtistTv.setPadding(0, AndroidUtilities.dp(2), 0, 0);
            metaCol.addView(playerArtistTv);

            playerStatusTv = new TextView(context);
            playerStatusTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 11.5f);
            playerStatusTv.setTextColor(MusicStatsActivity.getAccentColor());
            playerStatusTv.setSingleLine(true);
            playerStatusTv.setPadding(0, AndroidUtilities.dp(2), 0, 0);
            metaCol.addView(playerStatusTv);

            infoRow.addView(metaCol, new LinearLayout.LayoutParams(0, WC, 1.0f));
            playerCard.addView(infoRow, LayoutHelper.createLinear(MP, WC, 0, 0, 0, 10));

            // SeekBar + Timestamps
            playerSeekBar = new SeekBar(context);
            playerSeekBar.setMax(1000);
            try {
                playerSeekBar.getProgressDrawable().setColorFilter(new PorterDuffColorFilter(MusicStatsActivity.getAccentColor(), PorterDuff.Mode.SRC_IN));
                playerSeekBar.getThumb().setColorFilter(new PorterDuffColorFilter(MusicStatsActivity.getAccentColor(), PorterDuff.Mode.SRC_IN));
            } catch (Throwable ignored) {}
            playerSeekBar.setOnSeekBarChangeListener(new SeekBar.OnSeekBarChangeListener() {
                @Override
                public void onProgressChanged(SeekBar seekBar, int progress, boolean fromUser) {
                    if (fromUser) {
                        MessageObject playing = MediaController.getInstance().getPlayingMessageObject();
                        if (playing != null) {
                            int dur = (int) playing.getDuration();
                            playerElapsedTv.setText(formatTimeMs(Math.round((progress / 1000f) * dur)));
                        }
                    }
                }
                @Override
                public void onStartTrackingTouch(SeekBar seekBar) {
                    isSeeking = true;
                }
                @Override
                public void onStopTrackingTouch(SeekBar seekBar) {
                    isSeeking = false;
                    MessageObject playing = MediaController.getInstance().getPlayingMessageObject();
                    if (playing != null) {
                        MediaController.getInstance().seekToProgress(playing, seekBar.getProgress() / 1000f);
                    }
                }
            });
            playerCard.addView(playerSeekBar, LayoutHelper.createLinear(MP, WC, 0, 0, 0, 2));

            LinearLayout timeRow = new LinearLayout(context);
            timeRow.setOrientation(LinearLayout.HORIZONTAL);
            playerElapsedTv = new TextView(context);
            playerElapsedTv.setText("0:00");
            playerElapsedTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 11);
            playerElapsedTv.setTextColor(MusicStatsActivity.getTextSecondaryColor());
            timeRow.addView(playerElapsedTv, new LinearLayout.LayoutParams(0, WC, 1.0f));

            playerTotalTv = new TextView(context);
            playerTotalTv.setText("0:00");
            playerTotalTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 11);
            playerTotalTv.setTextColor(MusicStatsActivity.getTextSecondaryColor());
            timeRow.addView(playerTotalTv, LayoutHelper.createLinear(WC, WC));
            playerCard.addView(timeRow, LayoutHelper.createLinear(MP, WC, 4, 0, 4, 8));

            // Controls Row
            LinearLayout controlsRow = new LinearLayout(context);
            controlsRow.setOrientation(LinearLayout.HORIZONTAL);
            controlsRow.setGravity(Gravity.CENTER);

            int iconColor = Theme.getColor(Theme.key_windowBackgroundWhiteBlackText);
            playIconRes = getResDrawable("ic_play", "msg_play", "ic_playinline");
            pauseIconRes = getResDrawable("ic_pause", "msg_pause", "ic_pauseinline");
            int prevRes = getResDrawable("player_prev", "msg_arrow_back");
            int shuffleRes = getResDrawable("player_new_shuffle", "msg_shuffle");
            int repeatRes = getResDrawable("player_new_repeatall", "player_new_repeat_off");

            btnShuffle = new ImageView(context);
            btnShuffle.setScaleType(ImageView.ScaleType.CENTER);
            if (shuffleRes != 0) btnShuffle.setImageResource(shuffleRes);
            btnShuffle.setColorFilter(new PorterDuffColorFilter(iconColor, PorterDuff.Mode.SRC_IN));
            btnShuffle.setBackground(Theme.createSelectorDrawable(Theme.getColor(Theme.key_listSelector), 1));
            btnShuffle.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    CollectionPlayer.toggleShuffleMode();
                    updatePlayerUi();
                }
            });
            controlsRow.addView(btnShuffle, LayoutHelper.createLinear(40, 40, 0, 0, 10, 0));

            ImageView btnPrev = new ImageView(context);
            btnPrev.setScaleType(ImageView.ScaleType.CENTER);
            if (prevRes != 0) btnPrev.setImageResource(prevRes);
            btnPrev.setColorFilter(new PorterDuffColorFilter(iconColor, PorterDuff.Mode.SRC_IN));
            btnPrev.setBackground(Theme.createSelectorDrawable(Theme.getColor(Theme.key_listSelector), 1));
            btnPrev.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    CollectionPlayer.setQueue(currentSongs, collectionType);
                    CollectionPlayer.playPrev(context);
                }
            });
            controlsRow.addView(btnPrev, LayoutHelper.createLinear(44, 44, 0, 0, 12, 0));

            btnPlayPause = new ImageView(context);
            btnPlayPause.setScaleType(ImageView.ScaleType.CENTER);
            if (playIconRes != 0) btnPlayPause.setImageResource(playIconRes);
            btnPlayPause.setColorFilter(new PorterDuffColorFilter(Color.WHITE, PorterDuff.Mode.SRC_IN));
            btnPlayPause.setBackground(Theme.createSimpleSelectorRoundRectDrawable(AndroidUtilities.dp(26), MusicStatsActivity.getAccentColor(), 0x33FFFFFF));
            btnPlayPause.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    CollectionPlayer.togglePlayPause(currentSongs, collectionType, context);
                    updatePlayerUi();
                }
            });
            controlsRow.addView(btnPlayPause, LayoutHelper.createLinear(52, 52, 0, 0, 12, 0));

            ImageView btnNext = new ImageView(context);
            btnNext.setScaleType(ImageView.ScaleType.CENTER);
            if (prevRes != 0) btnNext.setImageResource(prevRes);
            btnNext.setRotation(180f);
            btnNext.setColorFilter(new PorterDuffColorFilter(iconColor, PorterDuff.Mode.SRC_IN));
            btnNext.setBackground(Theme.createSelectorDrawable(Theme.getColor(Theme.key_listSelector), 1));
            btnNext.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    CollectionPlayer.setQueue(currentSongs, collectionType);
                    CollectionPlayer.playNext(context);
                }
            });
            controlsRow.addView(btnNext, LayoutHelper.createLinear(44, 44, 0, 0, 10, 0));

            btnAutoNext = new ImageView(context);
            btnAutoNext.setScaleType(ImageView.ScaleType.CENTER);
            if (repeatRes != 0) btnAutoNext.setImageResource(repeatRes);
            btnAutoNext.setColorFilter(new PorterDuffColorFilter(iconColor, PorterDuff.Mode.SRC_IN));
            btnAutoNext.setBackground(Theme.createSelectorDrawable(Theme.getColor(Theme.key_listSelector), 1));
            btnAutoNext.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    CollectionPlayer.toggleAutoPlayNext();
                    updatePlayerUi();
                }
            });
            controlsRow.addView(btnAutoNext, LayoutHelper.createLinear(40, 40));

            playerCard.addView(controlsRow, LayoutHelper.createLinear(MP, WC));
            root.addView(playerCard, LayoutHelper.createLinear(MP, WC, 16, 12, 16, 12));

            // Scrollable track list
            ScrollView sv = new ScrollView(context);
            sv.setFillViewport(true);
            sv.setClipToPadding(false);
            sv.setVerticalScrollBarEnabled(false);
            root.addView(sv, new LinearLayout.LayoutParams(MP, 0, 1.0f));

            LinearLayout content = new LinearLayout(context);
            content.setOrientation(LinearLayout.VERTICAL);
            content.setClipToPadding(false);
            content.setPadding(
                AndroidUtilities.dp(16),
                0,
                AndroidUtilities.dp(16),
                AndroidUtilities.dp(28) + getBottomNavInset()
            );
            sv.addView(content, LayoutHelper.createFrame(MP, WC));

            LinearLayout listCard = MusicStatsActivity.createSectionContainer(context);
            listCard.addView(MusicStatsActivity.createHeaderCell(context, isRu ? "Треки" : "Tracks"), LayoutHelper.createLinear(MP, WC));

            emptyTv = new TextView(context);
            emptyTv.setText(isRu ? "В этой подборке пока нет треков" : "No tracks in this playlist yet");
            emptyTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 14);
            emptyTv.setTextColor(MusicStatsActivity.getTextSecondaryColor());
            emptyTv.setGravity(Gravity.CENTER);
            emptyTv.setPadding(0, AndroidUtilities.dp(24), 0, AndroidUtilities.dp(24));
            emptyTv.setVisibility(View.GONE);
            listCard.addView(emptyTv, LayoutHelper.createLinear(MP, WC));

            tracksContainer = new LinearLayout(context);
            tracksContainer.setOrientation(LinearLayout.VERTICAL);
            listCard.addView(tracksContainer, LayoutHelper.createLinear(MP, WC));

            content.addView(listCard, LayoutHelper.createLinear(MP, WC));

            final Context fCtx = context;
            updateListRunnable = new Runnable() {
                @Override
                public void run() {
                    updateList(fCtx);
                    updatePlayerUi();
                }
            };

            updateList(context);
            updatePlayerUi();
            playerHandler.postDelayed(progressTicker, 500L);
            return fragmentView;
        }

        private void updatePlayerUi() {
            if (playerTitleTv == null) return;
            boolean isRu = isRussian();
            MessageObject playing = MediaController.getInstance().getPlayingMessageObject();
            SongItem qSong = CollectionPlayer.getCurrentSong();

            if (playing != null && (qSong != null || playing.isMusic())) {
                String t = playing.getMusicTitle();
                String a = playing.getMusicAuthor();
                if (TextUtils.isEmpty(t) && qSong != null) t = qSong.title;
                if (TextUtils.isEmpty(a) && qSong != null) a = qSong.artist;
                playerTitleTv.setText(!TextUtils.isEmpty(t) ? t : (isRu ? "Трек" : "Track"));
                playerArtistTv.setText(!TextUtils.isEmpty(a) ? a : (isRu ? "Неизвестный исполнитель" : "Unknown Artist"));
                boolean paused = MediaController.getInstance().isMessagePaused();
                if (paused ? playIconRes != 0 : pauseIconRes != 0) btnPlayPause.setImageResource(paused ? playIconRes : pauseIconRes);

                int dur = (int) playing.getDuration();
                float prog = playing.audioProgress;
                if (!isSeeking && playerSeekBar != null) {
                    playerSeekBar.setProgress(Math.max(0, Math.min(1000, Math.round(prog * 1000))));
                    playerElapsedTv.setText(formatTimeMs(Math.round(prog * dur)));
                }
                playerTotalTv.setText(formatTimeMs(dur));
            } else if (qSong != null) {
                playerTitleTv.setText(qSong.title);
                playerArtistTv.setText(qSong.artist);
                if (playIconRes != 0) btnPlayPause.setImageResource(playIconRes);
                if (!isSeeking && playerSeekBar != null) playerSeekBar.setProgress(0);
                playerElapsedTv.setText("0:00");
                playerTotalTv.setText(formatTimeMs((int) qSong.trackDurationSec));
            } else {
                playerTitleTv.setText(isRu ? (collectionType == 0 ? "Подборка «Любимые»" : "Подборка «Прошлое»") : (collectionType == 0 ? "Mix: Favorites" : "Mix: Flashback"));
                playerArtistTv.setText(isRu ? "Нажмите ▶ чтобы включить плеер" : "Tap ▶ to start playing");
                if (playIconRes != 0) btnPlayPause.setImageResource(playIconRes);
                if (!isSeeking && playerSeekBar != null) playerSeekBar.setProgress(0);
                playerElapsedTv.setText("0:00");
                playerTotalTv.setText("0:00");
            }

            int idx = CollectionPlayer.getCurrentIndex();
            int total = currentSongs.size();
            if (idx >= 0 && total > 0) {
                playerStatusTv.setText((isRu ? "Трек " : "Track ") + (idx + 1) + " / " + total + (CollectionPlayer.isAutoPlayNext() ? (isRu ? " • Автопереход вкл." : " • Auto-next on") : ""));
            } else {
                playerStatusTv.setText(StatsStore.formatTracksCount(total, isRu) + (CollectionPlayer.isAutoPlayNext() ? (isRu ? " • Автопереход вкл." : " • Auto-next on") : ""));
            }

            int activeTint = MusicStatsActivity.getAccentColor();
            int inactiveTint = Theme.getColor(Theme.key_windowBackgroundWhiteGrayIcon);
            if (btnShuffle != null) {
                btnShuffle.setColorFilter(new PorterDuffColorFilter(CollectionPlayer.isShuffleMode() ? activeTint : inactiveTint, PorterDuff.Mode.SRC_IN));
            }
            if (btnAutoNext != null) {
                btnAutoNext.setColorFilter(new PorterDuffColorFilter(CollectionPlayer.isAutoPlayNext() ? activeTint : inactiveTint, PorterDuff.Mode.SRC_IN));
            }
        }

        private void updateList(Context context) {
            if (tracksContainer == null || context == null) return;
            boolean isRu = isRussian();
            List<SongItem> songs = (collectionType == 0)
                ? StatsStore.getInstance().getWeeklyFavorites(50)
                : StatsStore.getInstance().getPastFavorites(50);

            currentSongs = songs != null ? songs : new ArrayList<SongItem>();

            if (currentSongs.isEmpty()) {
                emptyTv.setVisibility(View.VISIBLE);
                tracksContainer.setVisibility(View.GONE);
                return;
            }

            emptyTv.setVisibility(View.GONE);
            tracksContainer.setVisibility(View.VISIBLE);
            tracksContainer.removeAllViews();

            for (int i = 0; i < currentSongs.size(); i++) {
                final int pos = i;
                final SongItem s = currentSongs.get(i);
                SongRowHolder holder = SongRowHolder.create(context, s.title, s.artist);
                holder.bindSong(i, s, 0, isRu, false, i < currentSongs.size() - 1);
                holder.subTv.setText(s.artist);
                holder.valTv.setText(s.playCount > 0 ? (s.playCount + (isRu ? " просл." : " plays")) : "");
                View row = holder.root;
                final Context fCtx = context;
                row.setOnClickListener(new View.OnClickListener() {
                    @Override
                    public void onClick(View v) {
                        CollectionPlayer.playQueueAt(currentSongs, pos, collectionType, fCtx);
                    }
                });
                row.setOnLongClickListener(new View.OnLongClickListener() {
                    @Override
                    public boolean onLongClick(View v) {
                        showTrackOptions(FullCollectionActivity.this, v, s, fCtx);
                        return true;
                    }
                });
                tracksContainer.addView(row, LayoutHelper.createLinear(MP, WC));
            }
        }
    }

    public static class FullTopArtistsActivity extends BaseFragment {
        public static WeakReference<FullTopArtistsActivity> currentRef = null;
        public Runnable updateListRunnable;
        private final Calendar selectedMonthCal = Calendar.getInstance();
        private LinearLayout artistsContainer;
        private final Handler liveHandler = new Handler(Looper.getMainLooper());
        private Runnable liveTicker;

        @Override
        public void onFragmentDestroy() {
            super.onFragmentDestroy();
            liveHandler.removeCallbacksAndMessages(null);
            if (currentRef != null && currentRef.get() == this) {
                currentRef = null;
            }
        }
        private TextView emptyTv;

        @Override
        public View createView(final Context context) {
            if (actionBar == null) {
                actionBar = createActionBar(context);
            }
            actionBar.setBackButtonDrawable(new BackDrawable(false));
            actionBar.setTitle(isRussian() ? "Любимые исполнители" : "Favorite Artists");
            styleActionBarM3(actionBar, context);
            actionBar.setActionBarMenuOnItemClick(new ActionBar.ActionBarMenuOnItemClick() {
                @Override
                public void onItemClick(int id) {
                    if (id == -1) finishFragment();
                }
            });

            ScrollView scrollView = new ScrollView(context);
            scrollView.setFillViewport(true);
            scrollView.setClipToPadding(false);
            scrollView.setVerticalScrollBarEnabled(false);
            scrollView.setBackgroundColor(MusicStatsActivity.getTabBgColor());
            fragmentView = scrollView;

            LinearLayout content = new LinearLayout(context);
            content.setOrientation(LinearLayout.VERTICAL);
            content.setClipToPadding(false);
            content.setPadding(
                AndroidUtilities.dp(16),
                AndroidUtilities.dp(12),
                AndroidUtilities.dp(16),
                AndroidUtilities.dp(28) + getBottomNavInset()
            );
            scrollView.addView(content, LayoutHelper.createFrame(MP, WC));

            LinearLayout card = MusicStatsActivity.createSectionContainer(context);

            int arrowRes = getResDrawable("msg_arrow_back", "ic_ab_back");
            int arrowTint = Theme.getColor(Theme.key_windowBackgroundWhiteBlueText);
            final ImageView btnPrevMonth = new ImageView(context);
            btnPrevMonth.setScaleType(ImageView.ScaleType.CENTER);
            if (arrowRes != 0) btnPrevMonth.setImageResource(arrowRes);
            btnPrevMonth.setColorFilter(new PorterDuffColorFilter(arrowTint, PorterDuff.Mode.SRC_IN));
            btnPrevMonth.setBackground(Theme.createSelectorDrawable(Theme.getColor(Theme.key_listSelector), 1));
            btnPrevMonth.setLayoutParams(LayoutHelper.createLinear(30, 30));

            final TextView monthChip = MusicStatsActivity.createHeaderChip(context, "");

            final ImageView btnNextMonth = new ImageView(context);
            btnNextMonth.setScaleType(ImageView.ScaleType.CENTER);
            if (arrowRes != 0) btnNextMonth.setImageResource(arrowRes);
            btnNextMonth.setRotation(180f);
            btnNextMonth.setColorFilter(new PorterDuffColorFilter(arrowTint, PorterDuff.Mode.SRC_IN));
            btnNextMonth.setBackground(Theme.createSelectorDrawable(Theme.getColor(Theme.key_listSelector), 1));
            btnNextMonth.setLayoutParams(LayoutHelper.createLinear(30, 30));

            card.addView(MusicStatsActivity.createHeaderWithChipsRow(context, isRussian() ? "Исполнители" : "Artists", btnPrevMonth, monthChip, btnNextMonth), LayoutHelper.createLinear(MP, WC));

            emptyTv = new TextView(context);
            emptyTv.setText(isRussian() ? "Пока нет данных за этот месяц." : "No statistics for this month.");
            emptyTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 14);
            emptyTv.setTextColor(MusicStatsActivity.getTextSecondaryColor());
            emptyTv.setGravity(Gravity.CENTER);
            emptyTv.setPadding(0, AndroidUtilities.dp(24), 0, AndroidUtilities.dp(24));
            card.addView(emptyTv);

            artistsContainer = new LinearLayout(context);
            artistsContainer.setOrientation(LinearLayout.VERTICAL);
            card.addView(artistsContainer, LayoutHelper.createLinear(MP, WC));
            MusicStatsActivity.addSection(context, content, card);

            final Runnable updateMonthView = new Runnable() {
                @Override
                public void run() {
                    boolean isRu = isRussian();
                    Calendar nowCal = Calendar.getInstance();
                    boolean isCurrentMonth = (selectedMonthCal.get(Calendar.YEAR) == nowCal.get(Calendar.YEAR) && selectedMonthCal.get(Calendar.MONTH) == nowCal.get(Calendar.MONTH));
                    boolean isFutureMonth = (selectedMonthCal.compareTo(nowCal) > 0);
                    btnNextMonth.setEnabled(!isCurrentMonth && !isFutureMonth);
                    btnNextMonth.setAlpha((!isCurrentMonth && !isFutureMonth) ? 1.0f : 0.3f);

                    SimpleDateFormat sdf = new SimpleDateFormat(isRu ? "LLL yyyy" : "MMM yyyy", isRu ? Locale.forLanguageTag("ru") : Locale.US);
                    monthChip.setText(capitalizeFirst(sdf.format(selectedMonthCal.getTime())) + " ▾");

                    List<ArtistItem> artists = StatsStore.getInstance().getTopArtistsForMonth(selectedMonthCal.get(Calendar.YEAR), selectedMonthCal.get(Calendar.MONTH), -1);

                    if (artists.isEmpty()) {
                        artistsContainer.removeAllViews();
                        emptyTv.setVisibility(View.VISIBLE);
                        artistsContainer.setVisibility(View.GONE);
                        return;
                    }

                    emptyTv.setVisibility(View.GONE);
                    artistsContainer.setVisibility(View.VISIBLE);

                    long maxSec = 1;
                    for (ArtistItem a : artists) {
                        if (a.totalSeconds > maxSec) maxSec = a.totalSeconds;
                    }

                    if (artistsContainer.getChildCount() == artists.size()) {
                        boolean canReuse = true;
                        for (int i = 0; i < artists.size(); i++) {
                            View v = artistsContainer.getChildAt(i);
                            ArtistRowHolder h = (v != null && v.getTag() instanceof ArtistRowHolder) ? (ArtistRowHolder) v.getTag() : null;
                            if (h == null || !h.artist.equals(artists.get(i).artist)) {
                                canReuse = false;
                                break;
                            }
                        }
                        if (canReuse) {
                            for (int i = 0; i < artists.size(); i++) {
                                ArtistItem a = artists.get(i);
                                ArtistRowHolder h = (ArtistRowHolder) artistsContainer.getChildAt(i).getTag();
                                h.bindArtist(i, a, maxSec, isRu, true, i < artists.size() - 1);
                            }
                            return;
                        }
                    }

                    artistsContainer.removeAllViews();
                    for (int i = 0; i < artists.size(); i++) {
                        ArtistItem a = artists.get(i);
                        ArtistRowHolder holder = ArtistRowHolder.create(context, a.artist);
                        holder.bindArtist(i, a, maxSec, isRu, true, i < artists.size() - 1);
                        final String fullArtistName = a.artist;
                        holder.root.setOnClickListener(new View.OnClickListener() {
                            @Override
                            public void onClick(View v) {
                                showArtistStatsDialog(fullArtistName, context);
                            }
                        });
                        artistsContainer.addView(holder.root, LayoutHelper.createLinear(MP, WC));
                    }
                }
            };

            btnPrevMonth.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    selectedMonthCal.add(Calendar.MONTH, -1);
                    updateMonthView.run();
                }
            });
            btnNextMonth.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    selectedMonthCal.add(Calendar.MONTH, 1);
                    updateMonthView.run();
                }
            });
            monthChip.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    boolean isRu = isRussian();
                    SimpleDateFormat sdf = new SimpleDateFormat(isRu ? "LLLL yyyy" : "MMMM yyyy", isRu ? Locale.forLanguageTag("ru") : Locale.US);
                    final int months = 24;
                    String[] labels = new String[months];
                    Calendar cal = Calendar.getInstance();
                    int selected = -1;
                    for (int i = 0; i < months; i++) {
                        labels[i] = capitalizeFirst(sdf.format(cal.getTime()));
                        if (cal.get(Calendar.YEAR) == selectedMonthCal.get(Calendar.YEAR) && cal.get(Calendar.MONTH) == selectedMonthCal.get(Calendar.MONTH)) {
                            selected = i;
                        }
                        cal.add(Calendar.MONTH, -1);
                    }
                    MusicStatsActivity.showCustomDropdown(context, v, labels, selected, new OnDropdownSelectedListener() {
                        @Override
                        public void onSelected(int index) {
                            Calendar target = Calendar.getInstance();
                            target.add(Calendar.MONTH, -index);
                            selectedMonthCal.set(Calendar.DAY_OF_MONTH, 1);
                            selectedMonthCal.set(Calendar.YEAR, target.get(Calendar.YEAR));
                            selectedMonthCal.set(Calendar.MONTH, target.get(Calendar.MONTH));
                            updateMonthView.run();
                        }
                    });
                }
            });

            currentRef = new WeakReference<FullTopArtistsActivity>(this);
            updateListRunnable = updateMonthView;
            updateMonthView.run();

            liveTicker = new Runnable() {
                @Override
                public void run() {
                    if (fragmentView != null && fragmentView.getWindowToken() != null) {
                        updateMonthView.run();
                        liveHandler.postDelayed(this, 1500L);
                    }
                }
            };
            liveHandler.postDelayed(liveTicker, 1500L);
            return fragmentView;
        }
    }

    public static GradientDrawable createCircleDrawable(int bgColor, int strokeColor, int strokeWidthPx) {
        GradientDrawable gd = new GradientDrawable();
        gd.setShape(GradientDrawable.OVAL);
        gd.setColor(bgColor);
        if (strokeColor != 0 && strokeWidthPx > 0) {
            gd.setStroke(strokeWidthPx, strokeColor);
        }
        return gd;
    }

    public static String formatStreakDaysSuffix(int days, boolean isRu) {
        if (!isRu) {
            return days == 1 ? "day in a row" : "days in a row";
        }
        int rem100 = days % 100;
        int rem10 = days % 10;
        if (rem100 >= 11 && rem100 <= 19) {
            return "дней подряд";
        }
        if (rem10 == 1) {
            return "день подряд";
        }
        if (rem10 >= 2 && rem10 <= 4) {
            return "дня подряд";
        }
        return "дней подряд";
    }

    public static String formatStreakDays(int days, boolean isRu) {
        if (!isRu) {
            return days + (days == 1 ? " day in a row" : " days in a row");
        }
        int rem100 = days % 100;
        int rem10 = days % 10;
        if (rem100 >= 11 && rem100 <= 19) {
            return days + " дней подряд";
        }
        if (rem10 == 1) {
            return days + " день подряд";
        }
        if (rem10 >= 2 && rem10 <= 4) {
            return days + " дня подряд";
        }
        return days + " дней подряд";
    }

    private static class SongRowHolder {
        final String title;
        final String artist;
        final LinearLayout root;
        final TextView rankTv;
        final TextView titleTv;
        final TextView subTv;
        final TextView valTv;
        final View meterFill;
        final View meterTrack;
        final LinearLayout meterBox;
        final View divider;

        SongRowHolder(String title, String artist, LinearLayout root, TextView rankTv, TextView titleTv, TextView subTv, TextView valTv, LinearLayout meterBox, View meterFill, View meterTrack, View divider) {
            this.title = title;
            this.artist = artist;
            this.root = root;
            this.rankTv = rankTv;
            this.titleTv = titleTv;
            this.subTv = subTv;
            this.valTv = valTv;
            this.meterBox = meterBox;
            this.meterFill = meterFill;
            this.meterTrack = meterTrack;
            this.divider = divider;
        }

        static SongRowHolder create(Context context, String title, String artist) {
            M3Palette pal = M3Palette.resolve(context);
            LinearLayout root = new LinearLayout(context);
            root.setOrientation(LinearLayout.VERTICAL);
            root.setClickable(true);
            root.setFocusable(true);
            root.setBackground(createM3Ripple(Color.TRANSPARENT, (pal.onSurface & 0x00FFFFFF) | 0x18000000, 0, 0, 0));

            LinearLayout row = new LinearLayout(context);
            row.setOrientation(LinearLayout.HORIZONTAL);
            row.setGravity(Gravity.CENTER_VERTICAL);
            row.setPadding(AndroidUtilities.dp(16), AndroidUtilities.dp(10), AndroidUtilities.dp(16), AndroidUtilities.dp(6));

            TextView rankTv = new TextView(context);
            rankTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 12.5f);
            rankTv.setTypeface(AndroidUtilities.bold());
            rankTv.setGravity(Gravity.CENTER);
            row.addView(rankTv, LayoutHelper.createLinear(34, 34, 0, 0, 12, 0));

            LinearLayout col = new LinearLayout(context);
            col.setOrientation(LinearLayout.VERTICAL);

            TextView titleTv = new TextView(context);
            titleTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 15.5f);
            titleTv.setTypeface(AndroidUtilities.bold());
            titleTv.setSingleLine(true);
            titleTv.setEllipsize(TextUtils.TruncateAt.END);
            col.addView(titleTv);

            TextView subTv = new TextView(context);
            subTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13);
            subTv.setSingleLine(true);
            subTv.setEllipsize(TextUtils.TruncateAt.END);
            subTv.setPadding(0, AndroidUtilities.dp(1), 0, 0);
            col.addView(subTv);

            row.addView(col, new LinearLayout.LayoutParams(0, WC, 1.0f));

            TextView valTv = new TextView(context);
            valTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13.5f);
            valTv.setTypeface(AndroidUtilities.bold());
            valTv.setGravity(Gravity.RIGHT);
            row.addView(valTv, LayoutHelper.createLinear(WC, WC, 8, 0, 0, 0));

            root.addView(row, LayoutHelper.createLinear(MP, WC));

            LinearLayout meterBox = new LinearLayout(context);
            meterBox.setOrientation(LinearLayout.HORIZONTAL);
            meterBox.setWeightSum(1.0f);
            View meterFill = new View(context);
            View meterTrack = new View(context);
            meterBox.addView(meterFill, new LinearLayout.LayoutParams(0, AndroidUtilities.dp(3), 0.5f));
            meterBox.addView(meterTrack, new LinearLayout.LayoutParams(0, AndroidUtilities.dp(3), 0.5f));
            root.addView(meterBox, LayoutHelper.createLinear(MP, 3, 67, 0, 21, 8));

            View divider = new View(context);
            divider.setBackgroundColor((pal.outlineVariant & 0x00FFFFFF) | 0x66000000);
            root.addView(divider, LayoutHelper.createLinear(MP, 1, 62, 0, 16, 0));

            SongRowHolder h = new SongRowHolder(title, artist, root, rankTv, titleTv, subTv, valTv, meterBox, meterFill, meterTrack, divider);
            root.setTag(h);
            return h;
        }

        static void styleBadge(TextView rankTv, int index, boolean isPlaying) {
            M3Palette pal = M3Palette.resolve(rankTv.getContext());
            if (isPlaying) {
                rankTv.setText("▶");
                rankTv.setTextColor(pal.playingFg);
                rankTv.setBackground(createM3Shape(pal.playingBg, 999, 999, 0));
            } else if (index < 3) {
                rankTv.setText(String.valueOf(index + 1));
                rankTv.setTextColor(pal.onPrimaryContainer);
                rankTv.setBackground(createM3Shape(pal.primaryContainer, 999, 999, 0));
            } else {
                rankTv.setText(String.valueOf(index + 1));
                rankTv.setTextColor(pal.onSurfaceVariant);
                rankTv.setBackground(createM3Shape(pal.surfaceContainerHigh, 999, 999, 0));
            }
        }

        void bindSong(int index, SongItem s, int maxPlays, boolean isRu, boolean showMeter, boolean needDivider) {
            boolean isPlaying = isCurrentlyPlayingSong(s.artist, s.title);
            int pCount = Math.max(s.playCount, s.listenTimeSec >= 20 ? 1 : 0);
            int acc = MusicStatsActivity.getAccentColor();
            int green = Theme.getColor(Theme.key_windowBackgroundWhiteGreenText);
            if (green == 0) green = 0xFF10B981;

            styleBadge(rankTv, index, isPlaying);
            titleTv.setText(s.title);
            titleTv.setTextColor(isPlaying ? green : MusicStatsActivity.getTextPrimaryColor());

            String subStr = s.artist;
            if (pCount > 0) {
                subStr += " • " + pCount + (isRu ? " прослуш." : " plays");
            }
            subTv.setText(subStr);
            subTv.setTextColor(isPlaying ? green : MusicStatsActivity.getTextSecondaryColor());

            valTv.setText(showMeter ? formatTrackDuration(s.listenTimeSec) : MusicStatsActivity.formatSongSub(s, isRu));
            valTv.setTextColor(isPlaying ? green : (index < 3 ? acc : MusicStatsActivity.getTextSecondaryColor()));

            if (showMeter && maxPlays > 0) {
                meterBox.setVisibility(View.VISIBLE);
                float share = Math.max(0.05f, Math.min(1.0f, (float) pCount / (float) maxPlays));
                ((LinearLayout.LayoutParams) meterFill.getLayoutParams()).weight = share;
                ((LinearLayout.LayoutParams) meterTrack.getLayoutParams()).weight = Math.max(0.0f, 1.0f - share);
                meterFill.setBackground(Theme.createRoundRectDrawable(AndroidUtilities.dp(2), isPlaying ? green : acc));
                meterTrack.setBackgroundColor(Color.TRANSPARENT);
                meterBox.requestLayout();
            } else {
                meterBox.setVisibility(View.GONE);
            }
            divider.setVisibility(needDivider ? View.VISIBLE : View.GONE);
        }
    }

    private static class ArtistRowHolder {
        final String artist;
        final LinearLayout root;
        final TextView rankTv;
        final TextView nameTv;
        final TextView subTv;
        final TextView timeTv;
        final LinearLayout meterBox;
        final View meterFill;
        final View meterTrack;
        final View divider;

        ArtistRowHolder(String artist, LinearLayout root, TextView rankTv, TextView nameTv, TextView subTv, TextView timeTv, LinearLayout meterBox, View meterFill, View meterTrack, View divider) {
            this.artist = artist;
            this.root = root;
            this.rankTv = rankTv;
            this.nameTv = nameTv;
            this.subTv = subTv;
            this.timeTv = timeTv;
            this.meterBox = meterBox;
            this.meterFill = meterFill;
            this.meterTrack = meterTrack;
            this.divider = divider;
        }

        static ArtistRowHolder create(Context context, String artist) {
            M3Palette pal = M3Palette.resolve(context);
            LinearLayout root = new LinearLayout(context);
            root.setOrientation(LinearLayout.VERTICAL);
            root.setClickable(true);
            root.setFocusable(true);
            root.setBackground(createM3Ripple(Color.TRANSPARENT, (pal.onSurface & 0x00FFFFFF) | 0x18000000, 0, 0, 0));

            LinearLayout row = new LinearLayout(context);
            row.setOrientation(LinearLayout.HORIZONTAL);
            row.setGravity(Gravity.CENTER_VERTICAL);
            row.setPadding(AndroidUtilities.dp(16), AndroidUtilities.dp(10), AndroidUtilities.dp(16), AndroidUtilities.dp(6));

            TextView rankTv = new TextView(context);
            rankTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 12.5f);
            rankTv.setTypeface(AndroidUtilities.bold());
            rankTv.setGravity(Gravity.CENTER);
            row.addView(rankTv, LayoutHelper.createLinear(34, 34, 0, 0, 12, 0));

            LinearLayout col = new LinearLayout(context);
            col.setOrientation(LinearLayout.VERTICAL);

            TextView nameTv = new TextView(context);
            nameTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 15.5f);
            nameTv.setTypeface(AndroidUtilities.bold());
            nameTv.setSingleLine(true);
            nameTv.setEllipsize(TextUtils.TruncateAt.END);
            col.addView(nameTv);

            TextView subTv = new TextView(context);
            subTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13);
            subTv.setSingleLine(true);
            subTv.setEllipsize(TextUtils.TruncateAt.END);
            subTv.setPadding(0, AndroidUtilities.dp(1), 0, 0);
            col.addView(subTv);

            row.addView(col, new LinearLayout.LayoutParams(0, WC, 1.0f));

            TextView timeTv = new TextView(context);
            timeTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13.5f);
            timeTv.setTypeface(AndroidUtilities.bold());
            timeTv.setGravity(Gravity.RIGHT);
            row.addView(timeTv, LayoutHelper.createLinear(WC, WC, 8, 0, 0, 0));

            root.addView(row, LayoutHelper.createLinear(MP, WC));

            LinearLayout meterBox = new LinearLayout(context);
            meterBox.setOrientation(LinearLayout.HORIZONTAL);
            meterBox.setWeightSum(1.0f);
            View meterFill = new View(context);
            View meterTrack = new View(context);
            meterBox.addView(meterFill, new LinearLayout.LayoutParams(0, AndroidUtilities.dp(3), 0.5f));
            meterBox.addView(meterTrack, new LinearLayout.LayoutParams(0, AndroidUtilities.dp(3), 0.5f));
            root.addView(meterBox, LayoutHelper.createLinear(MP, 3, 62, 0, 16, 8));

            View divider = new View(context);
            divider.setBackgroundColor((pal.outlineVariant & 0x00FFFFFF) | 0x66000000);
            root.addView(divider, LayoutHelper.createLinear(MP, 1, 62, 0, 16, 0));

            ArtistRowHolder h = new ArtistRowHolder(artist, root, rankTv, nameTv, subTv, timeTv, meterBox, meterFill, meterTrack, divider);
            root.setTag(h);
            return h;
        }

        void bindArtist(int index, ArtistItem a, long maxSec, boolean isRu, boolean showMeter, boolean needDivider) {
            boolean isPlaying = isCurrentlyPlayingArtist(a.artist);
            int acc = MusicStatsActivity.getAccentColor();
            int green = Theme.getColor(Theme.key_windowBackgroundWhiteGreenText);
            if (green == 0) green = 0xFF10B981;

            SongRowHolder.styleBadge(rankTv, index, isPlaying);
            nameTv.setText(a.artist);
            nameTv.setTextColor(isPlaying ? green : MusicStatsActivity.getTextPrimaryColor());

            subTv.setText(MusicStatsActivity.formatArtistSub(a, isRu));
            subTv.setTextColor(isPlaying ? green : MusicStatsActivity.getTextSecondaryColor());

            timeTv.setText(showMeter ? formatTrackDuration(a.totalSeconds) : formatDuration(a.totalSeconds, isRu));
            timeTv.setTextColor(isPlaying ? green : (index < 3 ? acc : MusicStatsActivity.getTextSecondaryColor()));

            if (showMeter && maxSec > 0) {
                meterBox.setVisibility(View.VISIBLE);
                float share = Math.max(0.05f, Math.min(1.0f, (float) a.totalSeconds / (float) maxSec));
                ((LinearLayout.LayoutParams) meterFill.getLayoutParams()).weight = share;
                ((LinearLayout.LayoutParams) meterTrack.getLayoutParams()).weight = Math.max(0.0f, 1.0f - share);
                meterFill.setBackground(Theme.createRoundRectDrawable(AndroidUtilities.dp(2), isPlaying ? green : acc));
                meterTrack.setBackgroundColor(Color.TRANSPARENT);
                meterBox.requestLayout();
            } else {
                meterBox.setVisibility(View.GONE);
            }
            divider.setVisibility(needDivider ? View.VISIBLE : View.GONE);
        }
    }

    // =========================================================================
    // =========================================================================
    // CardDrawer: High-resolution vector renderer for shareable cards
    // =========================================================================
    // CardDrawer: High-resolution vector renderer for shareable cards
    // =========================================================================
    public static class CardDrawer {
        public static final int TYPE_STREAK = 0;
        public static final int TYPE_OVERVIEW = 1;
        public static final int TYPE_TOP = 2;
        public static final int TYPE_WEEKLY = 3;

        public static String formatStreakSuffix(int days, boolean isRu) {
            if (!isRu) return days == 1 ? "DAY IN A ROW" : "DAYS IN A ROW";
            int rem100 = days % 100;
            int rem10 = days % 10;
            if (rem100 >= 11 && rem100 <= 19) return "ДНЕЙ ПОДРЯД";
            if (rem10 == 1) return "ДЕНЬ ПОДРЯД";
            if (rem10 >= 2 && rem10 <= 4) return "ДНЯ ПОДРЯД";
            return "ДНЕЙ ПОДРЯД";
        }

        public void draw(Canvas canvas, int width, int height, boolean isDark,
                         int cardType, int streakStyle, int overviewPeriod, int topTarget, int topPeriod,
                         boolean isRu, boolean showAvatar, boolean showUsername, Bitmap avatarBitmap, String username, Bitmap customBg) {
            drawBackground(canvas, width, height, isDark, customBg);

            String badgeText;
            switch (cardType) {
                case TYPE_STREAK:
                    badgeText = isRu ? "УДАРНЫЙ РЕЖИМ" : "STREAK";
                    break;
                case TYPE_TOP:
                    badgeText = (topTarget == 0) ? (isRu ? "ТОП ПЕСЕН" : "TOP TRACKS") : (isRu ? "ЛЮБИМЫЕ ИСПОЛНИТЕЛИ" : "TOP ARTISTS");
                    break;
                case TYPE_WEEKLY:
                    badgeText = isRu ? "АКТИВНОСТЬ" : "ACTIVITY";
                    break;
                case TYPE_OVERVIEW:
                default:
                    badgeText = isRu ? "ОБЗОР МУЗЫКИ" : "MUSIC OVERVIEW";
                    break;
            }

            drawHeader(canvas, width, isDark, badgeText, isRu);
            drawFooter(canvas, width, height, isDark, isRu, showAvatar, showUsername, avatarBitmap, username);

            switch (cardType) {
                case TYPE_STREAK:
                    drawStreak(canvas, width, height, isDark, streakStyle, isRu);
                    break;
                case TYPE_TOP:
                    drawTop(canvas, width, height, isDark, topTarget, topPeriod, isRu);
                    break;
                case TYPE_WEEKLY:
                    drawWeekly(canvas, width, height, isDark, isRu);
                    break;
                case TYPE_OVERVIEW:
                default:
                    drawOverview(canvas, width, height, isDark, overviewPeriod, isRu);
                    break;
            }
        }

        private void drawBackground(Canvas canvas, int width, int height, boolean isDark, Bitmap customBg) {
            RectF cardRect = new RectF(0, 0, width, height);

            if (customBg != null) {
                Paint bmpPaint = new Paint(Paint.ANTI_ALIAS_FLAG | Paint.FILTER_BITMAP_FLAG);
                BitmapShader shader = new BitmapShader(customBg, Shader.TileMode.CLAMP, Shader.TileMode.CLAMP);
                Matrix matrix = new Matrix();
                float scale = Math.max((float) width / customBg.getWidth(), (float) height / customBg.getHeight());
                float dx = (width - customBg.getWidth() * scale) / 2.0f;
                float dy = (height - customBg.getHeight() * scale) / 2.0f;
                matrix.setScale(scale, scale);
                matrix.postTranslate(dx, dy);
                shader.setLocalMatrix(matrix);
                bmpPaint.setShader(shader);
                canvas.drawRoundRect(cardRect, 56, 56, bmpPaint);

                Paint overlay = new Paint(Paint.ANTI_ALIAS_FLAG);
                overlay.setColor(isDark ? 0xC80F172A : 0x99F8FAFC);
                canvas.drawRoundRect(cardRect, 56, 56, overlay);

                Paint borderPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
                borderPaint.setStyle(Paint.Style.STROKE);
                borderPaint.setStrokeWidth(3f);
                borderPaint.setColor(isDark ? 0x26FFFFFF : 0x1F000000);
                canvas.drawRoundRect(cardRect, 56, 56, borderPaint);
                return;
            }

            int preset = ShareStatsActivity.sGradientPreset;

            Path clipPath = new Path();
            clipPath.addRoundRect(cardRect, 56, 56, Path.Direction.CW);
            canvas.save();
            canvas.clipPath(clipPath);

            Paint bgPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            int[] baseColors;
            float[] basePositions = new float[]{0.0f, 0.28f, 0.58f, 0.82f, 1.0f};

            if (isDark) {
                switch (preset) {
                    case 1: // Cyber Neon
                        baseColors = new int[]{0xFF050814, 0xFF0A1026, 0xFF150B2E, 0xFF220828, 0xFF090616};
                        break;
                    case 2: // Deep Emerald
                        baseColors = new int[]{0xFF030E0F, 0xFF06181C, 0xFF0A2426, 0xFF051C1A, 0xFF020D0C};
                        break;
                    case 3: // Twilight Sunset
                        baseColors = new int[]{0xFF0C0614, 0xFF1B0B24, 0xFF2E0F2B, 0xFF381220, 0xFF140710};
                        break;
                    case 0: // Cosmic Aurora
                    default:
                        baseColors = new int[]{0xFF080B15, 0xFF130E2B, 0xFF1F103C, 0xFF2A103D, 0xFF120C24};
                        break;
                }
            } else {
                switch (preset) {
                    case 1: // Cyber Neon
                        baseColors = new int[]{0xFFFFF1F2, 0xFFFDF4FF, 0xFFF0FDF4, 0xFFECFEFF, 0xFFFFFBEB};
                        break;
                    case 2: // Deep Emerald
                        baseColors = new int[]{0xFFF0FDF4, 0xFFECFDF5, 0xFFF0FDFA, 0xFFECFEFF, 0xFFF7FEE7};
                        break;
                    case 3: // Twilight Sunset
                        baseColors = new int[]{0xFFFFF7ED, 0xFFFEF2F2, 0xFFFDF2F8, 0xFFFAF5FF, 0xFFFFFBEB};
                        break;
                    case 0: // Cosmic Aurora
                    default:
                        baseColors = new int[]{0xFFFAF5FF, 0xFFF5F3FF, 0xFFFDF2F8, 0xFFFFF1F2, 0xFFF0FDF4};
                        break;
                }
            }

            bgPaint.setShader(new LinearGradient(0, 0, width, height, baseColors, basePositions, Shader.TileMode.CLAMP));
            canvas.drawRect(cardRect, bgPaint);

            // Artistic multi-layer luminous ambient blooms (RadialGradients)
            Paint bloomPaint = new Paint(Paint.ANTI_ALIAS_FLAG);

            if (isDark) {
                switch (preset) {
                    case 1: // Cyber Neon
                        bloomPaint.setShader(new RadialGradient(width * 0.88f, height * 0.18f, width * 0.70f,
                            new int[]{0x66F43F5E, 0x33E11D48, 0x00881337}, null, Shader.TileMode.CLAMP));
                        canvas.drawPaint(bloomPaint);
                        bloomPaint.setShader(new RadialGradient(width * 0.10f, height * 0.50f, width * 0.65f,
                            new int[]{0x5500F0FF, 0x280284C7, 0x00082F49}, null, Shader.TileMode.CLAMP));
                        canvas.drawPaint(bloomPaint);
                        bloomPaint.setShader(new RadialGradient(width * 0.55f, height * 0.88f, width * 0.70f,
                            new int[]{0x558B5CF6, 0x256D28D9, 0x002E1065}, null, Shader.TileMode.CLAMP));
                        canvas.drawPaint(bloomPaint);
                        break;
                    case 2: // Deep Emerald
                        bloomPaint.setShader(new RadialGradient(width * 0.85f, height * 0.18f, width * 0.70f,
                            new int[]{0x6610B981, 0x33059669, 0x00064E3B}, null, Shader.TileMode.CLAMP));
                        canvas.drawPaint(bloomPaint);
                        bloomPaint.setShader(new RadialGradient(width * 0.12f, height * 0.45f, width * 0.65f,
                            new int[]{0x5514B8A6, 0x280D9488, 0x00134E4A}, null, Shader.TileMode.CLAMP));
                        canvas.drawPaint(bloomPaint);
                        bloomPaint.setShader(new RadialGradient(width * 0.78f, height * 0.85f, width * 0.70f,
                            new int[]{0x5006B6D4, 0x250891B2, 0x00164E63}, null, Shader.TileMode.CLAMP));
                        canvas.drawPaint(bloomPaint);
                        break;
                    case 3: // Twilight Sunset
                        bloomPaint.setShader(new RadialGradient(width * 0.85f, height * 0.18f, width * 0.70f,
                            new int[]{0x66F59E0B, 0x33D97706, 0x0078350F}, null, Shader.TileMode.CLAMP));
                        canvas.drawPaint(bloomPaint);
                        bloomPaint.setShader(new RadialGradient(width * 0.12f, height * 0.45f, width * 0.65f,
                            new int[]{0x5EFA5A5A, 0x2EF43F5E, 0x00881337}, null, Shader.TileMode.CLAMP));
                        canvas.drawPaint(bloomPaint);
                        bloomPaint.setShader(new RadialGradient(width * 0.78f, height * 0.85f, width * 0.70f,
                            new int[]{0x558B5CF6, 0x266D28D9, 0x002E1065}, null, Shader.TileMode.CLAMP));
                        canvas.drawPaint(bloomPaint);
                        break;
                    case 0: // Cosmic Aurora
                    default:
                        bloomPaint.setShader(new RadialGradient(width * 0.85f, height * 0.16f, width * 0.70f,
                            new int[]{0x668B5CF6, 0x33A855F7, 0x007C3AED}, null, Shader.TileMode.CLAMP));
                        canvas.drawPaint(bloomPaint);
                        bloomPaint.setShader(new RadialGradient(width * 0.12f, height * 0.42f, width * 0.65f,
                            new int[]{0x4D06B6D4, 0x243B82F6, 0x000F172A}, null, Shader.TileMode.CLAMP));
                        canvas.drawPaint(bloomPaint);
                        bloomPaint.setShader(new RadialGradient(width * 0.80f, height * 0.82f, width * 0.75f,
                            new int[]{0x55EC4899, 0x28F43F5E, 0x001E1B4B}, null, Shader.TileMode.CLAMP));
                        canvas.drawPaint(bloomPaint);
                        bloomPaint.setShader(new RadialGradient(width * 0.20f, height * 0.10f, width * 0.45f,
                            new int[]{0x3838BDF8, 0x1238BDF8, 0x00000000}, null, Shader.TileMode.CLAMP));
                        canvas.drawPaint(bloomPaint);
                        break;
                }
            } else {
                switch (preset) {
                    case 1: // Cyber Neon
                        bloomPaint.setShader(new RadialGradient(width * 0.88f, height * 0.18f, width * 0.70f,
                            new int[]{0x44FB7185, 0x22F43F5E, 0x00FFE4E6}, null, Shader.TileMode.CLAMP));
                        canvas.drawPaint(bloomPaint);
                        bloomPaint.setShader(new RadialGradient(width * 0.10f, height * 0.50f, width * 0.65f,
                            new int[]{0x4038BDF8, 0x1E0284C7, 0x00E0F2FE}, null, Shader.TileMode.CLAMP));
                        canvas.drawPaint(bloomPaint);
                        bloomPaint.setShader(new RadialGradient(width * 0.55f, height * 0.88f, width * 0.70f,
                            new int[]{0x3BF59E0B, 0x18D97706, 0x00FEF3C7}, null, Shader.TileMode.CLAMP));
                        canvas.drawPaint(bloomPaint);
                        break;
                    case 2: // Deep Emerald
                        bloomPaint.setShader(new RadialGradient(width * 0.85f, height * 0.18f, width * 0.70f,
                            new int[]{0x4434D399, 0x2010B981, 0x00D1FAE5}, null, Shader.TileMode.CLAMP));
                        canvas.drawPaint(bloomPaint);
                        bloomPaint.setShader(new RadialGradient(width * 0.12f, height * 0.45f, width * 0.65f,
                            new int[]{0x382DD4BF, 0x1A14B8A6, 0x00CCFBF1}, null, Shader.TileMode.CLAMP));
                        canvas.drawPaint(bloomPaint);
                        bloomPaint.setShader(new RadialGradient(width * 0.78f, height * 0.85f, width * 0.70f,
                            new int[]{0x32A3E635, 0x1684CC16, 0x00ECFCCB}, null, Shader.TileMode.CLAMP));
                        canvas.drawPaint(bloomPaint);
                        break;
                    case 3: // Twilight Sunset
                        bloomPaint.setShader(new RadialGradient(width * 0.85f, height * 0.18f, width * 0.70f,
                            new int[]{0x44FBBF24, 0x20F59E0B, 0x00FEF3C7}, null, Shader.TileMode.CLAMP));
                        canvas.drawPaint(bloomPaint);
                        bloomPaint.setShader(new RadialGradient(width * 0.12f, height * 0.45f, width * 0.65f,
                            new int[]{0x40FB7185, 0x1EF43F5E, 0x00FFE4E6}, null, Shader.TileMode.CLAMP));
                        canvas.drawPaint(bloomPaint);
                        bloomPaint.setShader(new RadialGradient(width * 0.78f, height * 0.85f, width * 0.70f,
                            new int[]{0x38A78BFA, 0x188B5CF6, 0x00EDE9FE}, null, Shader.TileMode.CLAMP));
                        canvas.drawPaint(bloomPaint);
                        break;
                    case 0: // Cosmic Aurora
                    default:
                        bloomPaint.setShader(new RadialGradient(width * 0.85f, height * 0.16f, width * 0.70f,
                            new int[]{0x448B5CF6, 0x20A855F7, 0x00C084FC}, null, Shader.TileMode.CLAMP));
                        canvas.drawPaint(bloomPaint);
                        bloomPaint.setShader(new RadialGradient(width * 0.12f, height * 0.42f, width * 0.65f,
                            new int[]{0x3806B6D4, 0x1A38BDF8, 0x00BAE6FD}, null, Shader.TileMode.CLAMP));
                        canvas.drawPaint(bloomPaint);
                        bloomPaint.setShader(new RadialGradient(width * 0.80f, height * 0.82f, width * 0.75f,
                            new int[]{0x45FB7185, 0x20F472B6, 0x00FECDD3}, null, Shader.TileMode.CLAMP));
                        canvas.drawPaint(bloomPaint);
                        bloomPaint.setShader(new RadialGradient(width * 0.50f, height * 0.30f, width * 0.50f,
                            new int[]{0x28FBBF24, 0x0EFDE047, 0x00FEF08A}, null, Shader.TileMode.CLAMP));
                        canvas.drawPaint(bloomPaint);
                        break;
                }
            }

            canvas.restore();

            Paint borderPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            borderPaint.setStyle(Paint.Style.STROKE);
            borderPaint.setStrokeWidth(3f);
            borderPaint.setColor(isDark ? 0x26FFFFFF : 0x1F000000);
            canvas.drawRoundRect(cardRect, 56, 56, borderPaint);
        }

        private void drawHeader(Canvas canvas, int width, boolean isDark, String badgeText, boolean isRu) {
            Paint badgeTextPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            badgeTextPaint.setTextSize(26);
            badgeTextPaint.setTypeface(Typeface.DEFAULT_BOLD);
            badgeTextPaint.setColor(isDark ? 0xFFC084FC : 0xFF7C3AED);

            float tw = badgeTextPaint.measureText(badgeText);
            float bw = tw + 44;
            RectF badgeRect = new RectF(70, 70, 70 + bw, 126);

            Paint badgeBg = new Paint(Paint.ANTI_ALIAS_FLAG);
            badgeBg.setColor(isDark ? 0x338B5CF6 : 0x267C3AED);
            canvas.drawRoundRect(badgeRect, 28, 28, badgeBg);

            canvas.drawText(badgeText, 70 + 22, 107, badgeTextPaint);

            Paint brandPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            brandPaint.setTextSize(26);
            brandPaint.setTypeface(Typeface.DEFAULT_BOLD);
            brandPaint.setColor(isDark ? 0x8094A3B8 : 0x8064748B);
            brandPaint.setTextAlign(Paint.Align.RIGHT);
            canvas.drawText("Max Music Stats • @MaxExteraPlugins", width - 70, 106, brandPaint);
        }

        private void drawFooter(Canvas canvas, int width, int height, boolean isDark, boolean isRu,
                                boolean showAvatar, boolean showUsername, Bitmap avatarBitmap, String username) {
            Paint divPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            divPaint.setColor(isDark ? 0x1FFFFFFF : 0x1F000000);
            divPaint.setStrokeWidth(2f);
            canvas.drawLine(70, 1225, width - 70, 1225, divPaint);

            float curLeft = 70;
            float footerCenterY = 1282;

            if (showAvatar) {
                float avatarRadius = 34;
                float avatarCx = curLeft + avatarRadius;
                float avatarCy = footerCenterY;

                if (avatarBitmap != null) {
                    Paint avPaint = new Paint(Paint.ANTI_ALIAS_FLAG | Paint.FILTER_BITMAP_FLAG);
                    BitmapShader shader = new BitmapShader(avatarBitmap, Shader.TileMode.CLAMP, Shader.TileMode.CLAMP);
                    Matrix matrix = new Matrix();
                    float minDim = Math.min(avatarBitmap.getWidth(), avatarBitmap.getHeight());
                    float scale = (avatarRadius * 2.0f) / minDim;
                    float dx = avatarCx - (avatarBitmap.getWidth() * scale) / 2.0f;
                    float dy = avatarCy - (avatarBitmap.getHeight() * scale) / 2.0f;
                    matrix.setScale(scale, scale);
                    matrix.postTranslate(dx, dy);
                    shader.setLocalMatrix(matrix);
                    avPaint.setShader(shader);
                    canvas.drawCircle(avatarCx, avatarCy, avatarRadius, avPaint);

                    Paint avBorder = new Paint(Paint.ANTI_ALIAS_FLAG);
                    avBorder.setStyle(Paint.Style.STROKE);
                    avBorder.setStrokeWidth(2f);
                    avBorder.setColor(isDark ? 0x4DFFFFFF : 0x33000000);
                    canvas.drawCircle(avatarCx, avatarCy, avatarRadius, avBorder);
                } else {
                    Paint fbPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
                    fbPaint.setColor(isDark ? 0xFF7C3AED : 0xFF8B5CF6);
                    canvas.drawCircle(avatarCx, avatarCy, avatarRadius, fbPaint);

                    Paint fbText = new Paint(Paint.ANTI_ALIAS_FLAG);
                    fbText.setTextSize(26);
                    fbText.setTypeface(Typeface.DEFAULT_BOLD);
                    fbText.setColor(Color.WHITE);
                    fbText.setTextAlign(Paint.Align.CENTER);
                    String initial = (!TextUtils.isEmpty(username)) ? username.substring(0, 1).toUpperCase(Locale.US) : "M";
                    canvas.drawText(initial, avatarCx, avatarCy + 9, fbText);
                }
                curLeft += (avatarRadius * 2 + 18);
            }

            if (showUsername && !TextUtils.isEmpty(username)) {
                Paint userPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
                userPaint.setTextSize(24);
                userPaint.setTypeface(Typeface.DEFAULT_BOLD);
                userPaint.setColor(isDark ? 0xFFFFFFFF : 0xFF0F172A);
                String truncUser = truncateText(username, userPaint, 440);
                canvas.drawText(truncUser, curLeft, footerCenterY - 4, userPaint);

                Paint subUserPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
                subUserPaint.setTextSize(18);
                subUserPaint.setColor(isDark ? 0x8094A3B8 : 0x8064748B);
                canvas.drawText(isRu ? "Слушатель" : "Music Listener", curLeft, footerCenterY + 22, subUserPaint);
            } else if (!showAvatar) {
                Paint textPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
                textPaint.setTextSize(24);
                textPaint.setColor(isDark ? 0x8094A3B8 : 0x8064748B);
                canvas.drawText(isRu ? "Статистика прослушивания" : "Listening Statistics", 70, footerCenterY + 8, textPaint);
            }

            Paint datePaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            datePaint.setTextSize(24);
            datePaint.setColor(isDark ? 0x8094A3B8 : 0x8064748B);
            datePaint.setTextAlign(Paint.Align.RIGHT);
            SimpleDateFormat sdf = new SimpleDateFormat(isRu ? "d MMMM yyyy г." : "MMMM d, yyyy", isRu ? Locale.forLanguageTag("ru") : Locale.US);
            String dateStr = sdf.format(new Date());
            canvas.drawText(dateStr, width - 70, footerCenterY + 8, datePaint);
        }

        private void drawStreak(Canvas canvas, int width, int height, boolean isDark, int streakStyle, boolean isRu) {
            int streak = StatsStore.getInstance().calculateCurrentStreak();

            Calendar nowCal = Calendar.getInstance();
            SimpleDateFormat daySdf = new SimpleDateFormat("yyyy-MM-dd", Locale.US);
            String todayStr = daySdf.format(nowCal.getTime());

            int dow = nowCal.get(Calendar.DAY_OF_WEEK);
            int daysFromMonday = (dow == Calendar.SUNDAY) ? 6 : (dow - Calendar.MONDAY);
            Calendar mondayCal = (Calendar) nowCal.clone();
            mondayCal.add(Calendar.DAY_OF_YEAR, -daysFromMonday);

            String[] dayLabelsRu = new String[]{"ПН", "ВТ", "СР", "ЧТ", "ПТ", "СБ", "ВС"};
            String[] dayLabelsEn = new String[]{"MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"};
            String[] fullDaysRu = new String[]{"Понедельник", "Вторник", "Среда", "Четверг", "Пятница", "Суббота", "Воскресенье"};
            String[] fullDaysEn = new String[]{"Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"};

            if (streakStyle == 0) {
                // Style 1: Classic Hero Top + Horizontal Week Breakdown
                Paint heroBg = new Paint(Paint.ANTI_ALIAS_FLAG);
                heroBg.setColor(isDark ? 0x2EF59E0B : 0x22F59E0B);
                canvas.drawCircle(540, 360, 120, heroBg);

                Paint heroBorder = new Paint(Paint.ANTI_ALIAS_FLAG);
                heroBorder.setStyle(Paint.Style.STROKE);
                heroBorder.setStrokeWidth(3f);
                heroBorder.setColor(0x80F59E0B);
                canvas.drawCircle(540, 360, 120, heroBorder);

                Paint flamePaint = new Paint(Paint.ANTI_ALIAS_FLAG);
                flamePaint.setTextSize(110);
                flamePaint.setTextAlign(Paint.Align.CENTER);
                canvas.drawText("🔥", 540, 400, flamePaint);

                Paint numPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
                numPaint.setTextSize(130);
                numPaint.setTypeface(Typeface.DEFAULT_BOLD);
                numPaint.setColor(0xFFF59E0B);
                numPaint.setTextAlign(Paint.Align.CENTER);
                canvas.drawText(String.valueOf(streak), 540, 560, numPaint);

                Paint titlePaint = new Paint(Paint.ANTI_ALIAS_FLAG);
                titlePaint.setTextSize(38);
                titlePaint.setTypeface(Typeface.DEFAULT_BOLD);
                titlePaint.setColor(isDark ? 0xFFFFFFFF : 0xFF0F172A);
                titlePaint.setTextAlign(Paint.Align.CENTER);
                canvas.drawText(CardDrawer.formatStreakSuffix(streak, isRu), 540, 625, titlePaint);

                Paint subPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
                subPaint.setTextSize(26);
                subPaint.setColor(isDark ? 0x9994A3B8 : 0x9964748B);
                subPaint.setTextAlign(Paint.Align.CENTER);
                canvas.drawText(isRu ? "Музыка каждый день без перерывов" : "Music non-stop every single day", 540, 675, subPaint);

                RectF cardRect = new RectF(70, 740, width - 70, 1170);
                Paint cardPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
                cardPaint.setColor(isDark ? 0x331E293B : 0x80FFFFFF);
                canvas.drawRoundRect(cardRect, 36, 36, cardPaint);

                Paint cardBorder = new Paint(Paint.ANTI_ALIAS_FLAG);
                cardBorder.setStyle(Paint.Style.STROKE);
                cardBorder.setStrokeWidth(2f);
                cardBorder.setColor(isDark ? 0x1FFFFFFF : 0x1F000000);
                canvas.drawRoundRect(cardRect, 36, 36, cardBorder);

                Paint headerPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
                headerPaint.setTextSize(24);
                headerPaint.setTypeface(Typeface.DEFAULT_BOLD);
                headerPaint.setColor(isDark ? 0x9994A3B8 : 0x9964748B);
                headerPaint.setTextAlign(Paint.Align.CENTER);
                canvas.drawText(isRu ? "АКТИВНОСТЬ НА ЭТОЙ НЕДЕЛЕ" : "THIS WEEK'S ACTIVITY", 540, 810, headerPaint);

                Paint circlePaint = new Paint(Paint.ANTI_ALIAS_FLAG);
                Paint circleTextPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
                circleTextPaint.setTextAlign(Paint.Align.CENTER);
                circleTextPaint.setTypeface(Typeface.DEFAULT_BOLD);

                Paint labelPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
                labelPaint.setTextSize(26);
                labelPaint.setTypeface(Typeface.DEFAULT_BOLD);
                labelPaint.setTextAlign(Paint.Align.CENTER);

                for (int i = 0; i < 7; i++) {
                    Calendar dCal = (Calendar) mondayCal.clone();
                    dCal.add(Calendar.DAY_OF_YEAR, i);
                    String dStr = daySdf.format(dCal.getTime());

                    DayData d = StatsStore.getInstance().getDayData(dStr);
                    boolean listened = (d != null && (d.seconds >= 15 || d.tracks > 0));
                    boolean isToday = dStr.equals(todayStr);
                    boolean isPast = dStr.compareTo(todayStr) < 0;

                    float cx = 140 + i * ((width - 280) / 6.0f);
                    float cy = 950;
                    float r = 44;

                    if (listened) {
                        circlePaint.setStyle(Paint.Style.FILL);
                        circlePaint.setColor(0xFFF59E0B);
                        canvas.drawCircle(cx, cy, r, circlePaint);

                        circleTextPaint.setTextSize(38);
                        canvas.drawText("🔥", cx, cy + 14, circleTextPaint);
                    } else if (isPast) {
                        circlePaint.setStyle(Paint.Style.FILL);
                        circlePaint.setColor(isDark ? 0x2EEF4444 : 0x22EF4444);
                        canvas.drawCircle(cx, cy, r, circlePaint);

                        circlePaint.setStyle(Paint.Style.STROKE);
                        circlePaint.setStrokeWidth(2f);
                        circlePaint.setColor(0x80EF4444);
                        canvas.drawCircle(cx, cy, r, circlePaint);

                        circleTextPaint.setTextSize(34);
                        circleTextPaint.setColor(0xFFEF4444);
                        canvas.drawText("✕", cx, cy + 12, circleTextPaint);
                    } else {
                        circlePaint.setStyle(Paint.Style.STROKE);
                        circlePaint.setStrokeWidth(2.5f);
                        circlePaint.setColor(isDark ? 0x4094A3B8 : 0x4064748B);
                        canvas.drawCircle(cx, cy, r, circlePaint);

                        if (isToday) {
                            circlePaint.setStyle(Paint.Style.FILL);
                            circlePaint.setColor(isDark ? 0x208B5CF6 : 0x207C3AED);
                            canvas.drawCircle(cx, cy, r - 3, circlePaint);
                        }
                    }

                    String lbl = isRu ? dayLabelsRu[i] : dayLabelsEn[i];
                    labelPaint.setColor(isToday ? (isDark ? 0xFFC084FC : 0xFF7C3AED) : (isDark ? 0xCCFFFFFF : 0xCC0F172A));
                    canvas.drawText(lbl, cx, cy + 82, labelPaint);
                }
            } else if (streakStyle == 1) {
                // Style 2: Large Scale Split Left (Spacious Hero Badge) + Right (Clean Minimal 7 Days)
                RectF leftCardRect = new RectF(70, 200, 480, 1180);
                Paint leftCardPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
                leftCardPaint.setColor(isDark ? 0x331E293B : 0x80FFFFFF);
                canvas.drawRoundRect(leftCardRect, 36, 36, leftCardPaint);

                Paint leftCardBorder = new Paint(Paint.ANTI_ALIAS_FLAG);
                leftCardBorder.setStyle(Paint.Style.STROKE);
                leftCardBorder.setStrokeWidth(2f);
                leftCardBorder.setColor(isDark ? 0x1FFFFFFF : 0x1F000000);
                canvas.drawRoundRect(leftCardRect, 36, 36, leftCardBorder);

                float leftCx = leftCardRect.centerX();

                // Flame higher up: y = 430
                Paint heroBg = new Paint(Paint.ANTI_ALIAS_FLAG);
                heroBg.setColor(isDark ? 0x2EF59E0B : 0x22F59E0B);
                canvas.drawCircle(leftCx, 430, 115, heroBg);

                Paint heroBorder = new Paint(Paint.ANTI_ALIAS_FLAG);
                heroBorder.setStyle(Paint.Style.STROKE);
                heroBorder.setStrokeWidth(3f);
                heroBorder.setColor(0x80F59E0B);
                canvas.drawCircle(leftCx, 430, 115, heroBorder);

                Paint flamePaint = new Paint(Paint.ANTI_ALIAS_FLAG);
                flamePaint.setTextSize(115);
                flamePaint.setTextAlign(Paint.Align.CENTER);
                canvas.drawText("🔥", leftCx, 472, flamePaint);

                // Big number centered: y = 690
                Paint numPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
                numPaint.setTextSize(160);
                numPaint.setTypeface(Typeface.DEFAULT_BOLD);
                numPaint.setColor(0xFFF59E0B);
                numPaint.setTextAlign(Paint.Align.CENTER);
                canvas.drawText(String.valueOf(streak), leftCx, 690, numPaint);

                // Suffix below: y = 780
                Paint titlePaint = new Paint(Paint.ANTI_ALIAS_FLAG);
                titlePaint.setTextSize(38);
                titlePaint.setTypeface(Typeface.DEFAULT_BOLD);
                titlePaint.setColor(isDark ? 0xFFFFFFFF : 0xFF0F172A);
                titlePaint.setTextAlign(Paint.Align.CENTER);
                canvas.drawText(CardDrawer.formatStreakSuffix(streak, isRu), leftCx, 780, titlePaint);

                // Right Column: Vertical 7-day breakdown (ПН..ВС) - large scale, minimal
                float rightLeft = 515;
                float rightRight = width - 70;
                float totalH = 1180 - 200;
                float itemH = (totalH - (6 * 14)) / 7.0f; // ~125px tall per row!

                Paint rowBg = new Paint(Paint.ANTI_ALIAS_FLAG);
                Paint rowBorder = new Paint(Paint.ANTI_ALIAS_FLAG);
                rowBorder.setStyle(Paint.Style.STROKE);
                rowBorder.setStrokeWidth(2f);

                Paint dayTextPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
                dayTextPaint.setTextSize(38);
                dayTextPaint.setTypeface(Typeface.DEFAULT_BOLD);

                Paint datePaint = new Paint(Paint.ANTI_ALIAS_FLAG);
                datePaint.setTextSize(26);
                datePaint.setColor(isDark ? 0x8094A3B8 : 0x8064748B);

                Paint iconPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
                iconPaint.setTextAlign(Paint.Align.CENTER);

                for (int i = 0; i < 7; i++) {
                    Calendar dCal = (Calendar) mondayCal.clone();
                    dCal.add(Calendar.DAY_OF_YEAR, i);
                    String dStr = daySdf.format(dCal.getTime());
                    int dayOfMonth = dCal.get(Calendar.DAY_OF_MONTH);

                    DayData d = StatsStore.getInstance().getDayData(dStr);
                    boolean listened = (d != null && (d.seconds >= 15 || d.tracks > 0));
                    boolean isToday = dStr.equals(todayStr);
                    boolean isPast = dStr.compareTo(todayStr) < 0;

                    float topY = 200 + i * (itemH + 14);
                    RectF rowRect = new RectF(rightLeft, topY, rightRight, topY + itemH);

                    if (isToday) {
                        rowBg.setColor(isDark ? 0x338B5CF6 : 0x267C3AED);
                        rowBorder.setColor(isDark ? 0x808B5CF6 : 0x807C3AED);
                    } else {
                        rowBg.setColor(isDark ? 0x331E293B : 0x80FFFFFF);
                        rowBorder.setColor(isDark ? 0x1FFFFFFF : 0x1F000000);
                    }
                    canvas.drawRoundRect(rowRect, 26, 26, rowBg);
                    canvas.drawRoundRect(rowRect, 26, 26, rowBorder);

                    float centerY = rowRect.centerY();

                    // Left inside row: Day label (ПН, ВТ...)
                    dayTextPaint.setColor(isToday ? (isDark ? 0xFFC084FC : 0xFF7C3AED) : (isDark ? 0xFFFFFFFF : 0xFF0F172A));
                    String shortDay = isRu ? dayLabelsRu[i] : dayLabelsEn[i];
                    canvas.drawText(shortDay, rightLeft + 36, centerY + 13, dayTextPaint);

                    // Day of month next to it
                    canvas.drawText(String.valueOf(dayOfMonth), rightLeft + 115, centerY + 10, datePaint);

                    // Right inside row: Big status circle (diameter 60px)
                    float iconCx = rightRight - 55;
                    Paint circP = new Paint(Paint.ANTI_ALIAS_FLAG);
                    if (listened) {
                        circP.setStyle(Paint.Style.FILL);
                        circP.setColor(0xFFF59E0B);
                        canvas.drawCircle(iconCx, centerY, 30, circP);
                        iconPaint.setTextSize(30);
                        canvas.drawText("🔥", iconCx, centerY + 11, iconPaint);
                    } else if (isPast) {
                        circP.setStyle(Paint.Style.FILL);
                        circP.setColor(isDark ? 0x2EEF4444 : 0x22EF4444);
                        canvas.drawCircle(iconCx, centerY, 30, circP);
                        circP.setStyle(Paint.Style.STROKE);
                        circP.setStrokeWidth(2f);
                        circP.setColor(0x80EF4444);
                        canvas.drawCircle(iconCx, centerY, 30, circP);

                        iconPaint.setTextSize(26);
                        iconPaint.setColor(0xFFEF4444);
                        canvas.drawText("✕", iconCx, centerY + 9, iconPaint);
                    } else {
                        circP.setStyle(Paint.Style.STROKE);
                        circP.setStrokeWidth(2.5f);
                        circP.setColor(isDark ? 0x4094A3B8 : 0x4064748B);
                        canvas.drawCircle(iconCx, centerY, 30, circP);
                        if (isToday) {
                            circP.setStyle(Paint.Style.FILL);
                            circP.setColor(isDark ? 0x338B5CF6 : 0x337C3AED);
                            canvas.drawCircle(iconCx, centerY, 27, circP);
                        }
                    }
                }
            } else {
                // Style 3: Vibrant Radiant Fiery Orange Edition
                RectF cardRect = new RectF(70, 200, width - 70, 1180);
                LinearGradient orangeGrad = new LinearGradient(
                    70, 200, width - 70, 1180,
                    new int[]{0xFFEA580C, 0xFFF97316, 0xFFFB923C},
                    new float[]{0f, 0.55f, 1f}, Shader.TileMode.CLAMP
                );
                Paint bgPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
                bgPaint.setShader(orangeGrad);
                canvas.drawRoundRect(cardRect, 44, 44, bgPaint);

                // Subtle glowing aura circles
                Paint auraPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
                auraPaint.setColor(0x22FFFFFF);
                canvas.drawCircle(540, 430, 240, auraPaint);
                canvas.drawCircle(540, 430, 170, auraPaint);

                // Pill Badge at top
                Paint pillBg = new Paint(Paint.ANTI_ALIAS_FLAG);
                pillBg.setColor(0x33000000);
                RectF pillRect = new RectF(390, 240, 690, 296);
                canvas.drawRoundRect(pillRect, 28, 28, pillBg);

                Paint pillText = new Paint(Paint.ANTI_ALIAS_FLAG);
                pillText.setTextSize(24);
                pillText.setTypeface(Typeface.DEFAULT_BOLD);
                pillText.setColor(Color.WHITE);
                pillText.setTextAlign(Paint.Align.CENTER);
                canvas.drawText(isRu ? "🔥 УДАРНЫЙ РЕЖИМ" : "🔥 STREAK MASTER", 540, 278, pillText);

                // Big flame icon: y = 450
                Paint flamePaint = new Paint(Paint.ANTI_ALIAS_FLAG);
                flamePaint.setTextSize(130);
                flamePaint.setTextAlign(Paint.Align.CENTER);
                canvas.drawText("🔥", 540, 450, flamePaint);

                // Huge bold number: y = 620
                Paint numPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
                numPaint.setTextSize(175);
                numPaint.setTypeface(Typeface.DEFAULT_BOLD);
                numPaint.setColor(Color.WHITE);
                numPaint.setTextAlign(Paint.Align.CENTER);
                canvas.drawText(String.valueOf(streak), 540, 620, numPaint);

                // Suffix below: y = 695
                Paint suffixPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
                suffixPaint.setTextSize(42);
                suffixPaint.setTypeface(Typeface.DEFAULT_BOLD);
                suffixPaint.setColor(0xFFFFFBEB);
                suffixPaint.setTextAlign(Paint.Align.CENTER);
                canvas.drawText(CardDrawer.formatStreakSuffix(streak, isRu), 540, 695, suffixPaint);

                // Slogan below: y = 750
                Paint sloganPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
                sloganPaint.setTextSize(26);
                sloganPaint.setColor(0xE6FFFFFF);
                sloganPaint.setTextAlign(Paint.Align.CENTER);
                canvas.drawText(isRu ? "Музыка каждый день без перерывов" : "Music non-stop every single day", 540, 750, sloganPaint);

                // Frosted week progress card inside: y = 810 to 1120 (wider frame with comfortable margins)
                RectF weekCard = new RectF(80, 810, width - 80, 1120);
                Paint weekCardBg = new Paint(Paint.ANTI_ALIAS_FLAG);
                weekCardBg.setColor(0x28000000);
                canvas.drawRoundRect(weekCard, 32, 32, weekCardBg);

                Paint weekCardBorder = new Paint(Paint.ANTI_ALIAS_FLAG);
                weekCardBorder.setStyle(Paint.Style.STROKE);
                weekCardBorder.setStrokeWidth(2f);
                weekCardBorder.setColor(0x40FFFFFF);
                canvas.drawRoundRect(weekCard, 32, 32, weekCardBorder);

                // Week days capsules - carefully aligned with 25px safe inset from borders
                float startX = 150;
                float endX = width - 150;
                float stepX = (endX - startX) / 6.0f;
                float weekCy = 935;

                Paint circlePaint = new Paint(Paint.ANTI_ALIAS_FLAG);
                Paint circleTextPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
                circleTextPaint.setTextAlign(Paint.Align.CENTER);

                Paint dayLabelPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
                dayLabelPaint.setTextSize(26);
                dayLabelPaint.setTypeface(Typeface.DEFAULT_BOLD);
                dayLabelPaint.setTextAlign(Paint.Align.CENTER);

                for (int i = 0; i < 7; i++) {
                    Calendar dCal = (Calendar) mondayCal.clone();
                    dCal.add(Calendar.DAY_OF_YEAR, i);
                    String dStr = daySdf.format(dCal.getTime());

                    DayData d = StatsStore.getInstance().getDayData(dStr);
                    boolean listened = (d != null && (d.seconds >= 15 || d.tracks > 0));
                    boolean isToday = dStr.equals(todayStr);
                    boolean isPast = dStr.compareTo(todayStr) < 0;

                    float cx = startX + i * stepX;
                    float r = 40;

                    if (listened) {
                        circlePaint.setStyle(Paint.Style.FILL);
                        circlePaint.setColor(Color.WHITE);
                        canvas.drawCircle(cx, weekCy, r, circlePaint);

                        circleTextPaint.setTextSize(38);
                        canvas.drawText("🔥", cx, weekCy + 14, circleTextPaint);
                    } else if (isPast) {
                        circlePaint.setStyle(Paint.Style.FILL);
                        circlePaint.setColor(0x33000000);
                        canvas.drawCircle(cx, weekCy, r, circlePaint);

                        circlePaint.setStyle(Paint.Style.STROKE);
                        circlePaint.setStrokeWidth(2f);
                        circlePaint.setColor(0x60FFFFFF);
                        canvas.drawCircle(cx, weekCy, r, circlePaint);

                        circleTextPaint.setTextSize(32);
                        circleTextPaint.setColor(0xCCFFFFFF);
                        canvas.drawText("✕", cx, weekCy + 11, circleTextPaint);
                    } else {
                        circlePaint.setStyle(Paint.Style.STROKE);
                        circlePaint.setStrokeWidth(2f);
                        circlePaint.setColor(0x40FFFFFF);
                        canvas.drawCircle(cx, weekCy, r, circlePaint);

                        if (isToday) {
                            circlePaint.setStyle(Paint.Style.FILL);
                            circlePaint.setColor(0x33FFFFFF);
                            canvas.drawCircle(cx, weekCy, r - 3, circlePaint);
                        }
                    }

                    if (isToday) {
                        Paint ringPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
                        ringPaint.setStyle(Paint.Style.STROKE);
                        ringPaint.setStrokeWidth(3f);
                        ringPaint.setColor(0xFFFEF08A);
                        canvas.drawCircle(cx, weekCy, r + 6, ringPaint);
                    }

                    String lbl = isRu ? dayLabelsRu[i] : dayLabelsEn[i];
                    dayLabelPaint.setColor(isToday ? 0xFFFEF08A : Color.WHITE);
                    canvas.drawText(lbl, cx, weekCy + 82, dayLabelPaint);
                }
            }
        }

        private void drawOverview(Canvas canvas, int width, int height, boolean isDark, int overviewPeriod, boolean isRu) {
            long totalSec;
            int totalTrk;
            int streak = StatsStore.getInstance().calculateCurrentStreak();
            long maxDaySec = StatsStore.getInstance().getMaxDaySeconds();

            String title = isRu ? "ОБЗОР МУЗЫКИ" : "MUSIC OVERVIEW";
            String subtitle;
            List<SongItem> topSongs;
            List<ArtistItem> topArtists;

            if (overviewPeriod == 0) {
                // Today
                subtitle = isRu ? "Статистика вашего прослушивания за сегодня" : "Your music listening statistics today";
                DayData today = StatsStore.getInstance().getDayData(getTodayDateStr());
                totalSec = today != null ? today.seconds : 0L;
                totalTrk = today != null ? today.tracks : 0;
                topSongs = today != null ? today.getTopSongs(1) : Collections.<SongItem>emptyList();
                topArtists = StatsStore.getInstance().getTopArtistsForDay(getTodayDateStr(), 1);
            } else {
                // All Time
                subtitle = isRu ? "Вся статистика вашего прослушивания в Telegram" : "Your all-time Telegram listening statistics";
                totalSec = StatsStore.getInstance().getTotalSeconds();
                totalTrk = StatsStore.getInstance().getTotalTracks();
                topSongs = StatsStore.getInstance().getTopSongsAllTime(1);
                topArtists = StatsStore.getInstance().getTopArtists(1);
            }

            // Remove duplicate title ("ОБЗОР МУЗЫКИ"), start directly with clean subtitle and generous 2x2 grid
            Paint subPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            subPaint.setTextSize(28);
            subPaint.setColor(isDark ? 0x9994A3B8 : 0x9964748B);
            canvas.drawText(subtitle, 70, 185, subPaint);

            float colW = (width - 140 - 24) / 2.0f;
            float rowH = 260;
            float r1Top = 230;
            float r2Top = r1Top + rowH + 24;

            drawOverviewTile(canvas, 70, r1Top, colW, rowH, isDark, isRu ? "ВРЕМЯ" : "TIME", formatDuration(totalSec, isRu), isRu ? "чистого звучания" : "listening time", 0xFF818CF8);
            drawOverviewTile(canvas, 70 + colW + 24, r1Top, colW, rowH, isDark, isRu ? "ТРЕКИ" : "TRACKS", String.valueOf(totalTrk), isRu ? "прослушано треков" : "tracks completed", 0xFF38BDF8);
            drawOverviewTile(canvas, 70, r2Top, colW, rowH, isDark, isRu ? "УДАРНЫЙ РЕЖИМ" : "STREAK", streak + (isRu ? " дн." : " days"), isRu ? "дней подряд" : "days in a row", 0xFFF59E0B);
            drawOverviewTile(canvas, 70 + colW + 24, r2Top, colW, rowH, isDark, isRu ? "РЕКОРД ДНЯ" : "RECORD DAY", formatDuration(maxDaySec, isRu), isRu ? "максимум за сутки" : "best single day", 0xFFEC4899);

            RectF featRect = new RectF(70, r2Top + rowH + 30, width - 70, 1180);
            Paint featBg = new Paint(Paint.ANTI_ALIAS_FLAG);
            featBg.setColor(isDark ? 0x331E293B : 0x80FFFFFF);
            canvas.drawRoundRect(featRect, 32, 32, featBg);

            Paint featBorder = new Paint(Paint.ANTI_ALIAS_FLAG);
            featBorder.setStyle(Paint.Style.STROKE);
            featBorder.setStrokeWidth(2f);
            featBorder.setColor(isDark ? 0x1FFFFFFF : 0x1F000000);
            canvas.drawRoundRect(featRect, 32, 32, featBorder);

            Paint fHeaderPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            fHeaderPaint.setTextSize(24);
            fHeaderPaint.setTypeface(Typeface.DEFAULT_BOLD);
            fHeaderPaint.setColor(isDark ? 0xFFC084FC : 0xFF7C3AED);
            canvas.drawText(overviewPeriod == 0 ? (isRu ? "ТОП ЗА СЕГОДНЯ" : "TODAY'S FAVORITES") : (isRu ? "ЛЮБИМЫЕ ЗА ВСЕ ВРЕМЯ" : "ALL-TIME FAVORITES"), 110, featRect.top + 55, fHeaderPaint);

            Paint itemTitlePaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            itemTitlePaint.setTextSize(30);
            itemTitlePaint.setTypeface(Typeface.DEFAULT_BOLD);
            itemTitlePaint.setColor(isDark ? 0xFFFFFFFF : 0xFF0F172A);

            Paint itemSubPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            itemSubPaint.setTextSize(24);
            itemSubPaint.setColor(isDark ? 0x9994A3B8 : 0x9964748B);

            if (!topSongs.isEmpty()) {
                SongItem s = topSongs.get(0);
                String songText = truncateText(s.title + " — " + s.artist, itemTitlePaint, width - 220);
                canvas.drawText(songText, 110, featRect.top + 115, itemTitlePaint);
                String sub = (isRu ? "Прослушан: " : "Listened: ") + s.playCount + (isRu ? " раз • " : " times • ") + formatTrackDuration(s.listenTimeSec);
                canvas.drawText(sub, 110, featRect.top + 155, itemSubPaint);
            } else {
                canvas.drawText(isRu ? "Треков за сегодня нет" : "No tracks listened today", 110, featRect.top + 115, itemTitlePaint);
            }

            if (!topArtists.isEmpty()) {
                ArtistItem a = topArtists.get(0);
                String artistText = truncateText(a.artist, itemTitlePaint, width - 220);
                canvas.drawText(artistText, 110, featRect.top + 215, itemTitlePaint);
                String sub = (isRu ? "Всего треков: " : "Total tracks: ") + a.totalTracks + " • " + formatDuration(a.totalSeconds, isRu);
                canvas.drawText(sub, 110, featRect.top + 255, itemSubPaint);
            } else {
                canvas.drawText(isRu ? "Исполнителей нет" : "No artists yet", 110, featRect.top + 215, itemTitlePaint);
            }
        }

        private void drawOverviewTile(Canvas canvas, float x, float y, float w, float h, boolean isDark, String title, String val, String sub, int accentColor) {
            RectF rect = new RectF(x, y, x + w, y + h);
            Paint bg = new Paint(Paint.ANTI_ALIAS_FLAG);
            bg.setColor(isDark ? 0x331E293B : 0x80FFFFFF);
            canvas.drawRoundRect(rect, 28, 28, bg);

            Paint border = new Paint(Paint.ANTI_ALIAS_FLAG);
            border.setStyle(Paint.Style.STROKE);
            border.setStrokeWidth(2f);
            border.setColor(isDark ? 0x1FFFFFFF : 0x1F000000);
            canvas.drawRoundRect(rect, 28, 28, border);

            Paint tPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            tPaint.setTextSize(22);
            tPaint.setTypeface(Typeface.DEFAULT_BOLD);
            tPaint.setColor(isDark ? 0x9994A3B8 : 0x9964748B);
            canvas.drawText(title, x + 26, y + 50, tPaint);

            Paint vPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            vPaint.setTextSize(44);
            vPaint.setTypeface(Typeface.DEFAULT_BOLD);
            vPaint.setColor(accentColor);
            String truncVal = truncateText(val, vPaint, w - 52);
            canvas.drawText(truncVal, x + 26, y + 130, vPaint);

            Paint sPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            sPaint.setTextSize(22);
            sPaint.setColor(isDark ? 0x8094A3B8 : 0x8064748B);
            canvas.drawText(sub, x + 26, y + 185, sPaint);
        }

        private void drawTop(Canvas canvas, int width, int height, boolean isDark, int topTarget, int topPeriod, boolean isRu) {
            if (topTarget == 0) {
                // Top Songs
                Paint titlePaint = new Paint(Paint.ANTI_ALIAS_FLAG);
                titlePaint.setTextSize(48);
                titlePaint.setTypeface(Typeface.DEFAULT_BOLD);
                titlePaint.setColor(isDark ? 0xFFFFFFFF : 0xFF0F172A);
                canvas.drawText(isRu ? "ТОП ПЕСЕН" : "TOP TRACKS", 70, 220, titlePaint);

                Paint subPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
                subPaint.setTextSize(26);
                subPaint.setColor(isDark ? 0x9994A3B8 : 0x9964748B);
                String subtitle = (topPeriod == 0)
                    ? (isRu ? "Самые прослушиваемые треки за сегодня" : "Most listened tracks today")
                    : (isRu ? "Самые прослушиваемые треки за все время" : "Most listened tracks all-time");
                canvas.drawText(subtitle, 70, 265, subPaint);

                List<SongItem> songs;
                if (topPeriod == 0) {
                    DayData today = StatsStore.getInstance().getDayData(getTodayDateStr());
                    songs = today != null ? today.getTopSongs(5) : Collections.<SongItem>emptyList();
                } else {
                    songs = StatsStore.getInstance().getTopSongsAllTime(5);
                }

                if (songs == null || songs.isEmpty()) {
                    Paint emptyPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
                    emptyPaint.setTextSize(32);
                    emptyPaint.setColor(isDark ? 0x8094A3B8 : 0x8064748B);
                    emptyPaint.setTextAlign(Paint.Align.CENTER);
                    canvas.drawText(isRu ? "Пока нет данных о прослушанных треках." : "No listened tracks data yet.", 540, 650, emptyPaint);
                    return;
                }

                Paint cardBg = new Paint(Paint.ANTI_ALIAS_FLAG);
                cardBg.setColor(isDark ? 0x331E293B : 0x80FFFFFF);

                Paint cardBorder = new Paint(Paint.ANTI_ALIAS_FLAG);
                cardBorder.setStyle(Paint.Style.STROKE);
                cardBorder.setStrokeWidth(2f);
                cardBorder.setColor(isDark ? 0x1FFFFFFF : 0x1F000000);

                Paint songTitlePaint = new Paint(Paint.ANTI_ALIAS_FLAG);
                songTitlePaint.setTextSize(32);
                songTitlePaint.setTypeface(Typeface.DEFAULT_BOLD);
                songTitlePaint.setColor(isDark ? 0xFFFFFFFF : 0xFF0F172A);

                Paint artistPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
                artistPaint.setTextSize(24);
                artistPaint.setColor(isDark ? 0x9994A3B8 : 0x9964748B);

                Paint badgePaint = new Paint(Paint.ANTI_ALIAS_FLAG);
                badgePaint.setTextSize(26);
                badgePaint.setTypeface(Typeface.DEFAULT_BOLD);
                badgePaint.setColor(isDark ? 0xFFC084FC : 0xFF7C3AED);
                badgePaint.setTextAlign(Paint.Align.RIGHT);

                Paint rankBg = new Paint(Paint.ANTI_ALIAS_FLAG);
                Paint rankText = new Paint(Paint.ANTI_ALIAS_FLAG);
                rankText.setTextSize(28);
                rankText.setTypeface(Typeface.DEFAULT_BOLD);
                rankText.setTextAlign(Paint.Align.CENTER);
                rankText.setColor(0xFFFFFFFF);

                int count = Math.min(5, songs.size());
                for (int i = 0; i < count; i++) {
                    SongItem s = songs.get(i);
                    float y = 310 + i * 175;
                    RectF r = new RectF(70, y, width - 70, y + 155);
                    canvas.drawRoundRect(r, 26, 26, cardBg);
                    canvas.drawRoundRect(r, 26, 26, cardBorder);

                    int rankColor;
                    if (i == 0) rankColor = 0xFFF59E0B;
                    else if (i == 1) rankColor = 0xFF94A3B8;
                    else if (i == 2) rankColor = 0xFFD97706;
                    else rankColor = isDark ? 0xFF475569 : 0xFF64748B;

                    rankBg.setColor(rankColor);
                    canvas.drawCircle(135, y + 77, 34, rankBg);
                    canvas.drawText(String.valueOf(i + 1), 135, y + 87, rankText);

                    String tStr = truncateText(s.title, songTitlePaint, 520);
                    canvas.drawText(tStr, 195, y + 65, songTitlePaint);

                    String aStr = truncateText(s.artist, artistPaint, 520);
                    canvas.drawText(aStr, 195, y + 115, artistPaint);

                    String sub = MusicStatsActivity.formatSongSub(s, isRu);
                    canvas.drawText(sub, width - 105, y + 88, badgePaint);
                }
            } else {
                // Top Artists
                Paint titlePaint = new Paint(Paint.ANTI_ALIAS_FLAG);
                titlePaint.setTextSize(48);
                titlePaint.setTypeface(Typeface.DEFAULT_BOLD);
                titlePaint.setColor(isDark ? 0xFFFFFFFF : 0xFF0F172A);
                canvas.drawText(isRu ? "ЛЮБИМЫЕ ИСПОЛНИТЕЛИ" : "TOP ARTISTS", 70, 220, titlePaint);

                Paint subPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
                subPaint.setTextSize(26);
                subPaint.setColor(isDark ? 0x9994A3B8 : 0x9964748B);
                String subtitle = (topPeriod == 0)
                    ? (isRu ? "Топ исполнителей за сегодня" : "Top artists today")
                    : (isRu ? "Топ исполнителей за все время" : "Top artists all-time");
                canvas.drawText(subtitle, 70, 265, subPaint);

                List<ArtistItem> artists;
                if (topPeriod == 0) {
                    artists = StatsStore.getInstance().getTopArtistsForDay(getTodayDateStr(), 5);
                } else {
                    artists = StatsStore.getInstance().getTopArtists(5);
                }

                if (artists == null || artists.isEmpty()) {
                    Paint emptyPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
                    emptyPaint.setTextSize(32);
                    emptyPaint.setColor(isDark ? 0x8094A3B8 : 0x8064748B);
                    emptyPaint.setTextAlign(Paint.Align.CENTER);
                    canvas.drawText(isRu ? "Пока нет данных об исполнителях." : "No artist data yet.", 540, 650, emptyPaint);
                    return;
                }

                Paint cardBg = new Paint(Paint.ANTI_ALIAS_FLAG);
                cardBg.setColor(isDark ? 0x331E293B : 0x80FFFFFF);

                Paint cardBorder = new Paint(Paint.ANTI_ALIAS_FLAG);
                cardBorder.setStyle(Paint.Style.STROKE);
                cardBorder.setStrokeWidth(2f);
                cardBorder.setColor(isDark ? 0x1FFFFFFF : 0x1F000000);

                Paint artistNamePaint = new Paint(Paint.ANTI_ALIAS_FLAG);
                artistNamePaint.setTextSize(34);
                artistNamePaint.setTypeface(Typeface.DEFAULT_BOLD);
                artistNamePaint.setColor(isDark ? 0xFFFFFFFF : 0xFF0F172A);

                Paint badgePaint = new Paint(Paint.ANTI_ALIAS_FLAG);
                badgePaint.setTextSize(26);
                badgePaint.setTypeface(Typeface.DEFAULT_BOLD);
                badgePaint.setColor(isDark ? 0xFFC084FC : 0xFF7C3AED);
                badgePaint.setTextAlign(Paint.Align.RIGHT);

                Paint rankBg = new Paint(Paint.ANTI_ALIAS_FLAG);
                Paint rankText = new Paint(Paint.ANTI_ALIAS_FLAG);
                rankText.setTextSize(28);
                rankText.setTypeface(Typeface.DEFAULT_BOLD);
                rankText.setTextAlign(Paint.Align.CENTER);
                rankText.setColor(0xFFFFFFFF);

                int count = Math.min(5, artists.size());
                for (int i = 0; i < count; i++) {
                    ArtistItem a = artists.get(i);
                    float y = 310 + i * 175;
                    RectF r = new RectF(70, y, width - 70, y + 155);
                    canvas.drawRoundRect(r, 26, 26, cardBg);
                    canvas.drawRoundRect(r, 26, 26, cardBorder);

                    int rankColor;
                    if (i == 0) rankColor = 0xFFF59E0B;
                    else if (i == 1) rankColor = 0xFF94A3B8;
                    else if (i == 2) rankColor = 0xFFD97706;
                    else rankColor = isDark ? 0xFF475569 : 0xFF64748B;

                    rankBg.setColor(rankColor);
                    canvas.drawCircle(135, y + 77, 34, rankBg);
                    canvas.drawText(String.valueOf(i + 1), 135, y + 87, rankText);

                    String aStr = truncateText(a.artist, artistNamePaint, 480);
                    canvas.drawText(aStr, 195, y + 88, artistNamePaint);

                    String sub = MusicStatsActivity.formatArtistSub(a, isRu) + " • " + formatDuration(a.totalSeconds, isRu);
                    canvas.drawText(sub, width - 105, y + 88, badgePaint);
                }
            }
        }

        private void drawWeekly(Canvas canvas, int width, int height, boolean isDark, boolean isRu) {
            Paint titlePaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            titlePaint.setTextSize(48);
            titlePaint.setTypeface(Typeface.DEFAULT_BOLD);
            titlePaint.setColor(isDark ? 0xFFFFFFFF : 0xFF0F172A);
            canvas.drawText(isRu ? "АКТИВНОСТЬ ЗА НЕДЕЛЮ" : "WEEKLY ACTIVITY", 70, 220, titlePaint);

            Calendar nowCal = Calendar.getInstance();
            SimpleDateFormat daySdf = new SimpleDateFormat("yyyy-MM-dd", Locale.US);
            String todayStr = daySdf.format(nowCal.getTime());

            int dow = nowCal.get(Calendar.DAY_OF_WEEK);
            int daysFromMonday = (dow == Calendar.SUNDAY) ? 6 : (dow - Calendar.MONDAY);
            Calendar mondayCal = (Calendar) nowCal.clone();
            mondayCal.add(Calendar.DAY_OF_YEAR, -daysFromMonday);

            String[] dayLabelsRu = new String[]{"ПН", "ВТ", "СР", "ЧТ", "ПТ", "СБ", "ВС"};
            String[] dayLabelsEn = new String[]{"MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"};
            String[] fullDaysRu = new String[]{"Понедельник", "Вторник", "Среда", "Четверг", "Пятница", "Суббота", "Воскресенье"};
            String[] fullDaysEn = new String[]{"Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"};

            long totalWeekSec = 0;
            long maxDaySec = 0;
            int bestDayIdx = 0;
            long[] daySecs = new long[7];
            int[] dayNums = new int[7];

            for (int i = 0; i < 7; i++) {
                Calendar dCal = (Calendar) mondayCal.clone();
                dCal.add(Calendar.DAY_OF_YEAR, i);
                dayNums[i] = dCal.get(Calendar.DAY_OF_MONTH);
                String dStr = daySdf.format(dCal.getTime());
                DayData d = StatsStore.getInstance().getDayData(dStr);
                long s = d != null ? d.seconds : 0L;
                daySecs[i] = s;
                totalWeekSec += s;
                if (s > maxDaySec) {
                    maxDaySec = s;
                    bestDayIdx = i;
                }
            }
            long avgDaySec = totalWeekSec / 7L;

            Paint subPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            subPaint.setTextSize(26);
            subPaint.setColor(isDark ? 0x9994A3B8 : 0x9964748B);
            String subtitle = (isRu ? "Всего: " : "Total: ") + formatDuration(totalWeekSec, isRu)
                + (isRu ? " • В среднем: " : " • Avg: ") + formatDuration(avgDaySec, isRu) + (isRu ? "/день" : "/day");
            canvas.drawText(subtitle, 70, 265, subPaint);

            RectF chartCard = new RectF(70, 310, width - 70, 1000);
            Paint cardBg = new Paint(Paint.ANTI_ALIAS_FLAG);
            cardBg.setColor(isDark ? 0x331E293B : 0x80FFFFFF);
            canvas.drawRoundRect(chartCard, 36, 36, cardBg);

            Paint cardBorder = new Paint(Paint.ANTI_ALIAS_FLAG);
            cardBorder.setStyle(Paint.Style.STROKE);
            cardBorder.setStrokeWidth(2f);
            cardBorder.setColor(isDark ? 0x1FFFFFFF : 0x1F000000);
            canvas.drawRoundRect(chartCard, 36, 36, cardBorder);

            float baseLineY = 850;
            Paint linePaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            linePaint.setColor(isDark ? 0x1FFFFFFF : 0x1F000000);
            linePaint.setStrokeWidth(2f);
            canvas.drawLine(100, baseLineY, width - 100, baseLineY, linePaint);

            long chartScaleMax = Math.max(3600L, maxDaySec);
            float maxBarH = 430;
            float barW = 68;

            Paint barPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            Paint topTextPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            topTextPaint.setTextSize(22);
            topTextPaint.setTypeface(Typeface.DEFAULT_BOLD);
            topTextPaint.setTextAlign(Paint.Align.CENTER);

            Paint dayLabelPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            dayLabelPaint.setTextSize(24);
            dayLabelPaint.setTypeface(Typeface.DEFAULT_BOLD);
            dayLabelPaint.setTextAlign(Paint.Align.CENTER);

            Paint dateLabelPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            dateLabelPaint.setTextSize(20);
            dateLabelPaint.setTextAlign(Paint.Align.CENTER);
            dateLabelPaint.setColor(isDark ? 0x8094A3B8 : 0x8064748B);

            for (int i = 0; i < 7; i++) {
                Calendar dCal = (Calendar) mondayCal.clone();
                dCal.add(Calendar.DAY_OF_YEAR, i);
                String dStr = daySdf.format(dCal.getTime());
                boolean isToday = dStr.equals(todayStr);

                float cx = 135 + i * ((width - 270) / 6.0f);
                float barLeft = cx - barW / 2.0f;
                float barRight = cx + barW / 2.0f;
                long s = daySecs[i];

                if (s > 0) {
                    float bH = Math.max(16f, (float) s / (float) chartScaleMax * maxBarH);
                    float barTop = baseLineY - bH;
                    RectF bRect = new RectF(barLeft, barTop, barRight, baseLineY);

                    if (isToday) {
                        int[] bGrad = new int[]{0xFFC084FC, 0xFF7C3AED};
                        barPaint.setShader(new LinearGradient(0, barTop, 0, baseLineY, bGrad, null, Shader.TileMode.CLAMP));
                    } else {
                        barPaint.setShader(null);
                        barPaint.setColor(isDark ? 0xFF6366F1 : 0xFF818CF8);
                    }
                    canvas.drawRoundRect(bRect, 16, 16, barPaint);

                    topTextPaint.setColor(isToday ? 0xFFC084FC : (isDark ? 0xCCFFFFFF : 0xCC0F172A));
                    String valText;
                    if (s >= 3600) {
                        valText = String.format(Locale.US, "%.1fч", s / 3600.0f);
                    } else {
                        valText = (s / 60) + "м";
                    }
                    canvas.drawText(valText, cx, barTop - 12, topTextPaint);
                } else {
                    Paint emptyDot = new Paint(Paint.ANTI_ALIAS_FLAG);
                    emptyDot.setColor(isDark ? 0x33FFFFFF : 0x33000000);
                    canvas.drawCircle(cx, baseLineY - 8, 6, emptyDot);
                }

                dayLabelPaint.setColor(isToday ? (isDark ? 0xFFC084FC : 0xFF7C3AED) : (isDark ? 0xCCFFFFFF : 0xCC0F172A));
                canvas.drawText(isRu ? dayLabelsRu[i] : dayLabelsEn[i], cx, baseLineY + 50, dayLabelPaint);
                canvas.drawText(String.valueOf(dayNums[i]), cx, baseLineY + 86, dateLabelPaint);
            }

            RectF sumRect = new RectF(70, 1030, width - 70, 1180);
            Paint sumBg = new Paint(Paint.ANTI_ALIAS_FLAG);
            sumBg.setColor(isDark ? 0x331E293B : 0x80FFFFFF);
            canvas.drawRoundRect(sumRect, 28, 28, sumBg);

            Paint sumBorder = new Paint(Paint.ANTI_ALIAS_FLAG);
            sumBorder.setStyle(Paint.Style.STROKE);
            sumBorder.setStrokeWidth(2f);
            sumBorder.setColor(isDark ? 0x1FFFFFFF : 0x1F000000);
            canvas.drawRoundRect(sumRect, 28, 28, sumBorder);

            Paint sumText = new Paint(Paint.ANTI_ALIAS_FLAG);
            sumText.setTextSize(26);
            sumText.setTypeface(Typeface.DEFAULT_BOLD);
            sumText.setTextAlign(Paint.Align.CENTER);
            sumText.setColor(isDark ? 0xFFFFFFFF : 0xFF0F172A);

            String bestDayName = isRu ? fullDaysRu[bestDayIdx] : fullDaysEn[bestDayIdx];
            String sumLine = (isRu ? "Самый активный день: " : "Most active day: ")
                + bestDayName + (maxDaySec > 0 ? (" (" + formatDuration(maxDaySec, isRu) + ")") : "");
            canvas.drawText(sumLine, 540, 1115, sumText);
        }
    }

    // =========================================================================
    // CardPreviewView: Live scaling preview widget
    // =========================================================================
    public static class CardPreviewView extends View {
        private final CardDrawer drawer = new CardDrawer();
        private int cardType = CardDrawer.TYPE_OVERVIEW;
        private boolean isDark = true;
        private int streakStyle = 0;
        private int overviewPeriod = 0;
        private int topTarget = 0;
        private int topPeriod = 0;
        private boolean isRu = true;
        private boolean showAvatar = true;
        private boolean showUsername = true;
        private Bitmap avatarBitmap = null;
        private String username = null;
        private Bitmap customBg = null;

        public CardPreviewView(Context context) {
            super(context);
        }

        public void update(int cardType, boolean isDark,
                           int streakStyle, int overviewPeriod, int topTarget, int topPeriod,
                           boolean isRu, boolean showAvatar, boolean showUsername,
                           Bitmap avatarBitmap, String username, Bitmap customBg) {
            this.cardType = cardType;
            this.isDark = isDark;
            this.streakStyle = streakStyle;
            this.overviewPeriod = overviewPeriod;
            this.topTarget = topTarget;
            this.topPeriod = topPeriod;
            this.isRu = isRu;
            this.showAvatar = showAvatar;
            this.showUsername = showUsername;
            this.avatarBitmap = avatarBitmap;
            this.username = username;
            this.customBg = customBg;
            invalidate();
        }

        @Override
        protected void onMeasure(int widthMeasureSpec, int heightMeasureSpec) {
            int width = MeasureSpec.getSize(widthMeasureSpec);
            int height = (int) (width * (1350.0f / 1080.0f));
            setMeasuredDimension(width, height);
        }

        @Override
        protected void onDraw(Canvas canvas) {
            super.onDraw(canvas);
            int w = getWidth();
            int h = getHeight();
            if (w <= 0 || h <= 0) return;

            float scale = (float) w / 1080.0f;
            canvas.save();
            canvas.scale(scale, scale);
            drawer.draw(canvas, 1080, 1350, isDark, cardType, streakStyle, overviewPeriod, topTarget, topPeriod, isRu, showAvatar, showUsername, avatarBitmap, username, customBg);
            canvas.restore();
        }
    }

    // =========================================================================
    // ShareStatsActivity: Modal UI to customize, preview, save, and share cards
    // =========================================================================
    public static class ShareStatsActivity extends BaseFragment {
        public static final int CARD_STREAK = 0;
        public static final int CARD_OVERVIEW = 1;
        public static final int CARD_TOP = 2;
        public static final int CARD_WEEKLY = 3;

        private static final int REQUEST_PICK_AVATAR = 1001;
        private static final int REQUEST_PICK_BG = 1002;

        private static boolean sShowAvatar = true;
        private static boolean sShowUsername = true;
        private static Bitmap sCustomAvatar = null;
        private static String sCustomUsername = null;
        private static Bitmap sCustomBg = null;
        private static boolean sIsCustomBg = false;
        public static int sStreakStyle = 0;
        public static int sGradientPreset = 0;

        private int selectedCardType = CARD_OVERVIEW;
        private boolean isDarkTheme = true;
        private int streakStyle = 0;       // 0, 1, 2
        private int overviewPeriod = 0;    // 0 = Today, 1 = All time
        private int topTarget = 0;         // 0 = Songs, 1 = Artists
        private int topPeriod = 0;         // 0 = Today, 1 = All time

        private CardPreviewView previewView;
        private LinearLayout subTabRow1;
        private LinearLayout subTabRow2;
        private TextView btnSub1_0;
        private TextView btnSub1_1;
        private TextView btnSub1_2;
        private TextView btnSub2_0;
        private TextView btnSub2_1;
        private final List<TextView> cardTypePills = new ArrayList<TextView>();

        private TextCell themeCell;
        private TextCheckCell swAvatar;
        private TextCell avatarPickCell;
        private TextCell avatarResetCell;
        private TextCheckCell swUsername;
        private TextCell usernameEditCell;
        private TextCell usernameResetCell;
        private TextCell bgGradientCell;
        private TextCell bgPickCell;
        private TextCell bgResetCell;

        public ShareStatsActivity() {
            this(CARD_OVERVIEW);
        }

        public ShareStatsActivity(int initialCardType) {
            this.selectedCardType = initialCardType;
        }

        public static Bitmap getDefaultAvatar() {
            try {
                int act = UserConfig.selectedAccount;
                Object u = getCurrentUserCompat(UserConfig.getInstance(act));
                Object photo = getFieldCompat(u, "photo");
                Object photoSmall = getFieldCompat(photo, "photo_small");
                if (photoSmall != null) {
                    File f = getPathToAttachCompat(FileLoader.getInstance(act), photoSmall, true);
                    if (f != null && f.exists()) {
                        return BitmapFactory.decodeFile(f.getAbsolutePath());
                    }
                }
            } catch (Throwable t) {
                FileLog.e(t);
            }
            return null;
        }

        public static String getDefaultUsername() {
            try {
                int act = UserConfig.selectedAccount;
                Object u = getCurrentUserCompat(UserConfig.getInstance(act));
                if (u != null) {
                    Object unObj = getFieldCompat(u, "username");
                    String un = unObj instanceof String ? (String) unObj : null;
                    if (!TextUtils.isEmpty(un)) {
                        return "@" + un;
                    }
                    Object fnObj = getFieldCompat(u, "first_name");
                    Object lnObj = getFieldCompat(u, "last_name");
                    return ContactsController.formatName(fnObj instanceof String ? (String) fnObj : "", lnObj instanceof String ? (String) lnObj : "");
                }
            } catch (Throwable t) {
                FileLog.e(t);
            }
            return "@user";
        }

        @Override
        public View createView(final Context context) {
            if (actionBar == null) {
                actionBar = createActionBar(context);
            }
            actionBar.setBackButtonDrawable(new BackDrawable(false));
            actionBar.setTitle(isRussian() ? "Поделиться статистикой" : "Share Statistics");
            actionBar.setActionBarMenuOnItemClick(new ActionBar.ActionBarMenuOnItemClick() {
                @Override
                public void onItemClick(int id) {
                    if (id == -1) finishFragment();
                }
            });

            final boolean isRu = isRussian();
            SharedPreferences sp = MusicStatsActivity.getTabPreferences();
            if (sp != null) {
                sGradientPreset = sp.getInt("share_gradient_preset", 0);
            }

            M3Palette pal = M3Palette.resolve(context);
            styleActionBarM3(actionBar, context);

            ScrollView scrollView = new ScrollView(context);
            scrollView.setFillViewport(true);
            scrollView.setClipToPadding(false);
            scrollView.setVerticalScrollBarEnabled(false);
            scrollView.setBackgroundColor(MusicStatsActivity.getTabBgColor());
            fragmentView = scrollView;

            LinearLayout root = new LinearLayout(context);
            root.setOrientation(LinearLayout.VERTICAL);
            root.setClipToPadding(false);
            root.setPadding(
                AndroidUtilities.dp(16),
                AndroidUtilities.dp(12),
                AndroidUtilities.dp(16),
                AndroidUtilities.dp(28) + getBottomNavInset()
            );
            scrollView.addView(root, LayoutHelper.createFrame(MP, WC));

            // 1. Preview + Primary Actions Section
            LinearLayout previewSection = MusicStatsActivity.createSectionContainer(context);
            previewSection.setPadding(AndroidUtilities.dp(16), AndroidUtilities.dp(14), AndroidUtilities.dp(16), AndroidUtilities.dp(16));

            previewView = new CardPreviewView(context);
            previewSection.addView(previewView, LayoutHelper.createLinear(MP, WC, 0, 0, 0, 14));

            LinearLayout actionsRow = new LinearLayout(context);
            actionsRow.setOrientation(LinearLayout.HORIZONTAL);

            TextView btnSave = new TextView(context);
            btnSave.setText(isRu ? "В галерею" : "To Gallery");
            btnSave.setAllCaps(false);
            btnSave.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 14);
            btnSave.setTypeface(AndroidUtilities.bold());
            btnSave.setGravity(Gravity.CENTER);
            int saveRipple = (pal.onSecondaryContainer & 0x00FFFFFF) | 0x22000000;
            btnSave.setBackground(createM3Ripple(pal.secondaryContainer, saveRipple, 999, 999, 0));
            btnSave.setTextColor(pal.onSecondaryContainer);
            btnSave.setPadding(0, AndroidUtilities.dp(13), 0, AndroidUtilities.dp(13));
            btnSave.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    v.performHapticFeedback(HapticFeedbackConstants.KEYBOARD_TAP);
                    saveCard(context);
                }
            });

            TextView btnShare = new TextView(context);
            btnShare.setText(isRu ? "Поделиться" : "Share");
            btnShare.setAllCaps(false);
            btnShare.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 14);
            btnShare.setTypeface(AndroidUtilities.bold());
            btnShare.setGravity(Gravity.CENTER);
            btnShare.setTextColor(pal.onPrimary);
            int shareRipple = (pal.onPrimary & 0x00FFFFFF) | 0x26000000;
            btnShare.setBackground(createM3Ripple(pal.primary, shareRipple, 999, 999, 0));
            btnShare.setPadding(0, AndroidUtilities.dp(13), 0, AndroidUtilities.dp(13));
            btnShare.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    v.performHapticFeedback(HapticFeedbackConstants.KEYBOARD_TAP);
                    shareCard(context);
                }
            });

            actionsRow.addView(btnSave, new LinearLayout.LayoutParams(0, WC, 1.0f));
            actionsRow.addView(new View(context), LayoutHelper.createLinear(10, MP));
            actionsRow.addView(btnShare, new LinearLayout.LayoutParams(0, WC, 1.0f));
            previewSection.addView(actionsRow, LayoutHelper.createLinear(MP, WC));
            MusicStatsActivity.addSection(context, root, previewSection);

            // 2. 1-Tap Card Type & Sub-options Section
            LinearLayout typeSection = MusicStatsActivity.createSectionContainer(context);
            typeSection.addView(MusicStatsActivity.createHeaderCell(context, isRu ? "Тип карточки" : "Card Type"), LayoutHelper.createLinear(MP, WC));

            LinearLayout typesTrack = MusicStatsActivity.createSegmentedTrack(context);
            final String[] typeLabels = new String[]{
                isRu ? "Стрик" : "Streak",
                isRu ? "Обзор" : "Overview",
                isRu ? "Топ" : "Top",
                isRu ? "Неделя" : "Weekly"
            };
            cardTypePills.clear();
            for (int i = 0; i < typeLabels.length; i++) {
                final int typeIndex = i;
                TextView pill = new TextView(context);
                pill.setText(typeLabels[i]);
                pill.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 12.5f);
                pill.setGravity(Gravity.CENTER);
                pill.setPadding(AndroidUtilities.dp(6), AndroidUtilities.dp(8), AndroidUtilities.dp(6), AndroidUtilities.dp(8));
                pill.setOnClickListener(new View.OnClickListener() {
                    @Override
                    public void onClick(View v) {
                        selectedCardType = typeIndex;
                        updateTypeButtons();
                        updateSubTabRows();
                        updatePreview();
                    }
                });
                cardTypePills.add(pill);
                typesTrack.addView(pill, new LinearLayout.LayoutParams(0, WC, 1.0f));
            }
            typeSection.addView(typesTrack, LayoutHelper.createLinear(MP, WC, 21, 2, 21, 10));

            subTabRow1 = MusicStatsActivity.createSegmentedTrack(context);
            btnSub1_0 = new TextView(context);
            btnSub1_1 = new TextView(context);
            btnSub1_2 = new TextView(context);
            for (TextView b : new TextView[]{btnSub1_0, btnSub1_1, btnSub1_2}) {
                b.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 12);
                b.setGravity(Gravity.CENTER);
                b.setPadding(AndroidUtilities.dp(8), AndroidUtilities.dp(7), AndroidUtilities.dp(8), AndroidUtilities.dp(7));
                subTabRow1.addView(b, new LinearLayout.LayoutParams(0, WC, 1.0f));
            }
            typeSection.addView(subTabRow1, LayoutHelper.createLinear(MP, WC, 21, 0, 21, 8));

            subTabRow2 = MusicStatsActivity.createSegmentedTrack(context);
            btnSub2_0 = new TextView(context);
            btnSub2_1 = new TextView(context);
            btnSub2_0.setText(isRu ? "За сегодня" : "Today");
            btnSub2_1.setText(isRu ? "За все время" : "All time");
            for (TextView b : new TextView[]{btnSub2_0, btnSub2_1}) {
                b.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 12);
                b.setGravity(Gravity.CENTER);
                b.setPadding(AndroidUtilities.dp(8), AndroidUtilities.dp(7), AndroidUtilities.dp(8), AndroidUtilities.dp(7));
                subTabRow2.addView(b, new LinearLayout.LayoutParams(0, WC, 1.0f));
            }
            typeSection.addView(subTabRow2, LayoutHelper.createLinear(MP, WC, 21, 0, 21, 12));

            btnSub1_0.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    if (selectedCardType == CARD_STREAK) { streakStyle = 0; sStreakStyle = 0; }
                    else if (selectedCardType == CARD_OVERVIEW) overviewPeriod = 0;
                    else if (selectedCardType == CARD_TOP) topTarget = 0;
                    updateSubTabButtons();
                    updatePreview();
                }
            });
            btnSub1_1.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    if (selectedCardType == CARD_STREAK) { streakStyle = 1; sStreakStyle = 1; }
                    else if (selectedCardType == CARD_OVERVIEW) overviewPeriod = 1;
                    else if (selectedCardType == CARD_TOP) topTarget = 1;
                    updateSubTabButtons();
                    updatePreview();
                }
            });
            btnSub1_2.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    if (selectedCardType == CARD_STREAK) { streakStyle = 2; sStreakStyle = 2; }
                    updateSubTabButtons();
                    updatePreview();
                }
            });
            btnSub2_0.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    topPeriod = 0;
                    updateSubTabButtons();
                    updatePreview();
                }
            });
            btnSub2_1.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    topPeriod = 1;
                    updateSubTabButtons();
                    updatePreview();
                }
            });

            MusicStatsActivity.addSection(context, root, typeSection);

            // 3. Card Settings Section (Native Cells + Colorful Icons)
            buildSettingsSection(context, root);

            updateSettingsUI();
            updateTypeButtons();
            updateSubTabRows();
            updatePreview();

            return fragmentView;
        }

        private void buildSettingsSection(final Context context, LinearLayout parent) {
            final boolean isRu = isRussian();
            LinearLayout card = MusicStatsActivity.createSectionContainer(context);
            card.addView(MusicStatsActivity.createHeaderCell(context, isRu ? "Настройки карточки" : "Card Settings"), LayoutHelper.createLinear(MP, WC));

            themeCell = MusicStatsActivity.createCell(context);
            themeCell.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    String[] themes = new String[]{isRu ? "Тёмная" : "Dark", isRu ? "Светлая" : "Light"};
                    MusicStatsActivity.showCustomDropdown(context, v, themes, isDarkTheme ? 0 : 1, new OnDropdownSelectedListener() {
                        @Override
                        public void onSelected(int index) {
                            isDarkTheme = (index == 0);
                            updateSettingsUI();
                            updatePreview();
                        }
                    });
                }
            });
            card.addView(themeCell, LayoutHelper.createLinear(MP, WC));

            swAvatar = new TextCheckCell(context);
            swAvatar.setBackground(Theme.getSelectorDrawable(false));
            int avIcon = getResDrawable("msg_premium_avatar", "chats_archiveavatar");
            if (avIcon != 0) swAvatar.setColorfullIcon(0xFF3B82F6, avIcon);
            swAvatar.setTextAndCheck(isRu ? "Аватар профиля" : "Profile avatar", sShowAvatar, true);
            swAvatar.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    sShowAvatar = !swAvatar.isChecked();
                    swAvatar.setChecked(sShowAvatar);
                    updateSettingsUI();
                    updatePreview();
                }
            });
            card.addView(swAvatar, LayoutHelper.createLinear(MP, WC));

            avatarPickCell = MusicStatsActivity.createCell(context);
            avatarPickCell.setText(isRu ? "Выбрать аватар из галереи" : "Choose avatar from gallery", true);
            avatarPickCell.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    try {
                        Intent intent = new Intent(Intent.ACTION_PICK);
                        intent.setType("image/*");
                        startActivityForResult(intent, REQUEST_PICK_AVATAR);
                    } catch (Throwable t) {
                        FileLog.e(t);
                    }
                }
            });
            card.addView(avatarPickCell, LayoutHelper.createLinear(MP, WC));

            avatarResetCell = MusicStatsActivity.createCell(context);
            avatarResetCell.setColors(Theme.key_text_RedBold, Theme.key_text_RedBold);
            avatarResetCell.setText(isRu ? "Сбросить аватар" : "Reset avatar", true);
            avatarResetCell.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    sCustomAvatar = null;
                    updateSettingsUI();
                    updatePreview();
                }
            });
            card.addView(avatarResetCell, LayoutHelper.createLinear(MP, WC));

            swUsername = new TextCheckCell(context);
            swUsername.setBackground(Theme.getSelectorDrawable(false));
            int unIcon = getResDrawable("filled_username", "menu_username_set");
            if (unIcon != 0) swUsername.setColorfullIcon(0xFF10B981, unIcon);
            swUsername.setTextAndCheck(isRu ? "Имя в карточке" : "Username", sShowUsername, true);
            swUsername.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    sShowUsername = !swUsername.isChecked();
                    swUsername.setChecked(sShowUsername);
                    updateSettingsUI();
                    updatePreview();
                }
            });
            card.addView(swUsername, LayoutHelper.createLinear(MP, WC));

            usernameEditCell = MusicStatsActivity.createCell(context);
            usernameEditCell.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    AlertDialog.Builder b = new AlertDialog.Builder(context);
                    b.setTitle(isRussian() ? "Имя пользователя" : "Username");
                    final EditTextBoldCursor et = new EditTextBoldCursor(context);
                    et.setText(sCustomUsername != null ? sCustomUsername : getDefaultUsername());
                    et.setSelection(et.getText().length());
                    et.setSingleLine(true);
                    et.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 16);
                    et.setTextColor(Theme.getColor(Theme.key_dialogTextBlack));
                    et.setHintColor(Theme.getColor(Theme.key_dialogTextHint));
                    et.setCursorColor(Theme.getColor(Theme.key_dialogTextBlack));
                    et.setCursorSize(AndroidUtilities.dp(20));
                    et.setLineColors(Theme.getColor(Theme.key_windowBackgroundWhiteInputField), Theme.getColor(Theme.key_windowBackgroundWhiteInputFieldActivated), Theme.getColor(Theme.key_text_RedBold));
                    FrameLayout frame = new FrameLayout(context);
                    frame.setPadding(AndroidUtilities.dp(24), AndroidUtilities.dp(8), AndroidUtilities.dp(24), AndroidUtilities.dp(8));
                    frame.addView(et, LayoutHelper.createFrame(MP, WC));
                    b.setView(frame);
                    b.setPositiveButton(isRussian() ? "Сохранить" : "Save", new AlertDialog.OnButtonClickListener() {
                        @Override
                        public void onClick(AlertDialog dialog, int which) {
                            String input = et.getText().toString().trim();
                            sCustomUsername = !TextUtils.isEmpty(input) ? input : null;
                            updateSettingsUI();
                            updatePreview();
                        }
                    });
                    b.setNegativeButton(isRussian() ? "Отмена" : "Cancel", null);
                    showDialog(b.create());
                }
            });
            card.addView(usernameEditCell, LayoutHelper.createLinear(MP, WC));

            usernameResetCell = MusicStatsActivity.createCell(context);
            usernameResetCell.setColors(Theme.key_text_RedBold, Theme.key_text_RedBold);
            usernameResetCell.setText(isRu ? "Сбросить имя" : "Reset username", true);
            usernameResetCell.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    sCustomUsername = null;
                    updateSettingsUI();
                    updatePreview();
                }
            });
            card.addView(usernameResetCell, LayoutHelper.createLinear(MP, WC));

            final String[] pNamesRu = new String[]{"Аврора", "Неон", "Изумруд", "Закат"};
            final String[] pNamesEn = new String[]{"Aurora", "Neon", "Emerald", "Sunset"};
            bgGradientCell = MusicStatsActivity.createCell(context);
            bgGradientCell.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    final String[] presets = isRu ? pNamesRu : pNamesEn;
                    MusicStatsActivity.showCustomDropdown(context, v, presets, sIsCustomBg ? -1 : sGradientPreset, true, new Main.OnDropdownSelectedListener() {
                        @Override
                        public void onSelected(int index) {
                            sGradientPreset = index;
                            sIsCustomBg = false;
                            SharedPreferences sp = MusicStatsActivity.getTabPreferences();
                            if (sp != null) {
                                sp.edit().putInt("share_gradient_preset", index).apply();
                            }
                            updateSettingsUI();
                            updatePreview();
                        }
                    });
                }
            });
            card.addView(bgGradientCell, LayoutHelper.createLinear(MP, WC));

            bgPickCell = MusicStatsActivity.createCell(context);
            int galIcon = getResDrawable("msg_gallery", "ic_gallery_background");
            bgPickCell.setText(isRu ? "Выбрать фон из галереи" : "Choose background from gallery", false);
            if (galIcon != 0) bgPickCell.setColorfulIcon(0xFF8B5CF6, 0xFF6366F1, galIcon);
            bgPickCell.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    try {
                        Intent intent = new Intent(Intent.ACTION_PICK);
                        intent.setType("image/*");
                        startActivityForResult(intent, REQUEST_PICK_BG);
                    } catch (Throwable t) {
                        FileLog.e(t);
                    }
                }
            });
            card.addView(bgPickCell, LayoutHelper.createLinear(MP, WC));

            bgResetCell = MusicStatsActivity.createCell(context);
            bgResetCell.setColors(Theme.key_text_RedBold, Theme.key_text_RedBold);
            bgResetCell.setText(isRu ? "Сбросить фон" : "Reset background", false);
            bgResetCell.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    sCustomBg = null;
                    sIsCustomBg = false;
                    sGradientPreset = 0;
                    SharedPreferences sp = MusicStatsActivity.getTabPreferences();
                    if (sp != null) {
                        sp.edit().putInt("share_gradient_preset", 0).apply();
                    }
                    updateSettingsUI();
                    updatePreview();
                }
            });
            card.addView(bgResetCell, LayoutHelper.createLinear(MP, WC));

            MusicStatsActivity.addSection(context, parent, card);
        }

        private void updateSettingsUI() {
            boolean isRu = isRussian();
            if (themeCell != null) {
                int thIcon = getResDrawable("msg_theme", "msg_palette");
                String val = isDarkTheme ? (isRu ? "Тёмная" : "Dark") : (isRu ? "Светлая" : "Light");
                if (thIcon != 0) {
                    themeCell.setTextAndValueAndColorfulIcon(isRu ? "Тема карточки" : "Card theme", val, false, thIcon, 0xFF6366F1, 0xFF8B5CF6, true);
                } else {
                    themeCell.setTextAndValue(isRu ? "Тема карточки" : "Card theme", val, true);
                }
            }
            if (swAvatar != null && swAvatar.isChecked() != sShowAvatar) {
                swAvatar.setChecked(sShowAvatar);
            }
            if (avatarPickCell != null) {
                avatarPickCell.setVisibility(sShowAvatar ? View.VISIBLE : View.GONE);
            }
            if (avatarResetCell != null) {
                avatarResetCell.setVisibility(sShowAvatar && sCustomAvatar != null ? View.VISIBLE : View.GONE);
            }
            if (swUsername != null && swUsername.isChecked() != sShowUsername) {
                swUsername.setChecked(sShowUsername);
            }
            if (usernameEditCell != null) {
                usernameEditCell.setVisibility(sShowUsername ? View.VISIBLE : View.GONE);
                String nameVal = sCustomUsername != null ? sCustomUsername : getDefaultUsername();
                usernameEditCell.setTextAndValue(isRu ? "Имя пользователя" : "Username", nameVal, true);
            }
            if (usernameResetCell != null) {
                usernameResetCell.setVisibility(sShowUsername && sCustomUsername != null ? View.VISIBLE : View.GONE);
            }
            final String[] pNamesRu = new String[]{"Аврора", "Неон", "Изумруд", "Закат"};
            final String[] pNamesEn = new String[]{"Aurora", "Neon", "Emerald", "Sunset"};
            if (bgGradientCell != null) {
                String curPreset = sIsCustomBg ? (isRu ? "Своё фото" : "Custom photo") : (isRu ? pNamesRu[sGradientPreset] : pNamesEn[sGradientPreset]);
                int palIcon = getResDrawable("msg_palette", "msg_theme");
                if (palIcon != 0) {
                    bgGradientCell.setTextAndValueAndColorfulIcon(isRu ? "Фон карточки" : "Card Background", curPreset, false, palIcon, 0xFFF59E0B, 0xFFEA580C, true);
                } else {
                    bgGradientCell.setTextAndValue(isRu ? "Фон карточки" : "Card Background", curPreset, true);
                }
            }
            boolean hasCustomBg = sIsCustomBg || sCustomBg != null || sGradientPreset != 0;
            if (bgPickCell != null) {
                bgPickCell.setNeedDivider(hasCustomBg);
            }
            if (bgResetCell != null) {
                bgResetCell.setVisibility(hasCustomBg ? View.VISIBLE : View.GONE);
            }
        }

        private void updateTypeButtons() {
            for (int i = 0; i < cardTypePills.size(); i++) {
                TextView pill = cardTypePills.get(i);
                if (pill != null) {
                    MusicStatsActivity.applySegmentedTabStyle(pill, selectedCardType == i);
                }
            }
        }

        private void updateSubTabRows() {
            if (subTabRow1 == null) return;
            boolean isRu = isRussian();
            if (selectedCardType == CARD_STREAK) {
                subTabRow1.setVisibility(View.VISIBLE);
                subTabRow2.setVisibility(View.GONE);
                btnSub1_0.setText(isRu ? "Стиль 1" : "Style 1");
                btnSub1_1.setText(isRu ? "Стиль 2" : "Style 2");
                btnSub1_2.setVisibility(View.VISIBLE);
                btnSub1_2.setText(isRu ? "Стиль 3" : "Style 3");
            } else if (selectedCardType == CARD_OVERVIEW) {
                subTabRow1.setVisibility(View.VISIBLE);
                subTabRow2.setVisibility(View.GONE);
                btnSub1_2.setVisibility(View.GONE);
                btnSub1_0.setText(isRu ? "За сегодня" : "Today");
                btnSub1_1.setText(isRu ? "За все время" : "All Time");
            } else if (selectedCardType == CARD_TOP) {
                subTabRow1.setVisibility(View.VISIBLE);
                subTabRow2.setVisibility(View.VISIBLE);
                btnSub1_2.setVisibility(View.GONE);
                btnSub1_0.setText(isRu ? "Песни" : "Tracks");
                btnSub1_1.setText(isRu ? "Исполнители" : "Artists");
                btnSub2_0.setText(isRu ? "За сегодня" : "Today");
                btnSub2_1.setText(isRu ? "За все время" : "All Time");
            } else {
                subTabRow1.setVisibility(View.GONE);
                subTabRow2.setVisibility(View.GONE);
            }
            updateSubTabButtons();
        }

        private void updateSubTabButtons() {
            if (selectedCardType == CARD_STREAK) {
                MusicStatsActivity.applySegmentedTabStyle(btnSub1_0, streakStyle == 0);
                MusicStatsActivity.applySegmentedTabStyle(btnSub1_1, streakStyle == 1);
                MusicStatsActivity.applySegmentedTabStyle(btnSub1_2, streakStyle == 2);
            } else if (selectedCardType == CARD_OVERVIEW) {
                MusicStatsActivity.applySegmentedTabStyle(btnSub1_0, overviewPeriod == 0);
                MusicStatsActivity.applySegmentedTabStyle(btnSub1_1, overviewPeriod == 1);
            } else if (selectedCardType == CARD_TOP) {
                MusicStatsActivity.applySegmentedTabStyle(btnSub1_0, topTarget == 0);
                MusicStatsActivity.applySegmentedTabStyle(btnSub1_1, topTarget == 1);
                MusicStatsActivity.applySegmentedTabStyle(btnSub2_0, topPeriod == 0);
                MusicStatsActivity.applySegmentedTabStyle(btnSub2_1, topPeriod == 1);
            }
        }

        @Override
        public void onActivityResultFragment(int requestCode, int resultCode, Intent data) {
            if (resultCode == Activity.RESULT_OK && data != null && data.getData() != null) {
                try {
                    Activity act = getParentActivity();
                    if (act == null && LaunchActivity.instance != null) act = LaunchActivity.instance;
                    if (act != null) {
                        InputStream is = act.getContentResolver().openInputStream(data.getData());
                        Bitmap b = BitmapFactory.decodeStream(is);
                        if (is != null) is.close();
                        if (b != null) {
                            if (requestCode == REQUEST_PICK_AVATAR) {
                                sCustomAvatar = b;
                            } else if (requestCode == REQUEST_PICK_BG) {
                                sCustomBg = b;
                                sIsCustomBg = true;
                            }
                            updateSettingsUI();
                            updatePreview();
                        }
                    }
                } catch (Throwable t) {
                    FileLog.e(t);
                }
            }
        }

        private void updatePreview() {
            if (previewView != null) {
                Bitmap av = sCustomAvatar != null ? sCustomAvatar : getDefaultAvatar();
                String un = sCustomUsername != null ? sCustomUsername : getDefaultUsername();
                Bitmap bg = sIsCustomBg ? sCustomBg : null;
                previewView.update(selectedCardType, isDarkTheme,
                                   streakStyle, overviewPeriod, topTarget, topPeriod,
                                   isRussian(), sShowAvatar, sShowUsername, av, un, bg);
            }
        }

        private Bitmap renderCardBitmap() {
            Bitmap bmp = Bitmap.createBitmap(1080, 1350, Bitmap.Config.ARGB_8888);
            Canvas canvas = new Canvas(bmp);
            Bitmap av = sCustomAvatar != null ? sCustomAvatar : getDefaultAvatar();
            String un = sCustomUsername != null ? sCustomUsername : getDefaultUsername();
            Bitmap bg = sIsCustomBg ? sCustomBg : null;
            new CardDrawer().draw(canvas, 1080, 1350, isDarkTheme,
                                  selectedCardType, streakStyle, overviewPeriod, topTarget, topPeriod,
                                  isRussian(), sShowAvatar, sShowUsername, av, un, bg);
            return bmp;
        }

        private void saveCard(Context context) {
            try {
                Bitmap bmp = renderCardBitmap();
                boolean ok = saveBitmapToGallery(context, bmp, "music_stats");
                if (ok) {
                    Toast.makeText(context, isRussian() ? "Картинка сохранена в галерею!" : "Saved to gallery!", Toast.LENGTH_SHORT).show();
                } else {
                    Toast.makeText(context, isRussian() ? "Не удалось сохранить картинку" : "Failed to save image", Toast.LENGTH_SHORT).show();
                }
            } catch (Throwable t) {
                FileLog.e(t);
                Toast.makeText(context, isRussian() ? "Ошибка сохранения" : "Save error", Toast.LENGTH_SHORT).show();
            }
        }

        private void shareCard(final Context context) {
            try {
                final Bitmap bmp = renderCardBitmap();
                if (bmp == null) return;
                final File tempFile = saveBitmapToTempFile(bmp, "music_stats_card");
                if (tempFile == null) {
                    shareBitmap(context, bmp, "music_stats", isRussian());
                    return;
                }

                pyOpenChatPicker(new DialogSelectCallback() {
                    @Override
                    public void onDialogSelected(final long dialogId) {
                        AndroidUtilities.runOnUIThread(new Runnable() {
                            @Override
                            public void run() {
                                try {
                                    sendPhotoToDialog(dialogId, tempFile);
                                    Context ctx = LaunchActivity.instance;
                                    if (ctx != null) {
                                        Toast.makeText(ctx, isRussian() ? "Карточка отправлена в чат!" : "Card sent to chat!", Toast.LENGTH_SHORT).show();
                                    }
                                } catch (Throwable t) {
                                    FileLog.e(t);
                                }
                            }
                        }, 100);
                    }
                });
            } catch (Throwable t) {
                FileLog.e(t);
                shareBitmap(context, renderCardBitmap(), "music_stats", isRussian());
            }
        }
    }

    // =========================================================================
    // Format Duration Equivalence (e.g. "2 мес. 14 дн. 8 ч.")
    // =========================================================================
    public static String formatDurationEquiv(long totalSeconds, boolean isRu) {
        long days = totalSeconds / 86400L;
        long months = days / 30L;
        long remDays = days % 30L;
        long remHours = (totalSeconds % 86400L) / 3600L;
        long remMins = (totalSeconds % 3600L) / 60L;

        StringBuilder sb = new StringBuilder();
        if (months > 0) {
            sb.append(months).append(isRu ? " \u043c\u0435\u0441. " : " mo. ");
        }
        if (remDays > 0) {
            sb.append(remDays).append(isRu ? " \u0434\u043d. " : " d. ");
        }
        if (remHours > 0) {
            sb.append(remHours).append(isRu ? " \u0447. " : " h. ");
        }
        if (sb.length() == 0 && remMins > 0) {
            sb.append(remMins).append(isRu ? " \u043c\u0438\u043d." : " min.");
        }
        String res = sb.toString().trim();
        return res.isEmpty() ? (isRu ? "\u043c\u0435\u043d\u044c\u0448\u0435 \u0447\u0430\u0441\u0430" : "< 1 hour") : res;
    }

    // =========================================================================
    // Streak Milestone Notification & Confetti
    // =========================================================================
    public static void checkStreakMilestoneNotification() {
        try {
            SharedPreferences prefs = StatsStore.getInstance().getPreferences();
            if (prefs == null) return;
            boolean notifyStreak = prefs.getBoolean("notify_streak", true);
            if (!notifyStreak) return;
            boolean isDebug = prefs.getBoolean("debug_mode", false);

            String today = getTodayDateStr();
            String lastNotifiedDate = prefs.getString("last_streak_notified_date", "");

            if (!isDebug && today.equals(lastNotifiedDate)) {
                return;
            }

            DayData todayData = StatsStore.getInstance().getDayData(today);
            boolean listenedToday = (todayData != null && (todayData.seconds >= 15 || todayData.tracks > 0));
            if (!isDebug && !listenedToday) {
                return;
            }

            if (!isDebug && todayData != null && todayData.tracks > 1) {
                // Today was already updated prior to this track (e.g. from external platforms); do not show notification
                prefs.edit().putString("last_streak_notified_date", today).apply();
                return;
            }

            int streak = StatsStore.getInstance().calculateCurrentStreak();
            if (!isDebug && streak <= 0) {
                return;
            }

            if (!isDebug) {
                prefs.edit().putString("last_streak_notified_date", today).apply();
            }

            final int displayStreak = (isDebug && streak <= 0) ? 7 : Math.max(streak, 1);
            AndroidUtilities.runOnUIThread(new Runnable() {
                @Override
                public void run() {
                    StreakNotificationDialog.show(displayStreak);
                }
            });
        } catch (Throwable t) {
            FileLog.e(t);
        }
    }

    public static class StreakNotificationDialog {
        public static void show(final int streak) {
            try {
                Context context = null;
                BaseFragment lastFrag = LaunchActivity.getLastFragment();
                if (lastFrag != null && lastFrag.getParentActivity() != null) {
                    context = lastFrag.getParentActivity();
                }
                if (context == null && LaunchActivity.instance != null) {
                    context = LaunchActivity.instance;
                }
                if (context == null) {
                    context = ApplicationLoader.applicationContext;
                }
                if (context == null) return;

                boolean isRu = isRussian();
                AlertDialog.Builder builder = new AlertDialog.Builder(context);
                builder.setTitle("\ud83d\udd25 " + (isRu ? "Ударный режим!" : "Streak Active!"));
                builder.setMessage(String.format(isRu ? "Серия: %d %s\n\nМузыка каждый день без перерывов! Серия продолжается." : "Streak: %d %s\n\nMusic every day without breaks! Your streak goes on.", streak, CardDrawer.formatStreakSuffix(streak, isRu).toLowerCase(isRu ? Locale.forLanguageTag("ru") : Locale.US)));
                builder.setPositiveButton(isRu ? "Отлично!" : "Awesome!", null);
                builder.setNeutralButton(isRu ? "Поделиться" : "Share", new AlertDialog.OnButtonClickListener() {
                    @Override
                    public void onClick(AlertDialog dialog, int which) {
                        shareStreakToChat();
                    }
                });
                builder.show();
            } catch (Throwable t) {
                FileLog.e(t);
            }
        }
    }

    // =========================================================================
    // Compact Streak Calendar Dialog
    // =========================================================================
    public static class StreakCalendarDialog {
        public static void show(Context context) {
            show(context, null, null);
        }

        public static void show(Context context, String initialDate) {
            show(context, initialDate, null);
        }

        public static void show(final Context context, final String initialDate, final OnDateSelectedListener onDateSelected) {
            try {
                Context targetContext = context;
                if (targetContext == null) {
                    BaseFragment lastFrag = LaunchActivity.getLastFragment();
                    if (lastFrag != null && lastFrag.getParentActivity() != null) {
                        targetContext = lastFrag.getParentActivity();
                    }
                    if (targetContext == null && LaunchActivity.instance != null) {
                        targetContext = LaunchActivity.instance;
                    }
                    if (targetContext == null) {
                        targetContext = ApplicationLoader.applicationContext;
                    }
                }
                if (targetContext == null) return;
                final Context fContext = targetContext;

                final boolean isRu = isRussian();
                final SimpleDateFormat sdf = new SimpleDateFormat("yyyy-MM-dd", Locale.US);
                final Calendar nowCal = Calendar.getInstance();
                final String todayStr = sdf.format(nowCal.getTime());

                final Calendar viewCal = (Calendar) nowCal.clone();
                viewCal.set(Calendar.DAY_OF_MONTH, 1);
                final String[] selectedDateHolder = new String[]{todayStr};
                if (!TextUtils.isEmpty(initialDate)) {
                    try {
                        Date d = sdf.parse(initialDate);
                        if (d != null) {
                            Calendar initCal = Calendar.getInstance();
                            initCal.setTime(d);
                            viewCal.set(Calendar.YEAR, initCal.get(Calendar.YEAR));
                            viewCal.set(Calendar.MONTH, initCal.get(Calendar.MONTH));
                            viewCal.set(Calendar.DAY_OF_MONTH, 1);
                            selectedDateHolder[0] = initialDate;
                        }
                    } catch (Exception ignored) {}
                }

                final M3Palette pal = M3Palette.resolve(fContext);
                final Dialog dialog = new Dialog(fContext);
                dialog.requestWindowFeature(android.view.Window.FEATURE_NO_TITLE);

                FrameLayout outer = new FrameLayout(fContext);
                outer.setPadding(AndroidUtilities.dp(18), AndroidUtilities.dp(18), AndroidUtilities.dp(18), AndroidUtilities.dp(18));

                final LinearLayout card = new LinearLayout(fContext);
                card.setOrientation(LinearLayout.VERTICAL);
                card.setBackground(createM3Shape(pal.surfaceContainerHigh, 28, 28, 0));
                card.setPadding(AndroidUtilities.dp(20), AndroidUtilities.dp(20), AndroidUtilities.dp(20), AndroidUtilities.dp(18));

                TextView dlgTitle = new TextView(fContext);
                dlgTitle.setText(isRu ? "Календарь ударного режима" : "Streak Calendar");
                dlgTitle.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 18);
                dlgTitle.setTypeface(AndroidUtilities.bold());
                dlgTitle.setTextColor(pal.onSurface);
                dlgTitle.setPadding(0, 0, 0, AndroidUtilities.dp(12));
                card.addView(dlgTitle);


                // 1. Navigation row: [‹]  [Октябрь 2026]  [›]
                final String[] monthsRu = new String[]{
                    "Январь", "Февраль", "Март", "Апрель", "Май", "Июнь",
                    "Июль", "Август", "Сентябрь", "Октябрь", "Ноябрь", "Декабрь"
                };
                final String[] monthsEn = new String[]{
                    "January", "February", "March", "April", "May", "June",
                    "July", "August", "September", "October", "November", "December"
                };

                LinearLayout navRow = new LinearLayout(fContext);
                navRow.setOrientation(LinearLayout.HORIZONTAL);
                navRow.setGravity(Gravity.CENTER_VERTICAL);
                navRow.setPadding(0, 0, 0, AndroidUtilities.dp(10));

                int navRipple = (pal.onSurface & 0x00FFFFFF) | 0x1A000000;
                final TextView btnPrev = new TextView(fContext);
                btnPrev.setText("‹");
                btnPrev.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 20);
                btnPrev.setTypeface(Typeface.DEFAULT_BOLD);
                btnPrev.setTextColor(pal.onSurface);
                btnPrev.setGravity(Gravity.CENTER);
                btnPrev.setBackground(createM3Ripple(pal.surfaceContainer, navRipple, 999, 999, 0));
                navRow.addView(btnPrev, LayoutHelper.createLinear(34, 34));

                final TextView monthYearTv = new TextView(fContext);
                monthYearTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 15);
                monthYearTv.setTypeface(AndroidUtilities.bold());
                monthYearTv.setTextColor(pal.onSurface);
                monthYearTv.setGravity(Gravity.CENTER);
                navRow.addView(monthYearTv, new LinearLayout.LayoutParams(0, -2, 1.0f));

                final TextView btnNext = new TextView(fContext);
                btnNext.setText("›");
                btnNext.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 20);
                btnNext.setTypeface(Typeface.DEFAULT_BOLD);
                btnNext.setTextColor(pal.onSurface);
                btnNext.setGravity(Gravity.CENTER);
                btnNext.setBackground(createM3Ripple(pal.surfaceContainer, navRipple, 999, 999, 0));
                navRow.addView(btnNext, LayoutHelper.createLinear(34, 34));
                card.addView(navRow);

                // 2. Days of week row
                LinearLayout dowRow = new LinearLayout(fContext);
                dowRow.setOrientation(LinearLayout.HORIZONTAL);
                dowRow.setPadding(0, 0, 0, AndroidUtilities.dp(6));
                String[] dowLabelsRu = new String[]{"Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"};
                String[] dowLabelsEn = new String[]{"Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"};
                for (int i = 0; i < 7; i++) {
                    TextView tv = new TextView(fContext);
                    tv.setText(isRu ? dowLabelsRu[i] : dowLabelsEn[i]);
                    tv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 11);
                    tv.setTypeface(Typeface.DEFAULT_BOLD);
                    tv.setTextColor(pal.onSurfaceVariant);
                    tv.setGravity(Gravity.CENTER);
                    dowRow.addView(tv, new LinearLayout.LayoutParams(0, -2, 1.0f));
                }
                card.addView(dowRow);

                // 3. Calendar grid container
                final LinearLayout gridContainer = new LinearLayout(fContext);
                gridContainer.setOrientation(LinearLayout.VERTICAL);
                card.addView(gridContainer, LayoutHelper.createLinear(-1, -2, 0, 0, 0, 8));

                // 4. Selected Day Detail card (M3 tonal surfaceContainer)
                final LinearLayout detailCard = new LinearLayout(fContext);
                detailCard.setOrientation(LinearLayout.VERTICAL);
                detailCard.setBackground(createM3Shape(pal.surfaceContainer, 18, 18, 0));
                detailCard.setPadding(AndroidUtilities.dp(14), AndroidUtilities.dp(10), AndroidUtilities.dp(14), AndroidUtilities.dp(10));

                final TextView detailDateTv = new TextView(fContext);
                detailDateTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13);
                detailDateTv.setTypeface(AndroidUtilities.bold());
                detailDateTv.setTextColor(pal.onSurface);
                detailCard.addView(detailDateTv);

                final TextView detailStatsTv = new TextView(fContext);
                detailStatsTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 12);
                detailStatsTv.setTextColor(pal.onSurfaceVariant);
                detailStatsTv.setPadding(0, AndroidUtilities.dp(2), 0, 0);
                detailCard.addView(detailStatsTv);

                card.addView(detailCard, LayoutHelper.createLinear(-1, -2, 0, 2, 0, 6));

                // 5. Month Summary Text
                final TextView monthSummaryTv = new TextView(fContext);
                monthSummaryTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 11.5f);
                monthSummaryTv.setGravity(Gravity.CENTER);
                monthSummaryTv.setTextColor(pal.onSurfaceVariant);
                card.addView(monthSummaryTv, LayoutHelper.createLinear(-1, -2, 0, 4, 0, 14));


                final Runnable[] renderHolder = new Runnable[1];
                renderHolder[0] = new Runnable() {
                    @Override
                    public void run() {
                        int year = viewCal.get(Calendar.YEAR);
                        int month = viewCal.get(Calendar.MONTH);
                        monthYearTv.setText((isRu ? monthsRu[month] : monthsEn[month]) + " " + year);

                        boolean isCurrentMonth = (year == nowCal.get(Calendar.YEAR) && month == nowCal.get(Calendar.MONTH));
                        boolean isFutureMonth = (year > nowCal.get(Calendar.YEAR) || (year == nowCal.get(Calendar.YEAR) && month > nowCal.get(Calendar.MONTH)));

                        btnNext.setEnabled(!isCurrentMonth && !isFutureMonth);
                        btnNext.setAlpha((!isCurrentMonth && !isFutureMonth) ? 1.0f : 0.25f);
                        btnPrev.setEnabled(year >= 2020);
                        btnPrev.setAlpha(year >= 2020 ? 1.0f : 0.25f);

                        gridContainer.removeAllViews();

                        Calendar cal = (Calendar) viewCal.clone();
                        cal.set(Calendar.DAY_OF_MONTH, 1);
                        int firstDow = cal.get(Calendar.DAY_OF_WEEK);
                        int emptyDays = (firstDow == Calendar.SUNDAY) ? 6 : (firstDow - Calendar.MONDAY);
                        int maxDays = cal.getActualMaximum(Calendar.DAY_OF_MONTH);
                        int totalCells = emptyDays + maxDays;
                        int numRows = (totalCells + 6) / 7;

                        int activeDaysInMonth = 0;

                        for (int r = 0; r < numRows; r++) {
                            LinearLayout weekRow = new LinearLayout(fContext);
                            weekRow.setOrientation(LinearLayout.HORIZONTAL);
                            for (int c = 0; c < 7; c++) {
                                int cellIdx = r * 7 + c;
                                if (cellIdx < emptyDays || cellIdx >= totalCells) {
                                    weekRow.addView(new View(fContext), new LinearLayout.LayoutParams(0, AndroidUtilities.dp(34), 1.0f));
                                } else {
                                    final int dayNum = cellIdx - emptyDays + 1;
                                    final String dStr = String.format(Locale.US, "%04d-%02d-%02d", year, month + 1, dayNum);
                                    DayData dd = StatsStore.getInstance().getDayData(dStr);
                                    boolean listened = (dd != null && (dd.seconds >= 15 || dd.tracks > 0));
                                    boolean isToday = dStr.equals(todayStr);
                                    boolean isPast = dStr.compareTo(todayStr) < 0;
                                    boolean isFuture = dStr.compareTo(todayStr) > 0;
                                    boolean isSelected = dStr.equals(selectedDateHolder[0]);

                                    if (listened) {
                                        activeDaysInMonth++;
                                    }

                                    FrameLayout cell = new FrameLayout(fContext);
                                    TextView dayTv = new TextView(fContext);
                                    dayTv.setText(String.valueOf(dayNum));
                                    dayTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 12);
                                    dayTv.setGravity(Gravity.CENTER);

                                    int cellBg = Color.TRANSPARENT;
                                    int strokeCol = 0;
                                    float strokeW = 0f;
                                    int txtCol = pal.onSurface;

                                    if (isSelected) {
                                        cellBg = pal.primary;
                                        txtCol = pal.onPrimary;
                                        strokeCol = 0;
                                        strokeW = 0f;
                                    } else if (listened) {
                                        cellBg = pal.playingBg;
                                        strokeCol = pal.playingFg;
                                        strokeW = 1.2f;
                                        txtCol = pal.playingFg;
                                    } else if (isToday) {
                                        cellBg = pal.primaryContainer;
                                        strokeCol = pal.primary;
                                        strokeW = 1.2f;
                                        txtCol = pal.onPrimaryContainer;
                                    } else if (isPast) {
                                        txtCol = pal.onSurfaceVariant;
                                        strokeCol = pal.outlineVariant;
                                        strokeW = 0.8f;
                                    } else {
                                        txtCol = (pal.onSurfaceVariant & 0x00FFFFFF) | 0x4D000000;
                                    }

                                    dayTv.setBackground(MusicStatsActivity.createSquircleDrawable(cellBg, strokeCol, strokeW, 999));
                                    dayTv.setTextColor(txtCol);
                                    dayTv.setTypeface(Typeface.DEFAULT_BOLD);

                                    if (!isFuture) {
                                        cell.setOnClickListener(new View.OnClickListener() {
                                            @Override
                                            public void onClick(View v) {
                                                selectedDateHolder[0] = dStr;
                                                renderHolder[0].run();
                                            }
                                        });
                                    }

                                    cell.addView(dayTv, LayoutHelper.createFrame(30, 30, Gravity.CENTER));
                                    weekRow.addView(cell, new LinearLayout.LayoutParams(0, AndroidUtilities.dp(34), 1.0f));
                                }
                            }
                            gridContainer.addView(weekRow);
                        }

                        // Update detailCard
                        String selDate = selectedDateHolder[0];
                        DayData selData = StatsStore.getInstance().getDayData(selDate);
                        boolean selListened = (selData != null && (selData.seconds >= 15 || selData.tracks > 0));
                        boolean selIsToday = selDate.equals(todayStr);
                        boolean selIsPast = selDate.compareTo(todayStr) < 0;

                        try {
                            String[] p = selDate.split("-");
                            int sy = Integer.parseInt(p[0]);
                            int sm = Integer.parseInt(p[1]) - 1;
                            int sd = Integer.parseInt(p[2]);
                            String[] genMonthsRu = new String[]{
                                "января", "февраля", "марта", "апреля", "мая", "июня",
                                "июля", "августа", "сентября", "октября", "ноября", "декабря"
                            };
                            String dateFormatted = isRu ? (sd + " " + genMonthsRu[sm] + " " + sy + " г.") : (monthsEn[sm] + " " + sd + ", " + sy);
                            detailDateTv.setText(dateFormatted + (selIsToday ? (isRu ? " (Сегодня)" : " (Today)") : ""));
                        } catch (Exception ex) {
                            detailDateTv.setText(selDate);
                        }

                        if (selListened) {
                            detailStatsTv.setVisibility(View.VISIBLE);
                            int trCount = selData != null ? selData.tracks : 0;
                            long sec = selData != null ? selData.seconds : 0;
                            detailStatsTv.setText((isRu ? "Прослушано: " : "Played: ") + formatTracksCount(trCount, isRu) + " • " + formatDuration(sec, isRu));
                        } else if (selIsToday) {
                            detailStatsTv.setVisibility(View.VISIBLE);
                            detailStatsTv.setText(isRu ? "Музыка ещё не играла" : "No music played yet");
                        } else if (selIsPast) {
                            detailStatsTv.setVisibility(View.VISIBLE);
                            detailStatsTv.setText(isRu ? "Музыка не играла" : "No music played");
                        } else {
                            detailStatsTv.setVisibility(View.GONE);
                        }

                        monthSummaryTv.setText(String.format(Locale.US,
                            isRu ? "Активных дней в этом месяце: %d из %d" : "Active days this month: %d of %d",
                            activeDaysInMonth, maxDays));
                    }
                };

                btnPrev.setOnClickListener(new View.OnClickListener() {
                    @Override
                    public void onClick(View v) {
                        viewCal.add(Calendar.MONTH, -1);
                        int y = viewCal.get(Calendar.YEAR);
                        int m = viewCal.get(Calendar.MONTH);
                        if (y == nowCal.get(Calendar.YEAR) && m == nowCal.get(Calendar.MONTH)) {
                            selectedDateHolder[0] = todayStr;
                        } else {
                            int lastDay = viewCal.getActualMaximum(Calendar.DAY_OF_MONTH);
                            String picked = String.format(Locale.US, "%04d-%02d-%02d", y, m + 1, lastDay);
                            for (int d = lastDay; d >= 1; d--) {
                                String test = String.format(Locale.US, "%04d-%02d-%02d", y, m + 1, d);
                                DayData dd = StatsStore.getInstance().getDayData(test);
                                if (dd != null && (dd.seconds >= 15 || dd.tracks > 0)) {
                                    picked = test;
                                    break;
                                }
                            }
                            selectedDateHolder[0] = picked;
                        }
                        renderHolder[0].run();
                    }
                });

                btnNext.setOnClickListener(new View.OnClickListener() {
                    @Override
                    public void onClick(View v) {
                        viewCal.add(Calendar.MONTH, 1);
                        int y = viewCal.get(Calendar.YEAR);
                        int m = viewCal.get(Calendar.MONTH);
                        if (y == nowCal.get(Calendar.YEAR) && m == nowCal.get(Calendar.MONTH)) {
                            selectedDateHolder[0] = todayStr;
                        } else {
                            int lastDay = viewCal.getActualMaximum(Calendar.DAY_OF_MONTH);
                            String picked = String.format(Locale.US, "%04d-%02d-%02d", y, m + 1, lastDay);
                            for (int d = lastDay; d >= 1; d--) {
                                String test = String.format(Locale.US, "%04d-%02d-%02d", y, m + 1, d);
                                DayData dd = StatsStore.getInstance().getDayData(test);
                                if (dd != null && (dd.seconds >= 15 || dd.tracks > 0)) {
                                    picked = test;
                                    break;
                                }
                            }
                            selectedDateHolder[0] = picked;
                        }
                        renderHolder[0].run();
                    }
                });

                renderHolder[0].run();

                LinearLayout btnRow = new LinearLayout(fContext);
                btnRow.setOrientation(LinearLayout.HORIZONTAL);
                btnRow.setGravity(Gravity.RIGHT | Gravity.CENTER_VERTICAL);

                if (onDateSelected != null) {
                    TextView cancelBtn = new TextView(fContext);
                    cancelBtn.setText(isRu ? "Отмена" : "Cancel");
                    cancelBtn.setAllCaps(false);
                    cancelBtn.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 14);
                    cancelBtn.setTypeface(AndroidUtilities.bold());
                    cancelBtn.setTextColor(pal.onSecondaryContainer);
                    cancelBtn.setGravity(Gravity.CENTER);
                    int secRipple = (pal.onSecondaryContainer & 0x00FFFFFF) | 0x22000000;
                    cancelBtn.setBackground(createM3Ripple(pal.secondaryContainer, secRipple, 999, 999, 0));
                    cancelBtn.setPadding(AndroidUtilities.dp(18), AndroidUtilities.dp(10), AndroidUtilities.dp(18), AndroidUtilities.dp(10));
                    cancelBtn.setOnClickListener(new View.OnClickListener() {
                        @Override
                        public void onClick(View v) {
                            v.performHapticFeedback(HapticFeedbackConstants.KEYBOARD_TAP);
                            dialog.dismiss();
                        }
                    });
                    btnRow.addView(cancelBtn, LayoutHelper.createLinear(WC, WC, 0, 0, 8, 0));

                    TextView okBtn = new TextView(fContext);
                    okBtn.setText(isRu ? "Выбрать" : "Select");
                    okBtn.setAllCaps(false);
                    okBtn.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 14);
                    okBtn.setTypeface(AndroidUtilities.bold());
                    okBtn.setTextColor(pal.onPrimary);
                    okBtn.setGravity(Gravity.CENTER);
                    int priRipple = (pal.onPrimary & 0x00FFFFFF) | 0x26000000;
                    okBtn.setBackground(createM3Ripple(pal.primary, priRipple, 999, 999, 0));
                    okBtn.setPadding(AndroidUtilities.dp(20), AndroidUtilities.dp(10), AndroidUtilities.dp(20), AndroidUtilities.dp(10));
                    okBtn.setOnClickListener(new View.OnClickListener() {
                        @Override
                        public void onClick(View v) {
                            v.performHapticFeedback(HapticFeedbackConstants.KEYBOARD_TAP);
                            dialog.dismiss();
                            try {
                                onDateSelected.onDateSelected(selectedDateHolder[0]);
                            } catch (Throwable t) {
                                FileLog.e(t);
                            }
                        }
                    });
                    btnRow.addView(okBtn, LayoutHelper.createLinear(WC, WC));
                } else {
                    TextView closeBtn = new TextView(fContext);
                    closeBtn.setText(isRu ? "Закрыть" : "Close");
                    closeBtn.setAllCaps(false);
                    closeBtn.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 14);
                    closeBtn.setTypeface(AndroidUtilities.bold());
                    closeBtn.setTextColor(pal.onPrimary);
                    closeBtn.setGravity(Gravity.CENTER);
                    int priRipple = (pal.onPrimary & 0x00FFFFFF) | 0x26000000;
                    closeBtn.setBackground(createM3Ripple(pal.primary, priRipple, 999, 999, 0));
                    closeBtn.setPadding(AndroidUtilities.dp(22), AndroidUtilities.dp(10), AndroidUtilities.dp(22), AndroidUtilities.dp(10));
                    closeBtn.setOnClickListener(new View.OnClickListener() {
                        @Override
                        public void onClick(View v) {
                            v.performHapticFeedback(HapticFeedbackConstants.KEYBOARD_TAP);
                            dialog.dismiss();
                        }
                    });
                    btnRow.addView(closeBtn, LayoutHelper.createLinear(WC, WC));
                }

                card.addView(btnRow, LayoutHelper.createLinear(MP, WC));
                outer.addView(card, LayoutHelper.createFrame(MP, WC));
                dialog.setContentView(outer);
                if (dialog.getWindow() != null) {
                    dialog.getWindow().setBackgroundDrawable(new ColorDrawable(Color.TRANSPARENT));
                    dialog.getWindow().setLayout(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
                }
                dialog.show();
            } catch (Throwable t) {
                FileLog.e(t);
            }
        }
    }

    // =========================================================================
    // Year Review Startup Popup & Activity
    // =========================================================================
    public static void pyCheckYearReviewStartupPopup() {
        try {
            SharedPreferences prefs = StatsStore.getInstance().getPreferences();
            if (prefs == null) return;
            boolean notifyYear = prefs.getBoolean("notify_year_review", true);
            if (!notifyYear) return;
            boolean isDebug = prefs.getBoolean("debug_mode", false);

            Calendar cal = Calendar.getInstance();
            boolean isJanuary = (cal.get(Calendar.MONTH) == Calendar.JANUARY);
            boolean isJan1 = (isJanuary && cal.get(Calendar.DAY_OF_MONTH) == 1);

            if (!isJan1) {
                return;
            }

            final int reviewYear = cal.get(Calendar.YEAR) - 1;
            String lastShownKey = "last_year_review_popup_" + reviewYear;
            boolean alreadyShown = prefs.getBoolean(lastShownKey, false);

            if (alreadyShown) {
                return;
            }

            prefs.edit().putBoolean(lastShownKey, true).apply();

            AndroidUtilities.runOnUIThread(new Runnable() {
                @Override
                public void run() {
                    YearReviewPopupDialog.show(reviewYear);
                }
            });
        } catch (Throwable t) {
            FileLog.e(t);
        }
    }

    public static class YearReviewPopupDialog {
        public static void show(final int reviewYear) {
            try {
                Context context = null;
                BaseFragment lastFrag = LaunchActivity.getLastFragment();
                if (lastFrag != null && lastFrag.getParentActivity() != null) {
                    context = lastFrag.getParentActivity();
                }
                if (context == null && LaunchActivity.instance != null) {
                    context = LaunchActivity.instance;
                }
                if (context == null) {
                    context = ApplicationLoader.applicationContext;
                }
                if (context == null) return;

                boolean isRu = isRussian();
                AlertDialog.Builder builder = new AlertDialog.Builder(context);
                builder.setTitle(String.format(isRu ? "\ud83c\udf1f Итоги года %d" : "\ud83c\udf1f Year in Music %d", reviewYear));
                builder.setMessage(isRu
                    ? "Уже доступны для просмотра!\n\nПосетите вкладку статистики или посмотрите прямо сейчас, чтобы узнать, как звучал ваш год."
                    : "Now ready to explore!\n\nVisit Max Music Stats or view right now to discover your top tracks, artists, and records.");
                builder.setPositiveButton(isRu ? "Смотреть итоги" : "Explore Year Review", new AlertDialog.OnButtonClickListener() {
                    @Override
                    public void onClick(AlertDialog dialog, int which) {
                        BaseFragment frag = LaunchActivity.getLastFragment();
                        if (frag != null) {
                            frag.presentFragment(new YearReviewActivity(reviewYear));
                        }
                    }
                });
                builder.setNegativeButton(isRu ? "Позже" : "Later", null);
                builder.show();
            } catch (Throwable t) {
                FileLog.e(t);
            }
        }
    }

    public static class YearReviewActivity extends BaseFragment {
        private final int reviewYear;
        private StatsStore.YearReviewData data;
        private int currentCard = 0;
        private final int TOTAL_CARDS = 8;

        private FrameLayout cardContainer;
        private LinearLayout segmentsLayout;
        private final List<View> segmentBars = new ArrayList<View>();
        private TextView btnPrev;
        private TextView btnNext;

        public YearReviewActivity(int reviewYear) {
            this.reviewYear = reviewYear;
        }

        @Override
        public boolean onFragmentCreate() {
            this.data = StatsStore.getInstance().getYearReviewData(this.reviewYear);
            if (StatsStore.isDebugMode() && (this.data == null || this.data.totalSeconds == 0)) {
                this.data = new StatsStore.YearReviewData();
                this.data.year = this.reviewYear;
                this.data.totalSeconds = 142850L;
                this.data.totalTracks = 348;
                this.data.activeDays = 64;
                this.data.peakMonthName = isRussian() ? "\u041e\u043a\u0442\u044f\u0431\u0440\u044c" : "October";
                this.data.peakMonthTracks = 82;

                SongItem s1 = new SongItem("Blinding Lights", "The Weeknd", 200);
                s1.playCount = 42;
                s1.listenTimeSec = 8400L;
                this.data.topSongs.add(s1);

                SongItem s2 = new SongItem("Starboy", "The Weeknd", 230);
                s2.playCount = 31;
                s2.listenTimeSec = 7130L;
                this.data.topSongs.add(s2);

                SongItem s3 = new SongItem("Get Lucky", "Daft Punk", 248);
                s3.playCount = 27;
                s3.listenTimeSec = 6696L;
                this.data.topSongs.add(s3);

                ArtistItem a1 = new ArtistItem("The Weeknd"); a1.totalSeconds = 18500L; a1.totalTracks = 78; this.data.topArtists.add(a1);
                ArtistItem a2 = new ArtistItem("Daft Punk"); a2.totalSeconds = 12300L; a2.totalTracks = 45; this.data.topArtists.add(a2);
                ArtistItem a3 = new ArtistItem("Queen"); a3.totalSeconds = 9400L; a3.totalTracks = 38; this.data.topArtists.add(a3);
            }
            return super.onFragmentCreate();
        }

        @Override
        public View createView(final Context context) {
            if (actionBar == null) {
                actionBar = createActionBar(context);
            }
            actionBar.setBackButtonDrawable(new BackDrawable(false));
            actionBar.setTitle(String.format(isRussian() ? "\u0418\u0442\u043e\u0433\u0438 \u0433\u043e\u0434\u0430 %d" : "Year in Music %d", reviewYear));
            styleActionBarM3(actionBar, context);
            actionBar.setActionBarMenuOnItemClick(new ActionBar.ActionBarMenuOnItemClick() {
                @Override
                public void onItemClick(int id) {
                    if (id == -1) finishFragment();
                }
            });

            FrameLayout root = new FrameLayout(context);
            GradientDrawable rootBg = new GradientDrawable(GradientDrawable.Orientation.TOP_BOTTOM, new int[]{0xFF0E1621, 0xFF17212B, 0xFF0B0F19});
            root.setBackground(rootBg);
            fragmentView = root;

            LinearLayout content = new LinearLayout(context);
            content.setOrientation(LinearLayout.VERTICAL);
            root.addView(content, LayoutHelper.createFrame(-1, -1));

            // 1. Top Story Progress Segmented Bars
            segmentsLayout = new LinearLayout(context);
            segmentsLayout.setOrientation(LinearLayout.HORIZONTAL);
            segmentsLayout.setPadding(AndroidUtilities.dp(16), AndroidUtilities.dp(12), AndroidUtilities.dp(16), AndroidUtilities.dp(12));
            segmentBars.clear();
            for (int i = 0; i < TOTAL_CARDS; i++) {
                View bar = new View(context);
                bar.setBackground(createPillDrawable(0x33FFFFFF, AndroidUtilities.dp(2)));
                segmentsLayout.addView(bar, new LinearLayout.LayoutParams(0, AndroidUtilities.dp(3), 1.0f));
                segmentBars.add(bar);
                if (i < TOTAL_CARDS - 1) {
                    segmentsLayout.addView(new View(context), LayoutHelper.createLinear(4, -1));
                }
            }
            content.addView(segmentsLayout, LayoutHelper.createLinear(-1, -2));

            // 2. Center Card Container
            cardContainer = new FrameLayout(context);
            content.addView(cardContainer, new LinearLayout.LayoutParams(-1, 0, 1.0f));

            // 3. Bottom Navigation Bar: [<- Назад]   [Далее ->]
            LinearLayout bottomBar = new LinearLayout(context);
            bottomBar.setOrientation(LinearLayout.HORIZONTAL);
            bottomBar.setGravity(Gravity.CENTER_VERTICAL);
            bottomBar.setPadding(AndroidUtilities.dp(20), AndroidUtilities.dp(12), AndroidUtilities.dp(20), AndroidUtilities.dp(20));

            btnPrev = new TextView(context);
            btnPrev.setText(isRussian() ? "\u2190 \u041d\u0430\u0437\u0430\u0434" : "\u2190 Back");
            btnPrev.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 15);
            btnPrev.setTypeface(Typeface.DEFAULT_BOLD);
            btnPrev.setTextColor(Color.WHITE);
            btnPrev.setGravity(Gravity.CENTER);
            btnPrev.setBackground(createPillDrawable(0x2EFFFFFF, AndroidUtilities.dp(14)));
            btnPrev.setPadding(AndroidUtilities.dp(18), AndroidUtilities.dp(12), AndroidUtilities.dp(18), AndroidUtilities.dp(12));
            btnPrev.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    if (currentCard > 0) {
                        showCard(currentCard - 1, true, false);
                    }
                }
            });
            bottomBar.addView(btnPrev, new LinearLayout.LayoutParams(ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT));

            bottomBar.addView(new View(context), new LinearLayout.LayoutParams(0, 0, 1.0f));

            btnNext = new TextView(context);
            btnNext.setText(isRussian() ? "\u0414\u0430\u043b\u0435\u0435 \u2192" : "Next \u2192");
            btnNext.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 15);
            btnNext.setTypeface(Typeface.DEFAULT_BOLD);
            btnNext.setTextColor(Color.WHITE);
            btnNext.setGravity(Gravity.CENTER);
            btnNext.setBackground(createPillDrawable(0xFF8B5CF6, AndroidUtilities.dp(14)));
            btnNext.setPadding(AndroidUtilities.dp(24), AndroidUtilities.dp(12), AndroidUtilities.dp(24), AndroidUtilities.dp(12));
            btnNext.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    if (currentCard < TOTAL_CARDS - 1) {
                        showCard(currentCard + 1, true, true);
                    } else {
                        finishFragment();
                    }
                }
            });
            bottomBar.addView(btnNext, new LinearLayout.LayoutParams(ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT));

            content.addView(bottomBar, LayoutHelper.createLinear(-1, -2));

            showCard(0, false, true);

            return fragmentView;
        }

        private void showCard(final int index, boolean animate, final boolean forward) {
            if (cardContainer == null || getContext() == null) return;
            currentCard = index;

            for (int i = 0; i < segmentBars.size(); i++) {
                View bar = segmentBars.get(i);
                if (i < index) {
                    bar.setBackground(createPillDrawable(Color.WHITE, AndroidUtilities.dp(2)));
                } else if (i == index) {
                    bar.setBackground(createPillDrawable(0xFFFBBF24, AndroidUtilities.dp(2)));
                } else {
                    bar.setBackground(createPillDrawable(0x33FFFFFF, AndroidUtilities.dp(2)));
                }
            }

            btnPrev.setVisibility(index > 0 ? View.VISIBLE : View.INVISIBLE);
            boolean isRu = isRussian();
            if (index == TOTAL_CARDS - 1) {
                btnNext.setText(isRu ? "\u0413\u043e\u0442\u043e\u0432\u043e \u2713" : "Done \u2713");
                btnNext.setBackground(createPillDrawable(0xFF10B981, AndroidUtilities.dp(14)));
            } else {
                btnNext.setText(isRu ? "\u0414\u0430\u043b\u0435\u0435 \u2192" : "Next \u2192");
                btnNext.setBackground(createPillDrawable(0xFF8B5CF6, AndroidUtilities.dp(14)));
            }

            final View nextCardView = createCardView(index, getContext());
            if (nextCardView == null) return;

            if (!animate || cardContainer.getChildCount() == 0) {
                cardContainer.removeAllViews();
                cardContainer.addView(nextCardView, LayoutHelper.createFrame(-1, -1));
                return;
            }

            final View oldCardView = cardContainer.getChildAt(0);
            cardContainer.addView(nextCardView, LayoutHelper.createFrame(-1, -1));

            float shift = AndroidUtilities.dp(120);
            nextCardView.setAlpha(0f);
            nextCardView.setTranslationX(forward ? shift : -shift);

            oldCardView.animate()
                .alpha(0f)
                .translationX(forward ? -shift : shift)
                .setDuration(220)
                .withEndAction(new Runnable() {
                    @Override
                    public void run() {
                        cardContainer.removeView(oldCardView);
                    }
                })
                .start();

            nextCardView.animate()
                .alpha(1f)
                .translationX(0f)
                .setDuration(260)
                .start();
        }

        private View createCardView(int index, Context context) {
            boolean isRu = isRussian();
            ScrollView sv = new ScrollView(context);
            sv.setFillViewport(true);

            LinearLayout root = new LinearLayout(context);
            root.setOrientation(LinearLayout.VERTICAL);
            root.setGravity(Gravity.CENTER);
            root.setPadding(AndroidUtilities.dp(24), AndroidUtilities.dp(20), AndroidUtilities.dp(24), AndroidUtilities.dp(20));
            sv.addView(root, LayoutHelper.createFrame(-1, -1));

            LinearLayout box = new LinearLayout(context);
            box.setOrientation(LinearLayout.VERTICAL);
            box.setGravity(Gravity.CENTER);
            box.setPadding(AndroidUtilities.dp(24), AndroidUtilities.dp(32), AndroidUtilities.dp(24), AndroidUtilities.dp(32));

            GradientDrawable gd = new GradientDrawable(GradientDrawable.Orientation.TL_BR, new int[]{0x401E293B, 0x300F172A});
            gd.setCornerRadius(AndroidUtilities.dp(24));
            gd.setStroke(AndroidUtilities.dp(1.5f), 0x33FFFFFF);
            box.setBackground(gd);

            switch (index) {
                case 0: { // Card 1: Intro 1
                    TextView iconTv = new TextView(context);
                    iconTv.setText("\u2728");
                    iconTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 54);
                    box.addView(iconTv);

                    TextView titleTv = new TextView(context);
                    titleTv.setText(String.format(isRu ? "\u0412\u0430\u0448 \u043c\u0443\u0437\u044b\u043a\u0430\u043b\u044c\u043d\u044b\u0439 \u0433\u043e\u0434 %d" : "Your %d in Music", reviewYear));
                    titleTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 24);
                    titleTv.setTypeface(Typeface.DEFAULT_BOLD);
                    titleTv.setTextColor(Color.WHITE);
                    titleTv.setGravity(Gravity.CENTER);
                    titleTv.setPadding(0, AndroidUtilities.dp(16), 0, AndroidUtilities.dp(10));
                    box.addView(titleTv);

                    TextView subTv = new TextView(context);
                    subTv.setText(isRu ? "Max Music Stats \u043f\u043e\u0434\u0433\u043e\u0442\u043e\u0432\u0438\u043b \u0434\u043b\u044f \u0432\u0430\u0441 \u043f\u0435\u0440\u0441\u043e\u043d\u0430\u043b\u044c\u043d\u044b\u0435 \u0438\u0442\u043e\u0433\u0438 \u043f\u0440\u043e\u0448\u0435\u0434\u0448\u0435\u0433\u043e \u0433\u043e\u0434\u0430." : "Max Music Stats prepared your personal past year in review.");
                    subTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 15);
                    subTv.setTextColor(0xEEFFFFFF);
                    subTv.setGravity(Gravity.CENTER);
                    subTv.setPadding(0, 0, 0, AndroidUtilities.dp(12));
                    box.addView(subTv);

                    TextView bodyTv = new TextView(context);
                    bodyTv.setText(isRu ? "\u0414\u0430\u0432\u0430\u0439\u0442\u0435 \u0432\u0441\u043f\u043e\u043c\u043d\u0438\u043c, \u043a\u0430\u043a\u0438\u0435 \u043c\u0435\u043b\u043e\u0434\u0438\u0438 \u0441\u043e\u043f\u0440\u043e\u0432\u043e\u0436\u0434\u0430\u043b\u0438 \u0432\u0430\u0441 \u0432 \u0434\u043e\u0440\u043e\u0433\u0435, \u0437\u0430 \u0440\u0430\u0431\u043e\u0442\u043e\u0439 \u0438 \u0432 \u0441\u0430\u043c\u044b\u0435 \u044f\u0440\u043a\u0438\u0435 \u043c\u043e\u043c\u0435\u043d\u0442\u044b!" : "Let's remember which melodies accompanied you on the road, while working, and through the brightest days!");
                    bodyTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13);
                    bodyTv.setTextColor(0x99FFFFFF);
                    bodyTv.setGravity(Gravity.CENTER);
                    box.addView(bodyTv);
                    break;
                }
                case 1: { // Card 2: Intro 2
                    TextView iconTv = new TextView(context);
                    iconTv.setText("\ud83c\udfa7");
                    iconTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 54);
                    box.addView(iconTv);

                    TextView titleTv = new TextView(context);
                    titleTv.setText(isRu ? "\u041f\u043e\u0434\u0433\u043e\u0442\u043e\u0432\u044c\u0442\u0435\u0441\u044c!" : "Get Ready!");
                    titleTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 24);
                    titleTv.setTypeface(Typeface.DEFAULT_BOLD);
                    titleTv.setTextColor(Color.WHITE);
                    titleTv.setGravity(Gravity.CENTER);
                    titleTv.setPadding(0, AndroidUtilities.dp(16), 0, AndroidUtilities.dp(10));
                    box.addView(titleTv);

                    TextView subTv = new TextView(context);
                    subTv.setText(isRu ? "\u0421\u0435\u0439\u0447\u0430\u0441 \u0431\u0443\u0434\u0435\u0442 \u043d\u0435\u0432\u0435\u0440\u043e\u044f\u0442\u043d\u043e \u0438\u043d\u0442\u0435\u0440\u0435\u0441\u043d\u043e." : "It's going to be an unforgettable journey.");
                    subTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 16);
                    subTv.setTypeface(Typeface.DEFAULT_BOLD);
                    subTv.setTextColor(0xFF8B5CF6);
                    subTv.setGravity(Gravity.CENTER);
                    subTv.setPadding(0, 0, 0, AndroidUtilities.dp(14));
                    box.addView(subTv);

                    TextView bodyTv = new TextView(context);
                    bodyTv.setText(isRu ? "\u041c\u044b \u0431\u0435\u0440\u0435\u0436\u043d\u043e \u043f\u043e\u0434\u0441\u0447\u0438\u0442\u0430\u043b\u0438 \u043a\u0430\u0436\u0434\u0443\u044e \u0441\u0435\u043a\u0443\u043d\u0434\u0443, \u043a\u0430\u0436\u0434\u0443\u044e \u043f\u0435\u0441\u043d\u044e \u0438 \u043a\u0430\u0436\u0434\u043e\u0433\u043e \u0438\u0441\u043f\u043e\u043b\u043d\u0438\u0442\u0435\u043b\u044f. \u041f\u043e\u0435\u0445\u0430\u043b\u0438!" : "We carefully counted every second, every song, and every artist. Let's dive in!");
                    bodyTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13);
                    bodyTv.setTextColor(0x99FFFFFF);
                    bodyTv.setGravity(Gravity.CENTER);
                    box.addView(bodyTv);
                    break;
                }
                case 2: { // Card 3: Time
                    TextView iconTv = new TextView(context);
                    iconTv.setText("\u23f1\ufe0f");
                    iconTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 46);
                    box.addView(iconTv);

                    TextView titleTv = new TextView(context);
                    titleTv.setText(isRu ? "\u0412\u044b \u0441\u043b\u0443\u0448\u0430\u043b\u0438 \u043c\u0443\u0437\u044b\u043a\u0443:" : "You listened to music for:");
                    titleTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 15);
                    titleTv.setTextColor(0xAAFFFFFF);
                    titleTv.setGravity(Gravity.CENTER);
                    titleTv.setPadding(0, AndroidUtilities.dp(14), 0, AndroidUtilities.dp(6));
                    box.addView(titleTv);

                    long totalMins = data != null ? (data.totalSeconds / 60L) : 0L;
                    TextView heroTv = new TextView(context);
                    heroTv.setText(String.format(isRu ? "%d \u043c\u0438\u043d\u0443\u0442!" : "%d minutes!", totalMins));
                    heroTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 32);
                    heroTv.setTypeface(Typeface.DEFAULT_BOLD);
                    heroTv.setTextColor(0xFFFBBF24);
                    heroTv.setGravity(Gravity.CENTER);
                    box.addView(heroTv);

                    String equiv = formatDurationEquiv(data != null ? data.totalSeconds : 0L, isRu);
                    TextView subTv = new TextView(context);
                    subTv.setText(String.format(isRu ? "\u042d\u0442\u043e \u044d\u043a\u0432\u0438\u0432\u0430\u043b\u0435\u043d\u0442\u043d\u043e: %s" : "That equals: %s", equiv));
                    subTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 14);
                    subTv.setTextColor(Color.WHITE);
                    subTv.setGravity(Gravity.CENTER);
                    subTv.setPadding(0, AndroidUtilities.dp(10), 0, AndroidUtilities.dp(18));
                    box.addView(subTv);

                    LinearLayout statBox = new LinearLayout(context);
                    statBox.setOrientation(LinearLayout.VERTICAL);
                    statBox.setBackground(createPillDrawable(0x22FFFFFF, AndroidUtilities.dp(14)));
                    statBox.setPadding(AndroidUtilities.dp(16), AndroidUtilities.dp(12), AndroidUtilities.dp(16), AndroidUtilities.dp(12));

                    TextView daysTv = new TextView(context);
                    daysTv.setText(String.format(isRu ? "\u0410\u043a\u0442\u0438\u0432\u043d\u044b\u0445 \u0434\u043d\u0435\u0439 \u0441 \u043c\u0443\u0437\u044b\u043a\u043e\u0439: %d \u0438\u0437 365" : "Active days with music: %d of 365", data != null ? data.activeDays : 0));
                    daysTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13);
                    daysTv.setTextColor(0xEEFFFFFF);
                    daysTv.setGravity(Gravity.CENTER);
                    statBox.addView(daysTv);
                    box.addView(statBox);
                    break;
                }
                case 3: { // Card 4: Songs Count
                    TextView iconTv = new TextView(context);
                    iconTv.setText("\ud83c\udfb6");
                    iconTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 46);
                    box.addView(iconTv);

                    TextView titleTv = new TextView(context);
                    titleTv.setText(isRu ? "\u0417\u0430 \u0433\u043e\u0434 \u0432\u044b \u043f\u043e\u0441\u043b\u0443\u0448\u0430\u043b\u0438:" : "Over the year you played:");
                    titleTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 15);
                    titleTv.setTextColor(0xAAFFFFFF);
                    titleTv.setGravity(Gravity.CENTER);
                    titleTv.setPadding(0, AndroidUtilities.dp(14), 0, AndroidUtilities.dp(6));
                    box.addView(titleTv);

                    int totalTracks = data != null ? data.totalTracks : 0;
                    TextView heroTv = new TextView(context);
                    heroTv.setText(formatSongsCount(totalTracks, isRu));
                    heroTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 32);
                    heroTv.setTypeface(Typeface.DEFAULT_BOLD);
                    heroTv.setTextColor(0xFF10B981);
                    heroTv.setGravity(Gravity.CENTER);
                    box.addView(heroTv);

                    int avgPerDay = (data != null && data.activeDays > 0) ? (totalTracks / data.activeDays) : totalTracks;
                    TextView subTv = new TextView(context);
                    subTv.setText(String.format(isRu ? "\u0412 \u0441\u0440\u0435\u0434\u043d\u0435\u043c \u043f\u043e %d \u043f\u0435\u0441\u0435\u043d \u0432 \u0430\u043a\u0442\u0438\u0432\u043d\u044b\u0439 \u0434\u0435\u043d\u044c." : "Average of %d songs per active day.", avgPerDay));
                    subTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 14);
                    subTv.setTextColor(Color.WHITE);
                    subTv.setGravity(Gravity.CENTER);
                    subTv.setPadding(0, AndroidUtilities.dp(10), 0, AndroidUtilities.dp(18));
                    box.addView(subTv);

                    if (data != null && !TextUtils.isEmpty(data.peakMonthName) && data.peakMonthTracks > 0) {
                        LinearLayout statBox = new LinearLayout(context);
                        statBox.setOrientation(LinearLayout.VERTICAL);
                        statBox.setBackground(createPillDrawable(0x22FFFFFF, AndroidUtilities.dp(14)));
                        statBox.setPadding(AndroidUtilities.dp(16), AndroidUtilities.dp(12), AndroidUtilities.dp(16), AndroidUtilities.dp(12));

                        TextView peakTv = new TextView(context);
                        peakTv.setText(String.format(isRu ? "\u041f\u0438\u043a\u043e\u0432\u044b\u0439 \u043c\u0435\u0441\u044f\u0446: %s (%d \u043f\u0435\u0441\u0435\u043d)" : "Peak month: %s (%d songs)", data.peakMonthName, data.peakMonthTracks));
                        peakTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13);
                        peakTv.setTextColor(0xEEFFFFFF);
                        peakTv.setGravity(Gravity.CENTER);
                        statBox.addView(peakTv);
                        box.addView(statBox);
                    }
                    break;
                }
                case 4: { // Card 5: Records
                    TextView iconTv = new TextView(context);
                    iconTv.setText("\ud83c\udfc6");
                    iconTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 46);
                    box.addView(iconTv);

                    TextView titleTv = new TextView(context);
                    titleTv.setText(isRu ? "\u0412\u0430\u0448\u0438 \u043b\u0438\u0447\u043d\u044b\u0435 \u0440\u0435\u043a\u043e\u0440\u0434\u044b \u0433\u043e\u0434\u0430" : "Your Personal Records of the Year");
                    titleTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 20);
                    titleTv.setTypeface(Typeface.DEFAULT_BOLD);
                    titleTv.setTextColor(Color.WHITE);
                    titleTv.setGravity(Gravity.CENTER);
                    titleTv.setPadding(0, AndroidUtilities.dp(12), 0, AndroidUtilities.dp(6));
                    box.addView(titleTv);

                    TextView subTv = new TextView(context);
                    subTv.setText(isRu ? "\u0414\u043d\u0438, \u043a\u043e\u0433\u0434\u0430 \u043c\u0443\u0437\u044b\u043a\u0430 \u043d\u0435 \u0437\u0430\u0442\u0438\u0445\u0430\u043b\u0430 \u043d\u0438 \u043d\u0430 \u043c\u0438\u043d\u0443\u0442\u0443:" : "Days when music never stopped:");
                    subTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13);
                    subTv.setTextColor(0xAAFFFFFF);
                    subTv.setGravity(Gravity.CENTER);
                    subTv.setPadding(0, 0, 0, AndroidUtilities.dp(20));
                    box.addView(subTv);

                    LinearLayout recCol = new LinearLayout(context);
                    recCol.setOrientation(LinearLayout.VERTICAL);

                    int maxTrk = data != null && data.recordTracksDay != null ? data.recordTracksDay.tracks : 0;
                    String maxTrkDate = data != null && data.recordTracksDay != null ? formatRecordDate(data.recordTracksDay.date, isRu) : (isRu ? "\u041d\u0435\u0442 \u0434\u0430\u043d\u043d\u044b\u0445" : "No data");
                    long maxSec = data != null && data.recordSecondsDay != null ? data.recordSecondsDay.seconds : 0L;
                    String maxSecDate = data != null && data.recordSecondsDay != null ? formatRecordDate(data.recordSecondsDay.date, isRu) : (isRu ? "\u041d\u0435\u0442 \u0434\u0430\u043d\u043d\u044b\u0445" : "No data");

                    // Tile 1: Tracks record
                    LinearLayout t1 = new LinearLayout(context);
                    t1.setOrientation(LinearLayout.VERTICAL);
                    t1.setBackground(createPillDrawable(0x22FFFFFF, AndroidUtilities.dp(14)));
                    t1.setPadding(AndroidUtilities.dp(16), AndroidUtilities.dp(12), AndroidUtilities.dp(16), AndroidUtilities.dp(12));

                    TextView l1 = new TextView(context);
                    l1.setText(isRu ? "\u0420\u0435\u043a\u043e\u0440\u0434 \u043f\u043e \u043f\u0435\u0441\u043d\u044f\u043c \u0437\u0430 \u0434\u0435\u043d\u044c:" : "Daily songs record:");
                    l1.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 12);
                    l1.setTextColor(0xAAFFFFFF);
                    t1.addView(l1);

                    TextView v1 = new TextView(context);
                    v1.setText(maxTrk > 0 ? (formatSongsCount(maxTrk, isRu) + " (" + maxTrkDate + ")") : (isRu ? "\u041d\u0435\u0442 \u0434\u0430\u043d\u043d\u044b\u0445" : "No data"));
                    v1.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 16);
                    v1.setTypeface(Typeface.DEFAULT_BOLD);
                    v1.setTextColor(0xFF10B981);
                    v1.setPadding(0, AndroidUtilities.dp(4), 0, 0);
                    t1.addView(v1);
                    recCol.addView(t1);

                    // Spacer
                    recCol.addView(new View(context), LayoutHelper.createLinear(-1, 10));

                    // Tile 2: Time record
                    LinearLayout t2 = new LinearLayout(context);
                    t2.setOrientation(LinearLayout.VERTICAL);
                    t2.setBackground(createPillDrawable(0x22FFFFFF, AndroidUtilities.dp(14)));
                    t2.setPadding(AndroidUtilities.dp(16), AndroidUtilities.dp(12), AndroidUtilities.dp(16), AndroidUtilities.dp(12));

                    TextView l2 = new TextView(context);
                    l2.setText(isRu ? "\u0420\u0435\u043a\u043e\u0440\u0434 \u043f\u043e \u0432\u0440\u0435\u043c\u0435\u043d\u0438 \u0437\u0430 \u0434\u0435\u043d\u044c:" : "Daily time record:");
                    l2.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 12);
                    l2.setTextColor(0xAAFFFFFF);
                    t2.addView(l2);

                    TextView v2 = new TextView(context);
                    v2.setText(maxSec > 0 ? (formatDuration(maxSec, isRu) + " (" + maxSecDate + ")") : (isRu ? "\u041d\u0435\u0442 \u0434\u0430\u043d\u043d\u044b\u0445" : "No data"));
                    v2.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 16);
                    v2.setTypeface(Typeface.DEFAULT_BOLD);
                    v2.setTextColor(0xFFFBBF24);
                    v2.setPadding(0, AndroidUtilities.dp(4), 0, 0);
                    t2.addView(v2);
                    recCol.addView(t2);

                    box.addView(recCol, LayoutHelper.createLinear(-1, -2));
                    break;
                }
                case 5: { // Card 6: Top Songs
                    TextView iconTv = new TextView(context);
                    iconTv.setText("\ud83c\udf1f");
                    iconTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 46);
                    box.addView(iconTv);

                    TextView titleTv = new TextView(context);
                    titleTv.setText(isRu ? "\u0413\u043b\u0430\u0432\u043d\u044b\u0435 \u043f\u0435\u0441\u043d\u0438 \u0433\u043e\u0434\u0430" : "Top Tracks of the Year");
                    titleTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 20);
                    titleTv.setTypeface(Typeface.DEFAULT_BOLD);
                    titleTv.setTextColor(Color.WHITE);
                    titleTv.setGravity(Gravity.CENTER);
                    titleTv.setPadding(0, AndroidUtilities.dp(12), 0, AndroidUtilities.dp(4));
                    box.addView(titleTv);

                    TextView subTv = new TextView(context);
                    subTv.setText(isRu ? "\u0422\u0440\u0435\u043a\u0438, \u043a\u043e\u0442\u043e\u0440\u044b\u0435 \u0438\u0433\u0440\u0430\u043b\u0438 \u0447\u0430\u0449\u0435 \u0432\u0441\u0435\u0433\u043e:" : "Tracks that defined your year:");
                    subTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13);
                    subTv.setTextColor(0xAAFFFFFF);
                    subTv.setGravity(Gravity.CENTER);
                    subTv.setPadding(0, 0, 0, AndroidUtilities.dp(16));
                    box.addView(subTv);

                    LinearLayout listCol = new LinearLayout(context);
                    listCol.setOrientation(LinearLayout.VERTICAL);

                    List<SongItem> songs = data != null ? data.topSongs : null;
                    if (songs == null || songs.isEmpty()) {
                        TextView empty = new TextView(context);
                        empty.setText(isRu ? "\u041f\u043e\u043a\u0430 \u043d\u0435\u0442 \u0434\u0430\u043d\u043d\u044b\u0445." : "No tracks listened yet.");
                        empty.setTextColor(0x88FFFFFF);
                        empty.setGravity(Gravity.CENTER);
                        listCol.addView(empty);
                    } else {
                        int limit = Math.min(3, songs.size());
                        for (int i = 0; i < limit; i++) {
                            SongItem s = songs.get(i);
                            LinearLayout row = new LinearLayout(context);
                            row.setOrientation(LinearLayout.HORIZONTAL);
                            row.setGravity(Gravity.CENTER_VERTICAL);
                            row.setBackground(createPillDrawable(0x22FFFFFF, AndroidUtilities.dp(12)));
                            row.setPadding(AndroidUtilities.dp(12), AndroidUtilities.dp(10), AndroidUtilities.dp(12), AndroidUtilities.dp(10));

                            int badgeCol = (i == 0) ? 0xFFFFB800 : (i == 1 ? 0xFFA0A5AD : 0xFFCD7F32);
                            TextView badge = new TextView(context);
                            badge.setText(String.valueOf(i + 1));
                            badge.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 12);
                            badge.setTypeface(Typeface.DEFAULT_BOLD);
                            badge.setTextColor(Color.WHITE);
                            badge.setGravity(Gravity.CENTER);
                            badge.setBackground(createPillDrawable(badgeCol, AndroidUtilities.dp(12)));
                            row.addView(badge, LayoutHelper.createLinear(24, 24, 0, 0, 10, 0));

                            LinearLayout tCol = new LinearLayout(context);
                            tCol.setOrientation(LinearLayout.VERTICAL);

                            TextView sTitle = new TextView(context);
                            sTitle.setText(s.title);
                            sTitle.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 14);
                            sTitle.setTypeface(Typeface.DEFAULT_BOLD);
                            sTitle.setTextColor(Color.WHITE);
                            sTitle.setSingleLine(true);
                            sTitle.setEllipsize(TextUtils.TruncateAt.END);
                            tCol.addView(sTitle);

                            TextView sArt = new TextView(context);
                            sArt.setText(s.artist);
                            sArt.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 12);
                            sArt.setTextColor(0xAAFFFFFF);
                            sArt.setSingleLine(true);
                            sArt.setEllipsize(TextUtils.TruncateAt.END);
                            tCol.addView(sArt);
                            row.addView(tCol, new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1.0f));

                            TextView count = new TextView(context);
                            count.setText(MusicStatsActivity.formatSongSub(s, isRu));
                            count.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 12);
                            count.setTypeface(Typeface.DEFAULT_BOLD);
                            count.setTextColor(0xFFFBBF24);
                            row.addView(count);

                            listCol.addView(row);
                            if (i < limit - 1) {
                                listCol.addView(new View(context), LayoutHelper.createLinear(-1, 8));
                            }
                        }
                    }
                    box.addView(listCol, LayoutHelper.createLinear(-1, -2));
                    break;
                }
                case 6: { // Card 7: Top Artists
                    TextView iconTv = new TextView(context);
                    iconTv.setText("\ud83d\udc51");
                    iconTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 46);
                    box.addView(iconTv);

                    TextView titleTv = new TextView(context);
                    titleTv.setText(isRu ? "\u0413\u043b\u0430\u0432\u043d\u044b\u0435 \u0438\u0441\u043f\u043e\u043b\u043d\u0438\u0442\u0435\u043b\u0438 \u0433\u043e\u0434\u0430" : "Top Artists of the Year");
                    titleTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 20);
                    titleTv.setTypeface(Typeface.DEFAULT_BOLD);
                    titleTv.setTextColor(Color.WHITE);
                    titleTv.setGravity(Gravity.CENTER);
                    titleTv.setPadding(0, AndroidUtilities.dp(12), 0, AndroidUtilities.dp(4));
                    box.addView(titleTv);

                    TextView subTv = new TextView(context);
                    subTv.setText(isRu ? "\u0418\u0441\u043f\u043e\u043b\u043d\u0438\u0442\u0435\u043b\u0438, \u0447\u044c\u0438 \u0433\u043e\u043b\u043e\u0441\u0430 \u0437\u0432\u0443\u0447\u0430\u043b\u0438 \u0447\u0430\u0449\u0435 \u0432\u0441\u0435\u0433\u043e:" : "Artists you connected with the most:");
                    subTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13);
                    subTv.setTextColor(0xAAFFFFFF);
                    subTv.setGravity(Gravity.CENTER);
                    subTv.setPadding(0, 0, 0, AndroidUtilities.dp(16));
                    box.addView(subTv);

                    LinearLayout listCol = new LinearLayout(context);
                    listCol.setOrientation(LinearLayout.VERTICAL);

                    List<ArtistItem> artists = data != null ? data.topArtists : null;
                    if (artists == null || artists.isEmpty()) {
                        TextView empty = new TextView(context);
                        empty.setText(isRu ? "\u041f\u043e\u043a\u0430 \u043d\u0435\u0442 \u0434\u0430\u043d\u043d\u044b\u0445." : "No artists listened yet.");
                        empty.setTextColor(0x88FFFFFF);
                        empty.setGravity(Gravity.CENTER);
                        listCol.addView(empty);
                    } else {
                        int limit = Math.min(3, artists.size());
                        for (int i = 0; i < limit; i++) {
                            ArtistItem a = artists.get(i);
                            LinearLayout row = new LinearLayout(context);
                            row.setOrientation(LinearLayout.HORIZONTAL);
                            row.setGravity(Gravity.CENTER_VERTICAL);
                            row.setBackground(createPillDrawable(0x22FFFFFF, AndroidUtilities.dp(12)));
                            row.setPadding(AndroidUtilities.dp(12), AndroidUtilities.dp(10), AndroidUtilities.dp(12), AndroidUtilities.dp(10));

                            int badgeCol = (i == 0) ? 0xFFFFB800 : (i == 1 ? 0xFFA0A5AD : 0xFFCD7F32);
                            TextView badge = new TextView(context);
                            badge.setText(String.valueOf(i + 1));
                            badge.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 12);
                            badge.setTypeface(Typeface.DEFAULT_BOLD);
                            badge.setTextColor(Color.WHITE);
                            badge.setGravity(Gravity.CENTER);
                            badge.setBackground(createPillDrawable(badgeCol, AndroidUtilities.dp(12)));
                            row.addView(badge, LayoutHelper.createLinear(24, 24, 0, 0, 10, 0));

                            LinearLayout tCol = new LinearLayout(context);
                            tCol.setOrientation(LinearLayout.VERTICAL);

                            TextView aName = new TextView(context);
                            aName.setText(a.artist);
                            aName.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 14);
                            aName.setTypeface(Typeface.DEFAULT_BOLD);
                            aName.setTextColor(Color.WHITE);
                            aName.setSingleLine(true);
                            aName.setEllipsize(TextUtils.TruncateAt.END);
                            tCol.addView(aName);

                            TextView aSub = new TextView(context);
                            aSub.setText(MusicStatsActivity.formatArtistSub(a, isRu));
                            aSub.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 12);
                            aSub.setTextColor(0xAAFFFFFF);
                            tCol.addView(aSub);
                            row.addView(tCol, new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1.0f));

                            TextView time = new TextView(context);
                            time.setText(formatDuration(a.totalSeconds, isRu));
                            time.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13);
                            time.setTypeface(Typeface.DEFAULT_BOLD);
                            time.setTextColor(0xFF8B5CF6);
                            row.addView(time);

                            listCol.addView(row);
                            if (i < limit - 1) {
                                listCol.addView(new View(context), LayoutHelper.createLinear(-1, 8));
                            }
                        }
                    }
                    box.addView(listCol, LayoutHelper.createLinear(-1, -2));
                    break;
                }
                case 7: { // Card 8: Outro
                    TextView iconTv = new TextView(context);
                    iconTv.setText("\ud83c\udf89");
                    iconTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 54);
                    box.addView(iconTv);

                    TextView titleTv = new TextView(context);
                    titleTv.setText(isRu ? "\u041c\u0443\u0437\u044b\u043a\u0430 \u043f\u0440\u043e\u0434\u043e\u043b\u0436\u0430\u0435\u0442\u0441\u044f!" : "The Music Goes On!");
                    titleTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 24);
                    titleTv.setTypeface(Typeface.DEFAULT_BOLD);
                    titleTv.setTextColor(Color.WHITE);
                    titleTv.setGravity(Gravity.CENTER);
                    titleTv.setPadding(0, AndroidUtilities.dp(16), 0, AndroidUtilities.dp(10));
                    box.addView(titleTv);

                    TextView subTv = new TextView(context);
                    subTv.setText(isRu ? "\u0421\u043f\u0430\u0441\u0438\u0431\u043e, \u0447\u0442\u043e \u043f\u0440\u043e\u0432\u0435\u043b\u0438 \u044d\u0442\u043e\u0442 \u043c\u0443\u0437\u044b\u043a\u0430\u043b\u044c\u043d\u044b\u0439 \u0433\u043e\u0434 \u0441 \u043d\u0430\u043c\u0438! \u0414\u0435\u043b\u0438\u0442\u0435\u0441\u044c \u0441\u0432\u043e\u0438\u043c\u0438 \u0443\u0441\u043f\u0435\u0445\u0430\u043c\u0438 \u0441 \u0434\u0440\u0443\u0437\u044c\u044f\u043c\u0438." : "Thank you for sharing your year in music with us! Share your stats with friends.");
                    subTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 14);
                    subTv.setTextColor(0xEEFFFFFF);
                    subTv.setGravity(Gravity.CENTER);
                    subTv.setPadding(0, 0, 0, AndroidUtilities.dp(20));
                    box.addView(subTv);

                    TextView btnShare = new TextView(context);
                    btnShare.setText(isRu ? "\u041f\u043e\u0434\u0435\u043b\u0438\u0442\u044c\u0441\u044f \u0438\u0442\u043e\u0433\u0430\u043c\u0438" : "Share Your Year Review");
                    btnShare.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 15);
                    btnShare.setTypeface(Typeface.DEFAULT_BOLD);
                    btnShare.setTextColor(Color.WHITE);
                    btnShare.setGravity(Gravity.CENTER);
                    btnShare.setBackground(createPillDrawable(0xFF8B5CF6, AndroidUtilities.dp(14)));
                    btnShare.setPadding(AndroidUtilities.dp(20), AndroidUtilities.dp(12), AndroidUtilities.dp(20), AndroidUtilities.dp(12));
                    btnShare.setOnClickListener(new View.OnClickListener() {
                        @Override
                        public void onClick(View v) {
                            presentFragment(new YearReviewShareActivity(reviewYear, data));
                        }
                    });
                    box.addView(btnShare, LayoutHelper.createLinear(-1, -2));
                    break;
                }
            }

            root.addView(box, LayoutHelper.createLinear(-1, -2));
            return sv;
        }
    }


    // =========================================================================
    // YearReviewShareActivity: Custom Collage Builder for Year in Review
    // =========================================================================
    public static class YearReviewShareActivity extends BaseFragment {
        private final int reviewYear;
        private final StatsStore.YearReviewData data;

        private boolean showTotalTime = true;
        private boolean showTotalTracks = true;
        private boolean showTopSongs = true;
        private boolean showTopArtists = true;
        private boolean showRecordDay = true;
        private boolean showStreak = true;

        private android.widget.ImageView previewImageView;
        private Bitmap currentCollageBmp;

        private TextCheckCell chipTime;
        private TextCheckCell chipTracks;
        private TextCheckCell chipSongs;
        private TextCheckCell chipArtists;
        private TextCheckCell chipRecord;
        private TextCheckCell chipStreak;

        public YearReviewShareActivity(int reviewYear, StatsStore.YearReviewData data) {
            this.reviewYear = reviewYear;
            this.data = data != null ? data : new StatsStore.YearReviewData();
        }

        @Override
        public View createView(final Context context) {
            if (actionBar == null) {
                actionBar = createActionBar(context);
            }
            actionBar.setBackButtonDrawable(new BackDrawable(false));
            actionBar.setTitle(isRussian() ? "Поделиться итогами" : "Share Year Review");
            M3Palette pal = M3Palette.resolve(context);
            styleActionBarM3(actionBar, context);
            actionBar.setActionBarMenuOnItemClick(new ActionBar.ActionBarMenuOnItemClick() {
                @Override
                public void onItemClick(int id) {
                    if (id == -1) {
                        finishFragment();
                    }
                }
            });

            final boolean isRu = isRussian();
            ScrollView sv = new ScrollView(context);
            sv.setFillViewport(true);
            sv.setClipToPadding(false);
            sv.setVerticalScrollBarEnabled(false);
            sv.setBackgroundColor(MusicStatsActivity.getTabBgColor());

            LinearLayout root = new LinearLayout(context);
            root.setOrientation(LinearLayout.VERTICAL);
            root.setClipToPadding(false);
            root.setPadding(
                AndroidUtilities.dp(16),
                AndroidUtilities.dp(12),
                AndroidUtilities.dp(16),
                AndroidUtilities.dp(28) + getBottomNavInset()
            );
            sv.addView(root, LayoutHelper.createFrame(MP, WC));

            // 1. Live Preview + Action Buttons
            LinearLayout previewSection = MusicStatsActivity.createSectionContainer(context);
            previewSection.setPadding(AndroidUtilities.dp(16), AndroidUtilities.dp(14), AndroidUtilities.dp(16), AndroidUtilities.dp(16));
            previewImageView = new android.widget.ImageView(context);
            previewImageView.setScaleType(android.widget.ImageView.ScaleType.FIT_CENTER);
            previewImageView.setAdjustViewBounds(true);
            previewSection.addView(previewImageView, LayoutHelper.createLinear(MP, AndroidUtilities.dp(360), 0, 0, 0, 14));

            LinearLayout actionsRow = new LinearLayout(context);
            actionsRow.setOrientation(LinearLayout.HORIZONTAL);

            TextView btnSave = new TextView(context);
            btnSave.setText(isRu ? "В галерею" : "To Gallery");
            btnSave.setAllCaps(false);
            btnSave.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 14);
            btnSave.setTypeface(AndroidUtilities.bold());
            btnSave.setGravity(Gravity.CENTER);
            int saveRipple = (pal.onSecondaryContainer & 0x00FFFFFF) | 0x22000000;
            btnSave.setBackground(createM3Ripple(pal.secondaryContainer, saveRipple, 999, 999, 0));
            btnSave.setTextColor(pal.onSecondaryContainer);
            btnSave.setPadding(0, AndroidUtilities.dp(13), 0, AndroidUtilities.dp(13));
            btnSave.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    v.performHapticFeedback(HapticFeedbackConstants.KEYBOARD_TAP);
                    saveCollage(context);
                }
            });

            TextView btnShare = new TextView(context);
            btnShare.setText(isRu ? "Поделиться" : "Share");
            btnShare.setAllCaps(false);
            btnShare.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 14);
            btnShare.setTypeface(AndroidUtilities.bold());
            btnShare.setGravity(Gravity.CENTER);
            btnShare.setTextColor(pal.onPrimary);
            int shareRipple = (pal.onPrimary & 0x00FFFFFF) | 0x26000000;
            btnShare.setBackground(createM3Ripple(pal.primary, shareRipple, 999, 999, 0));
            btnShare.setPadding(0, AndroidUtilities.dp(13), 0, AndroidUtilities.dp(13));
            btnShare.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    v.performHapticFeedback(HapticFeedbackConstants.KEYBOARD_TAP);
                    shareCollage(context);
                }
            });

            actionsRow.addView(btnSave, new LinearLayout.LayoutParams(0, WC, 1.0f));
            actionsRow.addView(new View(context), LayoutHelper.createLinear(10, MP));
            actionsRow.addView(btnShare, new LinearLayout.LayoutParams(0, WC, 1.0f));
            previewSection.addView(actionsRow, LayoutHelper.createLinear(MP, WC));
            MusicStatsActivity.addSection(context, root, previewSection);

            // 2. Collage Content Toggles with Colorful Icons
            LinearLayout togglesSection = MusicStatsActivity.createSectionContainer(context);
            togglesSection.addView(MusicStatsActivity.createHeaderCell(context, isRu ? "Данные для коллажа" : "Content for collage"), LayoutHelper.createLinear(MP, WC));

            chipTime = new TextCheckCell(context);
            chipTime.setBackground(Theme.getSelectorDrawable(false));
            int cIcon = getResDrawable("menu_premium_clock", "msg_stories_timer");
            if (cIcon != 0) chipTime.setColorfullIcon(0xFFF59E0B, cIcon);
            chipTime.setTextAndCheck(isRu ? "Время музыки" : "Listening Time", showTotalTime, true);
            chipTime.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    showTotalTime = !showTotalTime;
                    updateChipsAndPreview();
                }
            });
            togglesSection.addView(chipTime, LayoutHelper.createLinear(MP, WC));

            chipTracks = new TextCheckCell(context);
            chipTracks.setBackground(Theme.getSelectorDrawable(false));
            int mIcon = getResDrawable("msg_filled_data_music", "filled_widget_music");
            if (mIcon != 0) chipTracks.setColorfullIcon(0xFF3B82F6, mIcon);
            chipTracks.setTextAndCheck(isRu ? "Песен сыграно" : "Tracks Played", showTotalTracks, true);
            chipTracks.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    showTotalTracks = !showTotalTracks;
                    updateChipsAndPreview();
                }
            });
            togglesSection.addView(chipTracks, LayoutHelper.createLinear(MP, WC));

            chipSongs = new TextCheckCell(context);
            chipSongs.setBackground(Theme.getSelectorDrawable(false));
            int sIcon = getResDrawable("ic_rating_star_filled", "filled_star_plus");
            if (sIcon != 0) chipSongs.setColorfullIcon(0xFF8B5CF6, sIcon);
            chipSongs.setTextAndCheck(isRu ? "Топ-3 песни" : "Top 3 Songs", showTopSongs, true);
            chipSongs.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    showTopSongs = !showTopSongs;
                    updateChipsAndPreview();
                }
            });
            togglesSection.addView(chipSongs, LayoutHelper.createLinear(MP, WC));

            chipArtists = new TextCheckCell(context);
            chipArtists.setBackground(Theme.getSelectorDrawable(false));
            int aIcon = getResDrawable("msg_premium_avatar", "filled_username");
            if (aIcon != 0) chipArtists.setColorfullIcon(0xFFEC4899, aIcon);
            chipArtists.setTextAndCheck(isRu ? "Топ-3 исполнителя" : "Top 3 Artists", showTopArtists, true);
            chipArtists.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    showTopArtists = !showTopArtists;
                    updateChipsAndPreview();
                }
            });
            togglesSection.addView(chipArtists, LayoutHelper.createLinear(MP, WC));

            chipRecord = new TextCheckCell(context);
            chipRecord.setBackground(Theme.getSelectorDrawable(false));
            int rIcon = getResDrawable("msg_calendar2", "msg_calendar");
            if (rIcon != 0) chipRecord.setColorfullIcon(0xFF10B981, rIcon);
            chipRecord.setTextAndCheck(isRu ? "Рекордный день" : "Record Day", showRecordDay, true);
            chipRecord.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    showRecordDay = !showRecordDay;
                    updateChipsAndPreview();
                }
            });
            togglesSection.addView(chipRecord, LayoutHelper.createLinear(MP, WC));

            chipStreak = new TextCheckCell(context);
            chipStreak.setBackground(Theme.getSelectorDrawable(false));
            int fIcon = getResDrawable("filled_fire", "msg_mini_fireon");
            if (fIcon != 0) chipStreak.setColorfullIcon(0xFFF97316, fIcon);
            chipStreak.setTextAndCheck(isRu ? "Ударный режим" : "Streak", showStreak, false);
            chipStreak.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    showStreak = !showStreak;
                    updateChipsAndPreview();
                }
            });
            togglesSection.addView(chipStreak, LayoutHelper.createLinear(MP, WC));

            root.addView(togglesSection, LayoutHelper.createLinear(MP, WC));
            root.addView(MusicStatsActivity.createFooterCell(context, isRu
                ? "Включайте или скрывайте блоки итоговой картинки"
                : "Toggle items to include in the collage"), LayoutHelper.createLinear(MP, WC));

            updateChipsAndPreview();
            return sv;
        }

        private void updateChipsAndPreview() {
            if (chipTime != null) chipTime.setChecked(showTotalTime);
            if (chipTracks != null) chipTracks.setChecked(showTotalTracks);
            if (chipSongs != null) chipSongs.setChecked(showTopSongs);
            if (chipArtists != null) chipArtists.setChecked(showTopArtists);
            if (chipRecord != null) chipRecord.setChecked(showRecordDay);
            if (chipStreak != null) chipStreak.setChecked(showStreak);

            currentCollageBmp = renderCollage();
            if (previewImageView != null) {
                previewImageView.setImageBitmap(currentCollageBmp);
            }
        }

        private Bitmap renderCollage() {
            int width = 1080;
            int height = 1920;
            Bitmap bmp = Bitmap.createBitmap(width, height, Bitmap.Config.ARGB_8888);
            Canvas canvas = new Canvas(bmp);

            boolean isRu = isRussian();

            // Background: Deep vibrant festival gradient
            LinearGradient bgGrad = new LinearGradient(
                0, 0, width, height,
                new int[]{0xFF3B0764, 0xFF701A75, 0xFF831843, 0xFF0F172A},
                new float[]{0f, 0.35f, 0.7f, 1f}, Shader.TileMode.CLAMP
            );
            Paint bgPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            bgPaint.setShader(bgGrad);
            canvas.drawRect(0, 0, width, height, bgPaint);

            // Glowing festive aura circles
            Paint aura = new Paint(Paint.ANTI_ALIAS_FLAG);
            aura.setColor(0x18FFFFFF);
            canvas.drawCircle(200, 260, 220, aura);
            canvas.drawCircle(880, 1500, 260, aura);

            // Header Badge
            Paint pillBg = new Paint(Paint.ANTI_ALIAS_FLAG);
            pillBg.setColor(0x33FFFFFF);
            RectF pillRect = new RectF(70, 90, 440, 148);
            canvas.drawRoundRect(pillRect, 29, 29, pillBg);

            Paint badgePaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            badgePaint.setTextSize(26);
            badgePaint.setTypeface(Typeface.DEFAULT_BOLD);
            badgePaint.setColor(Color.WHITE);
            badgePaint.setTextAlign(Paint.Align.CENTER);
            canvas.drawText((isRu ? "🎉 ИТОГИ ГОДА " : "🎉 YEAR IN REVIEW ") + reviewYear, pillRect.centerX(), 128, badgePaint);

            // Brand top right
            Paint brandPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            brandPaint.setTextSize(26);
            brandPaint.setColor(0xB3FFFFFF);
            brandPaint.setTextAlign(Paint.Align.RIGHT);
            canvas.drawText("@MaxExteraPlugins", width - 70, 128, brandPaint);

            // Main Title
            Paint titlePaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            titlePaint.setTextSize(54);
            titlePaint.setTypeface(Typeface.DEFAULT_BOLD);
            titlePaint.setColor(Color.WHITE);
            canvas.drawText(isRu ? "Музыкальная история" : "Musical Story", 70, 225, titlePaint);

            // Subtitle
            Paint subPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            subPaint.setTextSize(26);
            subPaint.setColor(0xCCFFFFFF);
            canvas.drawText(isRu ? "Персональные итоги прослушивания в Telegram" : "Personal listening review in Telegram", 70, 275, subPaint);

            // Profile info
            Bitmap av = ShareStatsActivity.sCustomAvatar != null ? ShareStatsActivity.sCustomAvatar : ShareStatsActivity.getDefaultAvatar();
            String un = ShareStatsActivity.sCustomUsername != null ? ShareStatsActivity.sCustomUsername : ShareStatsActivity.getDefaultUsername();
            if (av != null) {
                Paint avPaint = new Paint(Paint.ANTI_ALIAS_FLAG | Paint.FILTER_BITMAP_FLAG);
                BitmapShader shader = new BitmapShader(av, Shader.TileMode.CLAMP, Shader.TileMode.CLAMP);
                Matrix matrix = new Matrix();
                float scale = 64f / Math.min(av.getWidth(), av.getHeight());
                matrix.setScale(scale, scale);
                matrix.postTranslate(70, 315);
                shader.setLocalMatrix(matrix);
                avPaint.setShader(shader);
                canvas.drawCircle(70 + 32, 315 + 32, 32, avPaint);

                Paint avBorder = new Paint(Paint.ANTI_ALIAS_FLAG);
                avBorder.setStyle(Paint.Style.STROKE);
                avBorder.setStrokeWidth(2f);
                avBorder.setColor(0x80FFFFFF);
                canvas.drawCircle(70 + 32, 315 + 32, 32, avBorder);
            }

            Paint userPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            userPaint.setTextSize(28);
            userPaint.setTypeface(Typeface.DEFAULT_BOLD);
            userPaint.setColor(Color.WHITE);
            float uLeft = (av != null) ? 148 : 70;
            canvas.drawText(truncateText(un != null ? un : "Music Lover", userPaint, 500), uLeft, 345, userPaint);

            Paint userSub = new Paint(Paint.ANTI_ALIAS_FLAG);
            userSub.setTextSize(20);
            userSub.setColor(0x99FFFFFF);
            canvas.drawText(isRu ? "Меломан года" : "Music Listener of the Year", uLeft, 375, userSub);

            // Content Grid Tiles
            float curY = 425;
            float cardLeft = 70;
            float cardRight = width - 70;

            Paint tileBg = new Paint(Paint.ANTI_ALIAS_FLAG);
            tileBg.setColor(0x28000000);

            Paint tileBorder = new Paint(Paint.ANTI_ALIAS_FLAG);
            tileBorder.setStyle(Paint.Style.STROKE);
            tileBorder.setStrokeWidth(2f);
            tileBorder.setColor(0x33FFFFFF);

            // Tile 1: Hero Stats (Time & Tracks)
            if (showTotalTime || showTotalTracks) {
                float tileH = 190;
                RectF r = new RectF(cardLeft, curY, cardRight, curY + tileH);
                canvas.drawRoundRect(r, 28, 28, tileBg);
                canvas.drawRoundRect(r, 28, 28, tileBorder);

                if (showTotalTime && showTotalTracks) {
                    float midX = (cardLeft + cardRight) / 2.0f;
                    // Left: Time
                    drawHeroStat(canvas, cardLeft + 30, curY, midX - 20, isRu ? "⏱ ВРЕМЯ МУЗЫКИ" : "⏱ LISTENING TIME", formatDurationEquiv(data.totalSeconds, isRu), 0xFFFDE047);
                    // Divider
                    Paint divP = new Paint(Paint.ANTI_ALIAS_FLAG);
                    divP.setColor(0x20FFFFFF);
                    canvas.drawLine(midX, curY + 25, midX, curY + tileH - 25, divP);
                    // Right: Tracks
                    drawHeroStat(canvas, midX + 30, curY, cardRight - 30, isRu ? "🎵 ПЕСЕН СЫГРАНО" : "🎵 TRACKS PLAYED", String.valueOf(data.totalTracks), 0xFF67E8F9);
                } else if (showTotalTime) {
                    drawHeroStat(canvas, cardLeft + 35, curY, cardRight - 35, isRu ? "⏱ ВРЕМЯ МУЗЫКИ" : "⏱ LISTENING TIME", formatDurationEquiv(data.totalSeconds, isRu), 0xFFFDE047);
                } else {
                    drawHeroStat(canvas, cardLeft + 35, curY, cardRight - 35, isRu ? "🎵 ПЕСЕН СЫГРАНО" : "🎵 TRACKS PLAYED", String.valueOf(data.totalTracks), 0xFF67E8F9);
                }
                curY += tileH + 24;
            }

            // Tile 2: Top Songs
            if (showTopSongs && data.topSongs != null && !data.topSongs.isEmpty()) {
                int count = Math.min(3, data.topSongs.size());
                float itemH = 80;
                float tileH = 75 + count * itemH;
                RectF r = new RectF(cardLeft, curY, cardRight, curY + tileH);
                canvas.drawRoundRect(r, 28, 28, tileBg);
                canvas.drawRoundRect(r, 28, 28, tileBorder);

                Paint hP = new Paint(Paint.ANTI_ALIAS_FLAG);
                hP.setTextSize(24);
                hP.setTypeface(Typeface.DEFAULT_BOLD);
                hP.setColor(0xFFFDE047);
                canvas.drawText(isRu ? "🏆 ТОП-3 ПЕСНИ ГОДА" : "🏆 TOP 3 SONGS OF THE YEAR", cardLeft + 32, curY + 45, hP);

                float itemY = curY + 70;
                int[] badgeColors = new int[]{0xFFF59E0B, 0xFF94A3B8, 0xFFB45309};
                for (int i = 0; i < count; i++) {
                    SongItem ss = data.topSongs.get(i);
                    float rowCenterY = itemY + i * itemH + 35;

                    // Number badge
                    Paint bP = new Paint(Paint.ANTI_ALIAS_FLAG);
                    bP.setColor(badgeColors[i]);
                    canvas.drawCircle(cardLeft + 55, rowCenterY, 20, bP);

                    Paint numP = new Paint(Paint.ANTI_ALIAS_FLAG);
                    numP.setTextSize(20);
                    numP.setTypeface(Typeface.DEFAULT_BOLD);
                    numP.setColor(Color.WHITE);
                    numP.setTextAlign(Paint.Align.CENTER);
                    canvas.drawText(String.valueOf(i + 1), cardLeft + 55, rowCenterY + 7, numP);

                    // Title
                    Paint titleP = new Paint(Paint.ANTI_ALIAS_FLAG);
                    titleP.setTextSize(28);
                    titleP.setTypeface(Typeface.DEFAULT_BOLD);
                    titleP.setColor(Color.WHITE);
                    String songTitle = ss.title != null ? ss.title : "";
                    canvas.drawText(truncateText(songTitle, titleP, 600), cardLeft + 90, rowCenterY - 4, titleP);

                    // Artist
                    Paint artP = new Paint(Paint.ANTI_ALIAS_FLAG);
                    artP.setTextSize(20);
                    artP.setColor(0xCCFFFFFF);
                    canvas.drawText(truncateText(ss.artist != null ? ss.artist : "", artP, 600), cardLeft + 90, rowCenterY + 22, artP);

                    // Count / Time
                    Paint playsP = new Paint(Paint.ANTI_ALIAS_FLAG);
                    playsP.setTextSize(22);
                    playsP.setTypeface(Typeface.DEFAULT_BOLD);
                    playsP.setColor(0xFFC084FC);
                    playsP.setTextAlign(Paint.Align.RIGHT);
                    canvas.drawText(ss.playCount + (isRu ? " раз" : " plays"), cardRight - 32, rowCenterY + 8, playsP);
                }
                curY += tileH + 24;
            }

            // Tile 3: Top Artists
            if (showTopArtists && data.topArtists != null && !data.topArtists.isEmpty()) {
                int count = Math.min(3, data.topArtists.size());
                float itemH = 75;
                float tileH = 75 + count * itemH;
                RectF r = new RectF(cardLeft, curY, cardRight, curY + tileH);
                canvas.drawRoundRect(r, 28, 28, tileBg);
                canvas.drawRoundRect(r, 28, 28, tileBorder);

                Paint hP = new Paint(Paint.ANTI_ALIAS_FLAG);
                hP.setTextSize(24);
                hP.setTypeface(Typeface.DEFAULT_BOLD);
                hP.setColor(0xFFF472B6);
                canvas.drawText(isRu ? "🎤 ТОП-3 ИСПОЛНИТЕЛЯ" : "🎤 TOP 3 ARTISTS", cardLeft + 32, curY + 45, hP);

                float itemY = curY + 70;
                int[] badgeColors = new int[]{0xFFEC4899, 0xFF94A3B8, 0xFFB45309};
                for (int i = 0; i < count; i++) {
                    ArtistItem as = data.topArtists.get(i);
                    float rowCenterY = itemY + i * itemH + 32;

                    // Number badge
                    Paint bP = new Paint(Paint.ANTI_ALIAS_FLAG);
                    bP.setColor(badgeColors[i]);
                    canvas.drawCircle(cardLeft + 55, rowCenterY, 20, bP);

                    Paint numP = new Paint(Paint.ANTI_ALIAS_FLAG);
                    numP.setTextSize(20);
                    numP.setTypeface(Typeface.DEFAULT_BOLD);
                    numP.setColor(Color.WHITE);
                    numP.setTextAlign(Paint.Align.CENTER);
                    canvas.drawText(String.valueOf(i + 1), cardLeft + 55, rowCenterY + 7, numP);

                    // Artist name
                    Paint nameP = new Paint(Paint.ANTI_ALIAS_FLAG);
                    nameP.setTextSize(28);
                    nameP.setTypeface(Typeface.DEFAULT_BOLD);
                    nameP.setColor(Color.WHITE);
                    canvas.drawText(truncateText(as.artist != null ? as.artist : "", nameP, 600), cardLeft + 90, rowCenterY + 9, nameP);

                    // Time
                    Paint timeP = new Paint(Paint.ANTI_ALIAS_FLAG);
                    timeP.setTextSize(22);
                    timeP.setTypeface(Typeface.DEFAULT_BOLD);
                    timeP.setColor(0xFF67E8F9);
                    timeP.setTextAlign(Paint.Align.RIGHT);
                    canvas.drawText(formatDurationEquiv(as.totalSeconds, isRu), cardRight - 32, rowCenterY + 8, timeP);
                }
                curY += tileH + 24;
            }

            // Tile 4: Record Day & Streak
            if (showRecordDay || showStreak) {
                float tileH = 150;
                RectF r = new RectF(cardLeft, curY, cardRight, curY + tileH);
                canvas.drawRoundRect(r, 28, 28, tileBg);
                canvas.drawRoundRect(r, 28, 28, tileBorder);

                int streak = StatsStore.getInstance().calculateCurrentStreak();
                String recDayStr = (data.recordSecondsDay != null && data.recordSecondsDay.date != null) ? data.recordSecondsDay.date : "-";
                long recSec = (data.recordSecondsDay != null) ? data.recordSecondsDay.seconds : 0L;

                if (showRecordDay && showStreak) {
                    float midX = (cardLeft + cardRight) / 2.0f;
                    // Record Day
                    drawMiniStat(canvas, cardLeft + 25, curY, midX - 15, isRu ? "📅 РЕКОРДНЫЙ ДЕНЬ" : "📅 RECORD DAY", recDayStr + "\n" + (recSec > 0 ? formatDurationEquiv(recSec, isRu) : "-"), 0xFF38BDF8);
                    // Divider
                    Paint divP = new Paint(Paint.ANTI_ALIAS_FLAG);
                    divP.setColor(0x20FFFFFF);
                    canvas.drawLine(midX, curY + 20, midX, curY + tileH - 20, divP);
                    // Streak
                    drawMiniStat(canvas, midX + 25, curY, cardRight - 25, isRu ? "🔥 УДАРНЫЙ РЕЖИМ" : "🔥 STREAK", streak + " " + CardDrawer.formatStreakSuffix(streak, isRu), 0xFFF97316);
                } else if (showRecordDay) {
                    drawMiniStat(canvas, cardLeft + 35, curY, cardRight - 35, isRu ? "📅 РЕКОРДНЫЙ ДЕНЬ" : "📅 RECORD DAY", recDayStr + " • " + (recSec > 0 ? formatDurationEquiv(recSec, isRu) : "-"), 0xFF38BDF8);
                } else {
                    drawMiniStat(canvas, cardLeft + 35, curY, cardRight - 35, isRu ? "🔥 УДАРНЫЙ РЕЖИМ" : "🔥 STREAK", streak + " " + CardDrawer.formatStreakSuffix(streak, isRu), 0xFFF97316);
                }
            }

            // Footer Branding
            Paint footPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            footPaint.setTextSize(24);
            footPaint.setColor(0x80FFFFFF);
            footPaint.setTextAlign(Paint.Align.CENTER);
            canvas.drawText("Max Music Stats • @MaxExteraPlugins", width / 2.0f, height - 60, footPaint);

            return bmp;
        }

        private void drawHeroStat(Canvas canvas, float left, float top, float right, String label, String value, int valueColor) {
            Paint lP = new Paint(Paint.ANTI_ALIAS_FLAG);
            lP.setTextSize(20);
            lP.setTypeface(Typeface.DEFAULT_BOLD);
            lP.setColor(0xB3FFFFFF);
            canvas.drawText(label, left, top + 55, lP);

            Paint vP = new Paint(Paint.ANTI_ALIAS_FLAG);
            vP.setTextSize(46);
            vP.setTypeface(Typeface.DEFAULT_BOLD);
            vP.setColor(valueColor);
            canvas.drawText(truncateText(value, vP, right - left), left, top + 130, vP);
        }

        private void drawMiniStat(Canvas canvas, float left, float top, float right, String label, String value, int valueColor) {
            Paint lP = new Paint(Paint.ANTI_ALIAS_FLAG);
            lP.setTextSize(18);
            lP.setTypeface(Typeface.DEFAULT_BOLD);
            lP.setColor(0xB3FFFFFF);
            canvas.drawText(label, left, top + 45, lP);

            Paint vP = new Paint(Paint.ANTI_ALIAS_FLAG);
            vP.setTextSize(28);
            vP.setTypeface(Typeface.DEFAULT_BOLD);
            vP.setColor(valueColor);
            String[] lines = value.split("\\n");
            if (lines.length > 1) {
                canvas.drawText(truncateText(lines[0], vP, right - left), left, top + 85, vP);
                Paint subP = new Paint(Paint.ANTI_ALIAS_FLAG);
                subP.setTextSize(22);
                subP.setColor(0xEEFFFFFF);
                canvas.drawText(truncateText(lines[1], subP, right - left), left, top + 118, subP);
            } else {
                canvas.drawText(truncateText(value, vP, right - left), left, top + 95, vP);
            }
        }

        private void saveCollage(Context context) {
            try {
                if (currentCollageBmp == null) currentCollageBmp = renderCollage();
                boolean ok = saveBitmapToGallery(context, currentCollageBmp, "music_stats_year_" + reviewYear);
                Toast.makeText(context, isRussian() ? (ok ? "Коллаж сохранен в галерею!" : "Не удалось сохранить") : (ok ? "Saved to gallery!" : "Failed to save"), Toast.LENGTH_SHORT).show();
            } catch (Throwable t) {
                FileLog.e(t);
            }
        }

        private void shareCollage(final Context context) {
            try {
                if (currentCollageBmp == null) currentCollageBmp = renderCollage();
                final File tempFile = saveBitmapToTempFile(currentCollageBmp, "year_review_collage");
                if (tempFile == null) return;

                pyOpenChatPicker(new DialogSelectCallback() {
                    @Override
                    public void onDialogSelected(final long dialogId) {
                        AndroidUtilities.runOnUIThread(new Runnable() {
                            @Override
                            public void run() {
                                try {
                                    String caption = isRussian() ? "🎉 Мои музыкальные итоги года! Подсчитано с Max Music Stats" : "🎉 My Music Year in Review! Counted with Max Music Stats";
                                    sendPhotoToDialog(dialogId, tempFile, caption);
                                    Context ctx = LaunchActivity.instance;
                                    if (ctx != null) {
                                        Toast.makeText(ctx, isRussian() ? "Коллаж отправлен в чат!" : "Collage sent to chat!", Toast.LENGTH_SHORT).show();
                                    }
                                } catch (Throwable t) {
                                    FileLog.e(t);
                                }
                            }
                        }, 100);
                    }
                });
            } catch (Throwable t) {
                FileLog.e(t);
            }
        }
    }

    private static Object newTlInstanceCompat(String primary, String fallback) {
        for (String n : new String[]{primary, fallback}) {
            if (n == null) continue;
            try {
                return Class.forName(n).getDeclaredConstructor().newInstance();
            } catch (Throwable ignored) {}
        }
        return null;
    }

    private static Object getFieldCompat(Object o, String name) {
        if (o == null || name == null) return null;
        Class<?> c = o.getClass();
        while (c != null && c != Object.class) {
            try {
                java.lang.reflect.Field f = c.getDeclaredField(name);
                f.setAccessible(true);
                return f.get(o);
            } catch (NoSuchFieldException ignored) {
                c = c.getSuperclass();
            } catch (Throwable ignored) {
                return null;
            }
        }
        return null;
    }

    private static void setFieldCompat(Object o, String name, Object val) {
        if (o == null || name == null) return;
        Class<?> c = o.getClass();
        while (c != null && c != Object.class) {
            try {
                java.lang.reflect.Field f = c.getDeclaredField(name);
                f.setAccessible(true);
                f.set(o, val);
                return;
            } catch (NoSuchFieldException ignored) {
                c = c.getSuperclass();
            } catch (Throwable ignored) {
                return;
            }
        }
    }

    private static MessageObject newMessageObjectCompat(int account, Object msg, boolean generateLayout, boolean checkMediaExists) {
        if (msg == null) return null;
        try {
            for (java.lang.reflect.Constructor<?> c : MessageObject.class.getConstructors()) {
                Class<?>[] pt = c.getParameterTypes();
                if (pt.length == 4 && pt[0] == int.class && pt[1].isInstance(msg)
                        && pt[2] == boolean.class && pt[3] == boolean.class) {
                    return (MessageObject) c.newInstance(Integer.valueOf(account), msg, Boolean.valueOf(generateLayout), Boolean.valueOf(checkMediaExists));
                }
            }
        } catch (Throwable ignored) {}
        return null;
    }

    private static File getPathToAttachCompat(FileLoader fl, Object attach, boolean forceCache) {
        if (fl == null || attach == null) return null;
        try {
            for (Method m : FileLoader.class.getMethods()) {
                if ("getPathToAttach".equals(m.getName())) {
                    Class<?>[] pt = m.getParameterTypes();
                    if (pt.length == 2 && pt[0].isInstance(attach) && pt[1] == boolean.class) {
                        Object res = m.invoke(fl, attach, Boolean.valueOf(forceCache));
                        if (res instanceof File) return (File) res;
                    }
                }
            }
        } catch (Throwable ignored) {}
        return null;
    }
}