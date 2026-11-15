# -*- coding: utf-8 -*-
with open('code/java.java', 'r', encoding='utf-8') as f:
    j = f.read()

# 1. Add methods to StatsStore
new_store_methods = '''        public List<SongItem> getTopSongsAllTime(int limit) {
            Map<String, SongItem> map = new HashMap<String, SongItem>();
            synchronized (lock) {
                for (DayData d : daysMap.values()) {
                    for (SongItem s : d.songs.values()) {
                        String songKey = (s.artist != null ? s.artist.trim() : "") + " - " + (s.title != null ? s.title.trim() : "");
                        SongItem agg = map.get(songKey);
                        if (agg == null) {
                            agg = new SongItem(s.title, s.artist, s.trackDurationSec);
                            map.put(songKey, agg);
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
                    if (b.playCount != a.playCount) {
                        return Integer.compare(b.playCount, a.playCount);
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
                    if (b.totalSeconds != a.totalSeconds) {
                        return Long.compare(b.totalSeconds, a.totalSeconds);
                    }
                    return Integer.compare(b.totalTracks, a.totalTracks);
                }
            });
            if (limit > 0 && list.size() > limit) {
                return new ArrayList<ArtistItem>(list.subList(0, limit));
            }
            return list;
        }
'''

target_store = '        public List<ArtistItem> getTopArtists(int limit) {'
j = j.replace(target_store, new_store_methods + '\n' + target_store, 1)

# 2. Make nowPlayingBox clickable with selector and open audio player
old_np_box = '''            // Live Now Playing banner
            nowPlayingBox = new LinearLayout(context);
            ((LinearLayout) nowPlayingBox).setOrientation(LinearLayout.HORIZONTAL);
            nowPlayingBox.setBackground(createPillDrawable(Color.parseColor("#1A26D07C"), AndroidUtilities.dp(8)));
            nowPlayingBox.setPadding(AndroidUtilities.dp(10), AndroidUtilities.dp(8), AndroidUtilities.dp(10), AndroidUtilities.dp(8));
            nowPlayingTv = new TextView(context);
            nowPlayingTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13);
            nowPlayingTv.setTextColor(Color.parseColor("#26D07C"));
            nowPlayingTv.setTypeface(Typeface.DEFAULT_BOLD);
            nowPlayingTv.setSingleLine(true);
            nowPlayingTv.setEllipsize(TextUtils.TruncateAt.END);
            ((LinearLayout) nowPlayingBox).addView(nowPlayingTv, LayoutHelper.createLinear(MP, WC));
            card.addView(nowPlayingBox, LayoutHelper.createLinear(MP, WC, 0, 0, 0, 10));'''

new_np_box = '''            // Live Now Playing banner
            nowPlayingBox = new LinearLayout(context);
            ((LinearLayout) nowPlayingBox).setOrientation(LinearLayout.HORIZONTAL);
            nowPlayingBox.setBackground(Theme.createSimpleSelectorRoundRectDrawable(AndroidUtilities.dp(8), Color.parseColor("#1A26D07C"), Color.parseColor("#3326D07C")));
            nowPlayingBox.setClickable(true);
            nowPlayingBox.setFocusable(true);
            nowPlayingBox.setPadding(AndroidUtilities.dp(12), AndroidUtilities.dp(8), AndroidUtilities.dp(12), AndroidUtilities.dp(8));
            nowPlayingBox.setOnClickListener(new View.OnClickListener() { // from class: com.exteraplugins.music_stats.Main.MusicStatsActivity.NowPlayingClick
                @Override
                public void onClick(View v) {
                    pyOpenAudioPlayer(v.getContext());
                }
            });
            nowPlayingTv = new TextView(context);
            nowPlayingTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13);
            nowPlayingTv.setTextColor(Color.parseColor("#26D07C"));
            nowPlayingTv.setTypeface(Typeface.DEFAULT_BOLD);
            nowPlayingTv.setSingleLine(true);
            nowPlayingTv.setEllipsize(TextUtils.TruncateAt.END);
            ((LinearLayout) nowPlayingBox).addView(nowPlayingTv, LayoutHelper.createLinear(MP, WC));
            card.addView(nowPlayingBox, LayoutHelper.createLinear(MP, WC, 0, 0, 0, 10));'''

if old_np_box in j:
    j = j.replace(old_np_box, new_np_box)
    print("Replaced nowPlayingBox")
else:
    print("WARNING: old_np_box not found")

# Update nowPlaying text to append arrow
j = j.replace('nowPlayingTv.setText((isRu ? "Сейчас играет: " : "Now playing: ") + desc);', 'nowPlayingTv.setText((isRu ? "Сейчас играет: " : "Now playing: ") + desc + "  ›");')

with open('code/java.java', 'w', encoding='utf-8') as f:
    f.write(j)
print("Updated java part 2")
