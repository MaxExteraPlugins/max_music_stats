import re

with open('code/java.java', 'r', encoding='utf-8') as f:
    text = f.read()

# 1. Update version to 1.0.15 and code to 16
assert 'public static final String VERSION = "1.0.14";' in text
assert 'public static final int VERSION_CODE = 15;' in text
text = text.replace('public static final String VERSION = "1.0.14";', 'public static final String VERSION = "1.0.15";')
text = text.replace('public static final int VERSION_CODE = 15;', 'public static final int VERSION_CODE = 16;')

# 2. Add extra imports
extra_imports = '''import android.graphics.BitmapFactory;
import android.graphics.BitmapShader;
import android.graphics.Matrix;
import java.io.InputStream;
import org.telegram.messenger.ContactsController;
import org.telegram.tgnet.TLRPC;
import android.widget.EditText;'''

import_anchor = 'import android.content.ContentValues;'
assert import_anchor in text
if 'import android.graphics.BitmapFactory;' not in text:
    text = text.replace(import_anchor, import_anchor + '\n' + extra_imports)

# 3. Chart onTouchEvent: tooltip only while holding
chart_touch_target = '''            } else if (action == MotionEvent.ACTION_UP) {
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
            }'''

chart_touch_replacement = '''            } else if (action == MotionEvent.ACTION_UP || action == MotionEvent.ACTION_CANCEL) {
                selectedIndex = -1;
                getParent().requestDisallowInterceptTouchEvent(false);
                invalidate();
                return true;
            }'''

if chart_touch_target.replace('\n', '\r\n') in text:
    text = text.replace(chart_touch_target.replace('\n', '\r\n'), chart_touch_replacement.replace('\n', '\r\n'))
elif chart_touch_target in text:
    text = text.replace(chart_touch_target, chart_touch_replacement)
else:
    raise ValueError('chart_touch_target not found')

# 4. In StatsStore: add getTopSongsForArtist and getTopArtistsForDay and ArtistStats
stats_store_artist_methods = '''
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
                    if (o2.listenTimeSec != o1.listenTimeSec) {
                        return Long.compare(o2.listenTimeSec, o1.listenTimeSec);
                    }
                    return Integer.compare(o2.playCount, o1.playCount);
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
                        ai.listenTimeSec += s.listenTimeSec;
                    }
                }
            }
            List<ArtistItem> list = new ArrayList<ArtistItem>(map.values());
            Collections.sort(list, new Comparator<ArtistItem>() {
                @Override
                public int compare(ArtistItem o1, ArtistItem o2) {
                    if (o2.totalSeconds != o1.totalSeconds) {
                        return Long.compare(o2.totalSeconds, o1.totalSeconds);
                    }
                    return Integer.compare(o2.totalTracks, o1.totalTracks);
                }
            });
            if (limit > 0 && list.size() > limit) {
                return list.subList(0, limit);
            }
            return list;
        }
'''

# Place it in StatsStore before getTopArtists
stats_store_anchor = '        public List<ArtistItem> getTopArtists(int limit) {'
assert stats_store_anchor in text
text = text.replace(stats_store_anchor, stats_store_artist_methods + '\n' + stats_store_anchor, 1)

