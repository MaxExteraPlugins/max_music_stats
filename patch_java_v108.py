with open('code/java.java', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Update version to 1.0.8, code 9
old_v = 'public static final String VERSION = "1.0.7";\n    public static final int VERSION_CODE = 8;'
new_v = 'public static final String VERSION = "1.0.8";\n    public static final int VERSION_CODE = 9;'
assert old_v in content
content = content.replace(old_v, new_v, 1)

# 2. Add imports
old_imp = 'import android.content.Context;'
new_imp = '''import android.app.Activity;
import android.content.Context;
import android.os.Bundle;
import java.lang.reflect.InvocationHandler;
import java.lang.reflect.Proxy;
import org.telegram.ui.ActionBar.AlertDialog;
import org.telegram.ui.ActionBar.BottomSheet;
import org.telegram.ui.DialogsActivity;'''
assert old_imp in content
content = content.replace(old_imp, new_imp, 1)

# 3. Add hookAudioPlayerMenu() in setupHooks()
old_hooks = '''            hookSettingsEntry();
        } catch (Throwable t) {
            FileLog.e(t);
            Log.e(TAG, "Failed to setup MediaController hooks", t);
        }'''

new_hooks = '''            hookSettingsEntry();
            hookAudioPlayerMenu();
        } catch (Throwable t) {
            FileLog.e(t);
            Log.e(TAG, "Failed to setup MediaController hooks", t);
        }'''
assert old_hooks in content
content = content.replace(old_hooks, new_hooks, 1)

# 4. Implement hookAudioPlayerMenu() and getMusicStatsIconRes()
old_hook_settings = '''    private static void hookSettingsEntry() {'''
new_hook_audio_and_settings = '''    public static int getMusicStatsIconRes() {
        int iconRes = 0;
        String[] candNames = new String[]{
            "msg_filled_data_music",
            "filter_note",
            "files_music",
            "search_music_filled",
            "msg_round_play_m"
        };
        try {
            Class<?> rDraw = Class.forName("org.telegram.messenger.R$drawable");
            for (String name : candNames) {
                try {
                    int res = rDraw.getField(name).getInt(null);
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

    private static void hookAudioPlayerMenu() {
        try {
            Class<?> apaClass = Class.forName("org.telegram.ui.Components.AudioPlayerAlert");
            Class<?> itemOptionsClass = Class.forName("org.telegram.ui.Components.ItemOptions");
            Method mBuildSave = apaClass.getDeclaredMethod("buildSaveOptions", itemOptionsClass, MessageObject.class);
            mBuildSave.setAccessible(true);
            XC_MethodHook.Unhook h = XposedBridge.hookMethod(mBuildSave, new XC_MethodHook() { // from class: com.exteraplugins.music_stats.Main.AudioPlayerMenuHook
                @Override
                protected void afterHookedMethod(MethodHookParam param) {
                    try {
                        final Object itemOptions = param.getResult();
                        final MessageObject mo = (MessageObject) param.args[1];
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

    private static void hookSettingsEntry() {'''
assert old_hook_settings in content
content = content.replace(old_hook_settings, new_hook_audio_and_settings, 1)

# 5. In makeSettingsCell(), reuse getMusicStatsIconRes()
old_make_settings_icon = '''            int iconRes = 0;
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
            }'''

new_make_settings_icon = '''            int iconRes = getMusicStatsIconRes();'''
assert old_make_settings_icon in content
content = content.replace(old_make_settings_icon, new_make_settings_icon, 1)

# 6. Add bridge methods: pyImportStats and pyOpenChatPicker, DialogSelectCallback
old_py_reset = '''    public static void pyResetStats() {
        try {
            StatsTracker.getInstance().stopCurrentSession();
            StatsStore.getInstance().reset();
        } catch (Throwable t) {
            FileLog.e(t);
        }
    }'''

new_py_reset = '''    public static void pyResetStats() {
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
                    args.putInt("dialogsType", 3);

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
                                                callback.onDialogSelected(did);
                                            }
                                        }
                                    }
                                }
                                return true;
                            }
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
    }'''

assert old_py_reset in content
content = content.replace(old_py_reset, new_py_reset, 1)

# 7. Add TrackStats model and importFromJson and getTrackStats in StatsStore
old_store_tail = '''        public void reset() {
            synchronized (lock) {
                totalSeconds = 0;
                totalTracks = 0;
                maxDayTracks = 0;
                maxDayTracksDate = "";
                maxDaySeconds = 0;
                maxDaySecondsDate = "";
                daysMap.clear();
                isDirty = true;
            }
            if (context != null) {
                try {
                    File file = new File(context.getFilesDir(), FILE_NAME);
                    if (file.exists()) {
                        file.delete();
                    }
                } catch (Throwable ignored) {}
            }
        }'''

new_store_tail = '''        public boolean importFromJson(String json) {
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
                isDirty = true;
            }
            if (context != null) {
                try {
                    File file = new File(context.getFilesDir(), FILE_NAME);
                    if (file.exists()) {
                        file.delete();
                    }
                } catch (Throwable ignored) {}
            }
        }'''
assert old_store_tail in content
content = content.replace(old_store_tail, new_store_tail, 1)

# 8. Add TrackStats class
old_artist_class = '''    public static class ArtistItem {'''
new_track_stats_and_artist = '''    public static class TrackStats {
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

    public static class ArtistItem {'''
assert old_artist_class in content
content = content.replace(old_artist_class, new_track_stats_and_artist, 1)

# 9. Update formatSongSub to include completion percentage
old_song_sub = '''        private static String formatSongSub(SongItem s, boolean isRu) {
            if (s.playCount > 0) {
                String str = s.playCount + (isRu ? " раз" : "x");
                if (s.listenTimeSec > 0) {
                    str += " • " + formatTrackDuration(s.listenTimeSec);
                }
                return str;
            }
            return formatTrackDuration(s.listenTimeSec);
        }'''

new_song_sub = '''        private static String formatSongSub(SongItem s, boolean isRu) {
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
        }'''
assert old_song_sub in content
content = content.replace(old_song_sub, new_song_sub, 1)

# 10. In MusicStatsActivity: add showAllSongsBtn and showAllArtistsBtn
old_top_card_build = '''            emptyTopSongsTv = new TextView(context);
            emptyTopSongsTv.setText(isRussian() ? "Сегодня вы еще не слушали музыку.\\nВключите любимый трек в Telegram!" : "No music listened today yet.\\nPlay a song in any chat to start tracking!");
            emptyTopSongsTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13);
            emptyTopSongsTv.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteGrayText));
            emptyTopSongsTv.setGravity(Gravity.CENTER);
            emptyTopSongsTv.setPadding(0, AndroidUtilities.dp(14), 0, AndroidUtilities.dp(14));
            card.addView(emptyTopSongsTv);

            topSongsContainer = new LinearLayout(context);
            topSongsContainer.setOrientation(LinearLayout.VERTICAL);
            card.addView(topSongsContainer, LayoutHelper.createLinear(MP, WC));
        }'''

new_top_card_build = '''            emptyTopSongsTv = new TextView(context);
            emptyTopSongsTv.setText(isRussian() ? "Сегодня вы еще не слушали музыку.\\nВключите любимый трек в Telegram!" : "No music listened today yet.\\nPlay a song in any chat to start tracking!");
            emptyTopSongsTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13);
            emptyTopSongsTv.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteGrayText));
            emptyTopSongsTv.setGravity(Gravity.CENTER);
            emptyTopSongsTv.setPadding(0, AndroidUtilities.dp(14), 0, AndroidUtilities.dp(14));
            card.addView(emptyTopSongsTv);

            topSongsContainer = new LinearLayout(context);
            topSongsContainer.setOrientation(LinearLayout.VERTICAL);
            card.addView(topSongsContainer, LayoutHelper.createLinear(MP, WC));

            showAllSongsBtn = new TextView(context);
            showAllSongsBtn.setText(isRussian() ? "Показать все треки за сегодня →" : "Show all tracks today →");
            showAllSongsBtn.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13);
            showAllSongsBtn.setTypeface(Typeface.DEFAULT_BOLD);
            showAllSongsBtn.setTextColor(Theme.getColor(Theme.key_featuredStickers_addButton));
            showAllSongsBtn.setGravity(Gravity.CENTER);
            showAllSongsBtn.setPadding(0, AndroidUtilities.dp(10), 0, AndroidUtilities.dp(4));
            showAllSongsBtn.setBackground(Theme.createSimpleSelectorRoundRectDrawable(AndroidUtilities.dp(8), Color.TRANSPARENT, Theme.getColor(Theme.key_listSelector)));
            showAllSongsBtn.setVisibility(View.GONE);
            showAllSongsBtn.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    presentFragment(new FullTopSongsActivity());
                }
            });
            card.addView(showAllSongsBtn, LayoutHelper.createLinear(MP, WC, 0, 4, 0, 0));
        }'''
assert old_top_card_build in content
content = content.replace(old_top_card_build, new_top_card_build, 1)

old_art_card_build = '''            emptyFavoriteArtistsTv = new TextView(context);
            emptyFavoriteArtistsTv.setText(isRussian() ? "Пока нет данных о любимых исполнителях.\\nСлушайте больше музыки в Telegram!" : "No artist statistics yet.\\nListen to music in Telegram to see your favorites!");
            emptyFavoriteArtistsTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13);
            emptyFavoriteArtistsTv.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteGrayText));
            emptyFavoriteArtistsTv.setGravity(Gravity.CENTER);
            emptyFavoriteArtistsTv.setPadding(0, AndroidUtilities.dp(14), 0, AndroidUtilities.dp(14));
            card.addView(emptyFavoriteArtistsTv);

            favoriteArtistsContainer = new LinearLayout(context);
            favoriteArtistsContainer.setOrientation(LinearLayout.VERTICAL);
            card.addView(favoriteArtistsContainer, LayoutHelper.createLinear(MP, WC));
        }'''

new_art_card_build = '''            emptyFavoriteArtistsTv = new TextView(context);
            emptyFavoriteArtistsTv.setText(isRussian() ? "Пока нет данных о любимых исполнителях.\\nСлушайте больше музыки в Telegram!" : "No artist statistics yet.\\nListen to music in Telegram to see your favorites!");
            emptyFavoriteArtistsTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13);
            emptyFavoriteArtistsTv.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteGrayText));
            emptyFavoriteArtistsTv.setGravity(Gravity.CENTER);
            emptyFavoriteArtistsTv.setPadding(0, AndroidUtilities.dp(14), 0, AndroidUtilities.dp(14));
            card.addView(emptyFavoriteArtistsTv);

            favoriteArtistsContainer = new LinearLayout(context);
            favoriteArtistsContainer.setOrientation(LinearLayout.VERTICAL);
            card.addView(favoriteArtistsContainer, LayoutHelper.createLinear(MP, WC));

            showAllArtistsBtn = new TextView(context);
            showAllArtistsBtn.setText(isRussian() ? "Показать всех любимых исполнителей →" : "Show all favorite artists →");
            showAllArtistsBtn.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13);
            showAllArtistsBtn.setTypeface(Typeface.DEFAULT_BOLD);
            showAllArtistsBtn.setTextColor(Theme.getColor(Theme.key_featuredStickers_addButton));
            showAllArtistsBtn.setGravity(Gravity.CENTER);
            showAllArtistsBtn.setPadding(0, AndroidUtilities.dp(10), 0, AndroidUtilities.dp(4));
            showAllArtistsBtn.setBackground(Theme.createSimpleSelectorRoundRectDrawable(AndroidUtilities.dp(8), Color.TRANSPARENT, Theme.getColor(Theme.key_listSelector)));
            showAllArtistsBtn.setVisibility(View.GONE);
            showAllArtistsBtn.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    presentFragment(new FullTopArtistsActivity());
                }
            });
            card.addView(showAllArtistsBtn, LayoutHelper.createLinear(MP, WC, 0, 4, 0, 0));
        }'''
assert old_art_card_build in content
content = content.replace(old_art_card_build, new_art_card_build, 1)

# In MusicStatsActivity fields, add showAllSongsBtn and showAllArtistsBtn
old_act_fields = '''        private LinearLayout topSongsContainer;
        private TextView emptyTopSongsTv;

        private LinearLayout favoriteArtistsContainer;
        private TextView emptyFavoriteArtistsTv;'''

new_act_fields = '''        private LinearLayout topSongsContainer;
        private TextView emptyTopSongsTv;
        private TextView showAllSongsBtn;

        private LinearLayout favoriteArtistsContainer;
        private TextView emptyFavoriteArtistsTv;
        private TextView showAllArtistsBtn;'''
assert old_act_fields in content
content = content.replace(old_act_fields, new_act_fields, 1)

# In updateTopSongs: toggle showAllSongsBtn
old_update_top_empty = '''            if (topSongs.isEmpty()) {
                emptyTopSongsTv.setVisibility(View.VISIBLE);
                topSongsContainer.setVisibility(View.GONE);
                topSongsContainer.removeAllViews();
                return;
            }'''
new_update_top_empty = '''            if (topSongs.isEmpty()) {
                emptyTopSongsTv.setVisibility(View.VISIBLE);
                topSongsContainer.setVisibility(View.GONE);
                if (showAllSongsBtn != null) showAllSongsBtn.setVisibility(View.GONE);
                topSongsContainer.removeAllViews();
                return;
            }
            if (showAllSongsBtn != null) {
                showAllSongsBtn.setVisibility(td.songs.size() > 5 ? View.VISIBLE : View.GONE);
            }'''
assert old_update_top_empty in content
content = content.replace(old_update_top_empty, new_update_top_empty, 1)

# In updateFavoriteArtists: toggle showAllArtistsBtn
old_update_art_empty = '''            if (artists.isEmpty()) {
                emptyFavoriteArtistsTv.setVisibility(View.VISIBLE);
                favoriteArtistsContainer.setVisibility(View.GONE);
                favoriteArtistsContainer.removeAllViews();
                return;
            }'''
new_update_art_empty = '''            if (artists.isEmpty()) {
                emptyFavoriteArtistsTv.setVisibility(View.VISIBLE);
                favoriteArtistsContainer.setVisibility(View.GONE);
                if (showAllArtistsBtn != null) showAllArtistsBtn.setVisibility(View.GONE);
                favoriteArtistsContainer.removeAllViews();
                return;
            }
            if (showAllArtistsBtn != null) {
                showAllArtistsBtn.setVisibility(artists.size() > 5 ? View.VISIBLE : View.GONE);
            }'''
assert old_update_art_empty in content
content = content.replace(old_update_art_empty, new_update_art_empty, 1)

# Add click on top song row in MusicStatsActivity to open track stats dialog!
old_song_row_add = '''                itemRow.setTag(new SongRowHolder(s.title, s.artist, countTv));
                topSongsContainer.addView(itemRow);'''
new_song_row_add = '''                itemRow.setTag(new SongRowHolder(s.title, s.artist, countTv));
                final String fTitle = s.title;
                final String fArtist = s.artist;
                final long fDur = s.trackDurationSec;
                final Context fCtx = context;
                itemRow.setOnClickListener(new View.OnClickListener() {
                    @Override
                    public void onClick(View v) {
                        showTrackStatsDialog(fTitle, fArtist, fDur, fCtx);
                    }
                });
                topSongsContainer.addView(itemRow);'''
assert old_song_row_add in content
content = content.replace(old_song_row_add, new_song_row_add, 1)

# 11. Add calculateCompletionPercent, showTrackStatsDialog, FullTopSongsActivity, FullTopArtistsActivity, addDialogStatRow
anchor_end_helpers = '''    public static GradientDrawable createCircleDrawable(int bgColor, int strokeColor, int strokeWidthPx) {
        GradientDrawable gd = new GradientDrawable();
        gd.setShape(GradientDrawable.OVAL);
        gd.setColor(bgColor);
        if (strokeColor != 0 && strokeWidthPx > 0) {
            gd.setStroke(strokeWidthPx, strokeColor);
        }
        return gd;
    }'''

new_end_helpers = '''    public static int calculateCompletionPercent(long listenTimeSec, int playCount, long trackDurationSec) {
        if (trackDurationSec <= 0 || listenTimeSec <= 0) return 0;
        long divisor = (playCount > 0 ? (playCount * trackDurationSec) : trackDurationSec);
        return (int) Math.min(100, Math.round((listenTimeSec * 100.0f) / divisor));
    }

    public static void showTrackStatsDialog(MessageObject mo, Context context) {
        if (mo == null) return;
        String title = mo.getMusicTitle();
        String artist = mo.getMusicAuthor();
        long dur = (long) mo.getDuration();
        showTrackStatsDialog(title, artist, dur, context);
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

            boolean isRu = isRussian();
            TrackStats stats = StatsStore.getInstance().getTrackStats(title, artist, durationSec);

            AlertDialog.Builder builder = new AlertDialog.Builder(context);
            builder.setTitle(isRu ? "Статистика трека" : "Track Statistics");

            LinearLayout layout = new LinearLayout(context);
            layout.setOrientation(LinearLayout.VERTICAL);
            layout.setPadding(AndroidUtilities.dp(20), AndroidUtilities.dp(12), AndroidUtilities.dp(20), AndroidUtilities.dp(8));

            TextView titleTv = new TextView(context);
            titleTv.setText(stats.title);
            titleTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 16);
            titleTv.setTypeface(Typeface.DEFAULT_BOLD);
            titleTv.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteBlackText));
            layout.addView(titleTv);

            TextView artistTv = new TextView(context);
            artistTv.setText(stats.artist);
            artistTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13);
            artistTv.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteGrayText));
            artistTv.setPadding(0, AndroidUtilities.dp(2), 0, AndroidUtilities.dp(12));
            layout.addView(artistTv);

            // Completion percentage banner
            LinearLayout percentBox = new LinearLayout(context);
            percentBox.setOrientation(LinearLayout.VERTICAL);
            percentBox.setBackground(createPillDrawable(Theme.getColor(Theme.key_windowBackgroundGray), AndroidUtilities.dp(10)));
            percentBox.setPadding(AndroidUtilities.dp(14), AndroidUtilities.dp(10), AndroidUtilities.dp(14), AndroidUtilities.dp(10));

            LinearLayout pHeader = new LinearLayout(context);
            pHeader.setOrientation(LinearLayout.HORIZONTAL);
            TextView pLabel = new TextView(context);
            pLabel.setText(isRu ? "Прослушанный объём:" : "Listened volume:");
            pLabel.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 12);
            pLabel.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteGrayText));
            pHeader.addView(pLabel, new LinearLayout.LayoutParams(0, WC, 1.0f));

            TextView pVal = new TextView(context);
            pVal.setText(stats.completionPercent + "%");
            pVal.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 14);
            pVal.setTypeface(Typeface.DEFAULT_BOLD);
            pVal.setTextColor(Theme.getColor(Theme.key_featuredStickers_addButton));
            pHeader.addView(pVal);
            percentBox.addView(pHeader);

            int fillPercent = Math.max(0, Math.min(100, stats.completionPercent));
            LinearLayout barRow = new LinearLayout(context);
            barRow.setOrientation(LinearLayout.HORIZONTAL);
            barRow.setBackground(createPillDrawable(Theme.getColor(Theme.key_divider), AndroidUtilities.dp(4)));

            View fill = new View(context);
            fill.setBackground(createPillDrawable(Theme.getColor(Theme.key_featuredStickers_addButton), AndroidUtilities.dp(4)));
            View empty = new View(context);
            barRow.addView(fill, new LinearLayout.LayoutParams(0, AndroidUtilities.dp(6), fillPercent));
            barRow.addView(empty, new LinearLayout.LayoutParams(0, AndroidUtilities.dp(6), 100 - fillPercent));
            percentBox.addView(barRow, LayoutHelper.createLinear(MP, 6, 0, 6, 0, 0));
            layout.addView(percentBox, LayoutHelper.createLinear(MP, WC, 0, 0, 0, 12));

            addDialogStatRow(context, layout, isRu ? "Всего прослушиваний:" : "Total plays:", stats.totalPlayCount + (isRu ? " раз" : "x"));
            addDialogStatRow(context, layout, isRu ? "Общее время музыки:" : "Total listening time:", formatDuration(stats.totalListenTimeSec, isRu));
            if (stats.trackDurationSec > 0) {
                addDialogStatRow(context, layout, isRu ? "Длительность трека:" : "Track duration:", formatTrackDuration(stats.trackDurationSec));
            }
            if (stats.firstPlayedDate != null) {
                addDialogStatRow(context, layout, isRu ? "Впервые прослушан:" : "First listened:", formatRecordDate(stats.firstPlayedDate, isRu));
            }
            if (stats.lastPlayedDate != null) {
                addDialogStatRow(context, layout, isRu ? "В последний раз:" : "Last listened:", formatRecordDate(stats.lastPlayedDate, isRu));
            }
            if (stats.maxDayPlays > 0) {
                String recVal = stats.maxDayPlays + (isRu ? " раз" : "x") + (stats.maxDayPlaysDate != null ? (" (" + formatRecordDate(stats.maxDayPlaysDate, isRu) + ")") : "");
                addDialogStatRow(context, layout, isRu ? "Рекорд за день:" : "Daily record:", recVal);
            }

            builder.setView(layout);
            builder.setPositiveButton(isRu ? "Закрыть" : "Close", null);
            builder.show();
        } catch (Throwable t) {
            FileLog.e(t);
        }
    }

    private static void addDialogStatRow(Context context, LinearLayout parent, String label, String value) {
        LinearLayout row = new LinearLayout(context);
        row.setOrientation(LinearLayout.HORIZONTAL);
        row.setPadding(0, AndroidUtilities.dp(3), 0, AndroidUtilities.dp(3));

        TextView lbl = new TextView(context);
        lbl.setText(label);
        lbl.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13);
        lbl.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteGrayText));
        row.addView(lbl, new LinearLayout.LayoutParams(0, WC, 1.0f));

        TextView val = new TextView(context);
        val.setText(value);
        val.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13);
        val.setTypeface(Typeface.DEFAULT_BOLD);
        val.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteBlackText));
        val.setGravity(Gravity.RIGHT);
        row.addView(val);

        parent.addView(row, LayoutHelper.createLinear(MP, WC));
    }

    public static class FullTopSongsActivity extends BaseFragment {
        @Override
        public View createView(Context context) {
            if (actionBar == null) {
                actionBar = createActionBar(context);
            }
            actionBar.setBackButtonDrawable(new BackDrawable(false));
            actionBar.setTitle(isRussian() ? "Топ песен за сегодня" : "Top Tracks Today");
            actionBar.setActionBarMenuOnItemClick(new ActionBar.ActionBarMenuOnItemClick() {
                @Override
                public void onItemClick(int id) {
                    if (id == -1) finishFragment();
                }
            });

            ScrollView scrollView = new ScrollView(context);
            scrollView.setFillViewport(true);
            scrollView.setBackgroundColor(Theme.getColor(Theme.key_windowBackgroundGray));
            fragmentView = scrollView;

            LinearLayout content = new LinearLayout(context);
            content.setOrientation(LinearLayout.VERTICAL);
            content.setPadding(AndroidUtilities.dp(14), AndroidUtilities.dp(14), AndroidUtilities.dp(14), AndroidUtilities.dp(24));
            scrollView.addView(content, LayoutHelper.createFrame(MP, WC));

            LinearLayout card = new LinearLayout(context);
            card.setOrientation(LinearLayout.VERTICAL);
            card.setBackground(Theme.createRoundRectDrawable(AndroidUtilities.dp(14), Theme.getColor(Theme.key_windowBackgroundWhite)));
            card.setPadding(AndroidUtilities.dp(14), AndroidUtilities.dp(14), AndroidUtilities.dp(14), AndroidUtilities.dp(14));
            content.addView(card, LayoutHelper.createLinear(MP, WC));

            String today = getTodayDateStr();
            DayData td = StatsStore.getInstance().getDayData(today);
            List<SongItem> topSongs = td.getTopSongs(100);
            boolean isRu = isRussian();

            if (topSongs.isEmpty()) {
                TextView emptyTv = new TextView(context);
                emptyTv.setText(isRu ? "Сегодня вы еще не слушали музыку." : "No tracks listened today yet.");
                emptyTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 14);
                emptyTv.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteGrayText));
                emptyTv.setGravity(Gravity.CENTER);
                emptyTv.setPadding(0, AndroidUtilities.dp(24), 0, AndroidUtilities.dp(24));
                card.addView(emptyTv);
            } else {
                for (int i = 0; i < topSongs.size(); i++) {
                    final SongItem s = topSongs.get(i);
                    LinearLayout row = new LinearLayout(context);
                    row.setOrientation(LinearLayout.HORIZONTAL);
                    row.setGravity(Gravity.CENTER_VERTICAL);
                    row.setPadding(0, AndroidUtilities.dp(8), 0, AndroidUtilities.dp(8));
                    row.setBackground(Theme.createSimpleSelectorRoundRectDrawable(AndroidUtilities.dp(8), Color.TRANSPARENT, Theme.getColor(Theme.key_listSelector)));

                    TextView rankTv = new TextView(context);
                    rankTv.setText(String.valueOf(i + 1));
                    rankTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 12);
                    rankTv.setTypeface(Typeface.DEFAULT_BOLD);
                    rankTv.setGravity(Gravity.CENTER);
                    int badgeColor = (i == 0) ? Color.parseColor("#FFB800") : (i == 1) ? Color.parseColor("#A0A5AD") : (i == 2) ? Color.parseColor("#CD7F32") : Theme.getColor(Theme.key_windowBackgroundGray);
                    int textCol = (i < 3) ? Color.WHITE : Theme.getColor(Theme.key_windowBackgroundWhiteGrayText);
                    rankTv.setBackground(createPillDrawable(badgeColor, AndroidUtilities.dp(12)));
                    rankTv.setTextColor(textCol);
                    row.addView(rankTv, LayoutHelper.createLinear(24, 24, 0, 0, 10, 0));

                    LinearLayout textColLayout = new LinearLayout(context);
                    textColLayout.setOrientation(LinearLayout.VERTICAL);

                    TextView titleTv = new TextView(context);
                    titleTv.setText(s.title);
                    titleTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 14);
                    titleTv.setTypeface(Typeface.DEFAULT_BOLD);
                    titleTv.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteBlackText));
                    titleTv.setSingleLine(true);
                    titleTv.setEllipsize(TextUtils.TruncateAt.END);
                    textColLayout.addView(titleTv);

                    TextView artistTv = new TextView(context);
                    artistTv.setText(s.artist);
                    artistTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 12);
                    artistTv.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteGrayText));
                    artistTv.setSingleLine(true);
                    artistTv.setEllipsize(TextUtils.TruncateAt.END);
                    textColLayout.addView(artistTv);

                    row.addView(textColLayout, new LinearLayout.LayoutParams(0, WC, 1.0f));

                    TextView badgeTv = new TextView(context);
                    badgeTv.setText(formatSongSub(s, isRu));
                    badgeTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 12);
                    badgeTv.setTextColor(Theme.getColor(Theme.key_featuredStickers_addButton));
                    badgeTv.setTypeface(Typeface.DEFAULT_BOLD);
                    badgeTv.setPadding(AndroidUtilities.dp(8), 0, 0, 0);
                    row.addView(badgeTv);

                    final Context fCtx = context;
                    row.setOnClickListener(new View.OnClickListener() {
                        @Override
                        public void onClick(View v) {
                            showTrackStatsDialog(s.title, s.artist, s.trackDurationSec, fCtx);
                        }
                    });

                    card.addView(row);

                    if (i < topSongs.size() - 1) {
                        View divider = new View(context);
                        divider.setBackgroundColor(Theme.getColor(Theme.key_divider));
                        card.addView(divider, LayoutHelper.createLinear(MP, 1, 34, 2, 0, 2));
                    }
                }
            }
            return fragmentView;
        }
    }

    public static class FullTopArtistsActivity extends BaseFragment {
        @Override
        public View createView(Context context) {
            if (actionBar == null) {
                actionBar = createActionBar(context);
            }
            actionBar.setBackButtonDrawable(new BackDrawable(false));
            actionBar.setTitle(isRussian() ? "Любимые исполнители" : "Favorite Artists");
            actionBar.setActionBarMenuOnItemClick(new ActionBar.ActionBarMenuOnItemClick() {
                @Override
                public void onItemClick(int id) {
                    if (id == -1) finishFragment();
                }
            });

            ScrollView scrollView = new ScrollView(context);
            scrollView.setFillViewport(true);
            scrollView.setBackgroundColor(Theme.getColor(Theme.key_windowBackgroundGray));
            fragmentView = scrollView;

            LinearLayout content = new LinearLayout(context);
            content.setOrientation(LinearLayout.VERTICAL);
            content.setPadding(AndroidUtilities.dp(14), AndroidUtilities.dp(14), AndroidUtilities.dp(14), AndroidUtilities.dp(24));
            scrollView.addView(content, LayoutHelper.createFrame(MP, WC));

            LinearLayout card = new LinearLayout(context);
            card.setOrientation(LinearLayout.VERTICAL);
            card.setBackground(Theme.createRoundRectDrawable(AndroidUtilities.dp(14), Theme.getColor(Theme.key_windowBackgroundWhite)));
            card.setPadding(AndroidUtilities.dp(14), AndroidUtilities.dp(14), AndroidUtilities.dp(14), AndroidUtilities.dp(14));
            content.addView(card, LayoutHelper.createLinear(MP, WC));

            List<ArtistItem> artists = StatsStore.getInstance().getTopArtists(100);
            boolean isRu = isRussian();

            if (artists.isEmpty()) {
                TextView emptyTv = new TextView(context);
                emptyTv.setText(isRu ? "Пока нет данных об исполнителях." : "No artist statistics yet.");
                emptyTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 14);
                emptyTv.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteGrayText));
                emptyTv.setGravity(Gravity.CENTER);
                emptyTv.setPadding(0, AndroidUtilities.dp(24), 0, AndroidUtilities.dp(24));
                card.addView(emptyTv);
            } else {
                for (int i = 0; i < artists.size(); i++) {
                    ArtistItem a = artists.get(i);
                    LinearLayout row = new LinearLayout(context);
                    row.setOrientation(LinearLayout.HORIZONTAL);
                    row.setGravity(Gravity.CENTER_VERTICAL);
                    row.setPadding(0, AndroidUtilities.dp(8), 0, AndroidUtilities.dp(8));

                    TextView rankTv = new TextView(context);
                    rankTv.setText(String.valueOf(i + 1));
                    rankTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 12);
                    rankTv.setTypeface(Typeface.DEFAULT_BOLD);
                    rankTv.setGravity(Gravity.CENTER);
                    int badgeColor = (i == 0) ? Color.parseColor("#FFB800") : (i == 1) ? Color.parseColor("#A0A5AD") : (i == 2) ? Color.parseColor("#CD7F32") : Theme.getColor(Theme.key_windowBackgroundGray);
                    int textCol = (i < 3) ? Color.WHITE : Theme.getColor(Theme.key_windowBackgroundWhiteGrayText);
                    rankTv.setBackground(createPillDrawable(badgeColor, AndroidUtilities.dp(12)));
                    rankTv.setTextColor(textCol);
                    row.addView(rankTv, LayoutHelper.createLinear(24, 24, 0, 0, 10, 0));

                    LinearLayout textColLayout = new LinearLayout(context);
                    textColLayout.setOrientation(LinearLayout.VERTICAL);

                    TextView nameTv = new TextView(context);
                    nameTv.setText(a.artist);
                    nameTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 14);
                    nameTv.setTypeface(Typeface.DEFAULT_BOLD);
                    nameTv.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteBlackText));
                    nameTv.setSingleLine(true);
                    nameTv.setEllipsize(TextUtils.TruncateAt.END);
                    textColLayout.addView(nameTv);

                    TextView countTv = new TextView(context);
                    countTv.setText(formatArtistSub(a, isRu));
                    countTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 12);
                    countTv.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteGrayText));
                    countTv.setSingleLine(true);
                    countTv.setEllipsize(TextUtils.TruncateAt.END);
                    textColLayout.addView(countTv);

                    row.addView(textColLayout, new LinearLayout.LayoutParams(0, WC, 1.0f));

                    TextView timeTv = new TextView(context);
                    timeTv.setText(formatDuration(a.totalSeconds, isRu));
                    timeTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13);
                    timeTv.setTextColor(Theme.getColor(Theme.key_featuredStickers_addButton));
                    timeTv.setTypeface(Typeface.DEFAULT_BOLD);
                    timeTv.setPadding(AndroidUtilities.dp(8), 0, 0, 0);
                    row.addView(timeTv);

                    card.addView(row);

                    if (i < artists.size() - 1) {
                        View divider = new View(context);
                        divider.setBackgroundColor(Theme.getColor(Theme.key_divider));
                        card.addView(divider, LayoutHelper.createLinear(MP, 1, 34, 2, 0, 2));
                    }
                }
            }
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
    }'''

assert anchor_end_helpers in content
content = content.replace(anchor_end_helpers, new_end_helpers, 1)

with open('code/java.java', 'w', encoding='utf-8') as f:
    f.write(content)

print('Updated java.java for v1.0.8!')