# 5. Add showArtistStatsDialog helper method
artist_dialog_code = '''
    public static void showArtistStatsDialog(String artist, Context context) {
        if (context == null || TextUtils.isEmpty(artist)) return;
        try {
            BaseFragment lastFrag = LaunchActivity.getLastFragment();
            Activity act = (lastFrag != null && lastFrag.getParentActivity() != null) ? lastFrag.getParentActivity() : (context instanceof Activity ? (Activity) context : null);
            if (act == null && LaunchActivity.instance != null) act = LaunchActivity.instance;
            if (act == null) return;

            BottomSheet.Builder b = new BottomSheet.Builder(act);
            b.setApplyTopPadding(false);
            b.setApplyBottomPadding(false);

            ScrollView sv = new ScrollView(act);
            LinearLayout l = new LinearLayout(act);
            l.setOrientation(LinearLayout.VERTICAL);
            l.setPadding(AndroidUtilities.dp(16), AndroidUtilities.dp(16), AndroidUtilities.dp(16), AndroidUtilities.dp(24));
            sv.addView(l);

            TextView artistTitle = new TextView(act);
            artistTitle.setText(artist);
            artistTitle.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 20);
            artistTitle.setTypeface(Typeface.DEFAULT_BOLD);
            artistTitle.setTextColor(Theme.getColor(Theme.key_dialogTextBlack));
            l.addView(artistTitle);

            TextView subTitle = new TextView(act);
            subTitle.setText(isRussian() ? "Статистика исполнителя" : "Artist Statistics");
            subTitle.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13);
            subTitle.setTextColor(Theme.getColor(Theme.key_dialogTextGray));
            subTitle.setPadding(0, AndroidUtilities.dp(2), 0, AndroidUtilities.dp(16));
            l.addView(subTitle);

            StatsStore.ArtistStats stats = StatsStore.getInstance().getArtistStats(artist);

            LinearLayout tilesRow = new LinearLayout(act);
            tilesRow.setOrientation(LinearLayout.HORIZONTAL);

            LinearLayout tile1 = new LinearLayout(act);
            tile1.setOrientation(LinearLayout.VERTICAL);
            tile1.setBackground(createPillDrawable(Theme.getColor(Theme.key_windowBackgroundGray), AndroidUtilities.dp(10)));
            tile1.setPadding(AndroidUtilities.dp(12), AndroidUtilities.dp(10), AndroidUtilities.dp(12), AndroidUtilities.dp(10));
            TextView l1 = new TextView(act);
            l1.setText(isRussian() ? "Время музыки" : "Listening time");
            l1.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 12);
            l1.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteGrayText));
            tile1.addView(l1);
            TextView v1 = new TextView(act);
            v1.setText(formatDuration(stats.totalListenTimeSec, isRussian()));
            v1.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 16);
            v1.setTypeface(Typeface.DEFAULT_BOLD);
            v1.setTextColor(Theme.getColor(Theme.key_featuredStickers_addButton));
            tile1.addView(v1);

            LinearLayout tile2 = new LinearLayout(act);
            tile2.setOrientation(LinearLayout.VERTICAL);
            tile2.setBackground(createPillDrawable(Theme.getColor(Theme.key_windowBackgroundGray), AndroidUtilities.dp(10)));
            tile2.setPadding(AndroidUtilities.dp(12), AndroidUtilities.dp(10), AndroidUtilities.dp(12), AndroidUtilities.dp(10));
            TextView l2 = new TextView(act);
            l2.setText(isRussian() ? "Всего треков" : "Total tracks");
            l2.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 12);
            l2.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteGrayText));
            tile2.addView(l2);
            TextView v2 = new TextView(act);
            v2.setText(String.valueOf(stats.uniqueTracksCount) + (isRussian() ? " тр." : " tr."));
            v2.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 16);
            v2.setTypeface(Typeface.DEFAULT_BOLD);
            v2.setTextColor(Theme.getColor(Theme.key_dialogTextBlack));
            tile2.addView(v2);

            tilesRow.addView(tile1, new LinearLayout.LayoutParams(0, WC, 1.0f));
            View sp = new View(act);
            tilesRow.addView(sp, LayoutHelper.createLinear(10, MP));
            tilesRow.addView(tile2, new LinearLayout.LayoutParams(0, WC, 1.0f));
            l.addView(tilesRow, LayoutHelper.createLinear(MP, WC, 0, 0, 0, 16));

            TextView topSongsHeader = new TextView(act);
            topSongsHeader.setText(isRussian() ? "ТОП ПЕСЕН ИСПОЛНИТЕЛЯ" : "TOP SONGS OF ARTIST");
            topSongsHeader.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13);
            topSongsHeader.setTypeface(Typeface.DEFAULT_BOLD);
            topSongsHeader.setTextColor(Theme.getColor(Theme.key_dialogTextGray));
            topSongsHeader.setPadding(0, AndroidUtilities.dp(4), 0, AndroidUtilities.dp(8));
            l.addView(topSongsHeader);

            List<SongItem> songs = StatsStore.getInstance().getTopSongsForArtist(artist, 10);
            if (songs.isEmpty()) {
                TextView empty = new TextView(act);
                empty.setText(isRussian() ? "Нет прослушанных треков" : "No tracks listened");
                empty.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13);
                empty.setTextColor(Theme.getColor(Theme.key_dialogTextGray));
                l.addView(empty);
            } else {
                for (int i = 0; i < songs.size(); i++) {
                    final SongItem s = songs.get(i);
                    LinearLayout row = new LinearLayout(act);
                    row.setOrientation(LinearLayout.HORIZONTAL);
                    row.setGravity(Gravity.CENTER_VERTICAL);
                    row.setPadding(0, AndroidUtilities.dp(8), 0, AndroidUtilities.dp(8));

                    TextView rank = new TextView(act);
                    rank.setText(String.valueOf(i + 1));
                    rank.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13);
                    rank.setTypeface(Typeface.DEFAULT_BOLD);
                    rank.setTextColor(Theme.getColor(Theme.key_featuredStickers_addButton));
                    rank.setPadding(0, 0, AndroidUtilities.dp(10), 0);
                    row.addView(rank);

                    LinearLayout textCol = new LinearLayout(act);
                    textCol.setOrientation(LinearLayout.VERTICAL);
                    TextView songName = new TextView(act);
                    songName.setText(s.title);
                    songName.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 15);
                    songName.setTextColor(Theme.getColor(Theme.key_dialogTextBlack));
                    textCol.addView(songName);

                    TextView songInfo = new TextView(act);
                    songInfo.setText(s.playCount + (isRussian() ? " раз • " : " plays • ") + formatTrackDuration(s.listenTimeSec));
                    songInfo.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 12);
                    songInfo.setTextColor(Theme.getColor(Theme.key_dialogTextGray));
                    textCol.addView(songInfo);

                    row.addView(textCol, new LinearLayout.LayoutParams(0, WC, 1.0f));

                    final Activity finalAct = act;
                    row.setOnClickListener(new View.OnClickListener() {
                        @Override
                        public void onClick(View v) {
                            showTrackStatsDialog(s.title, s.artist, s.trackDurationSec, finalAct);
                        }
                    });

                    l.addView(row);
                    if (i < songs.size() - 1) {
                        View div = new View(act);
                        div.setBackgroundColor(Theme.getColor(Theme.key_divider));
                        l.addView(div, LayoutHelper.createLinear(MP, 1, 24, 0, 0, 0));
                    }
                }
            }

            b.setCustomView(sv);
            b.show();
        } catch (Throwable t) {
            FileLog.e(t);
        }
    }
'''

# Place showArtistStatsDialog right after showTrackStatsDialog
after_track_dialog_anchor = '    public static void showTrackStatsDialog(String title, String artist, long durationSec, Context context) {'
assert after_track_dialog_anchor in text
text = text.replace(after_track_dialog_anchor, artist_dialog_code + '\n' + after_track_dialog_anchor, 1)

with open('code/java.java', 'w', encoding='utf-8') as f:
    f.write(text)

print('Updated Part 1 (Store & Dialogs)')
