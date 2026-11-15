import re

with open('code/java.java', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Bump version in java.java: 1.0.5 -> 1.0.6, VERSION_CODE 6 -> 7
assert 'VERSION = "1.0.5";' in content
assert 'VERSION_CODE = 6;' in content
content = content.replace('VERSION = "1.0.5";', 'VERSION = "1.0.6";', 1)
content = content.replace('VERSION_CODE = 6;', 'VERSION_CODE = 7;', 1)

# 2. Add imports if needed: HashSet is used with full package or java.util.HashSet
# Check imports in java.java:
# java.util.HashSet can be added or used fully qualified. Let's add java.util.HashSet to imports if not present.
if 'import java.util.HashSet;' not in content:
    content = content.replace('import java.util.HashMap;', 'import java.util.HashMap;\nimport java.util.HashSet;', 1)

# 3. Add ArtistItem class and new methods to StatsStore
# In StatsStore:
# calculateCurrentStreak()
# getTopArtists(int limit)
# Let's locate getActiveDaysCount in StatsStore:
anchor_store = '''        public int getActiveDaysCount() {
            synchronized (lock) { return daysMap.size(); }
        }'''

stats_store_additions = '''        public int getActiveDaysCount() {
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
                    if (b.totalSeconds != a.totalSeconds) {
                        return Long.compare(b.totalSeconds, a.totalSeconds);
                    }
                    return Integer.compare(b.totalTracks, a.totalTracks);
                }
            });
            if (list.size() > limit) {
                return new ArrayList<ArtistItem>(list.subList(0, limit));
            }
            return list;
        }'''

assert anchor_store in content, 'anchor_store not found'
content = content.replace(anchor_store, stats_store_additions, 1)

# 4. Add ArtistItem class after MonthData
anchor_month = '''    public static class MonthData {
        public int year;
        public int month; // 0-11
        public long seconds = 0;
        public int tracks = 0;

        public MonthData(int year, int month) {
            this.year = year;
            this.month = month;
        }
    }'''

artist_item_def = '''    public static class MonthData {
        public int year;
        public int month; // 0-11
        public long seconds = 0;
        public int tracks = 0;

        public MonthData(int year, int month) {
            this.year = year;
            this.month = month;
        }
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
    }'''

assert anchor_month in content, 'anchor_month not found'
content = content.replace(anchor_month, artist_item_def, 1)

# 5. Update StatsTracker: accumulatedListeningMs, millisecond-loss fix, isCurrentlyPlayingMusic
old_tracker_header = '''        private final Handler handler = new Handler(Looper.getMainLooper());
        private boolean isPlaying = false;
        private long lastCommitRealtime = 0;
        private long currentTrackElapsedMs = 0;
        private boolean currentTrackCounted = false;'''

new_tracker_header = '''        private final Handler handler = new Handler(Looper.getMainLooper());
        private boolean isPlaying = false;
        private long lastCommitRealtime = 0;
        private long currentTrackElapsedMs = 0;
        private boolean currentTrackCounted = false;
        private long accumulatedListeningMs = 0;'''

assert old_tracker_header in content, 'old_tracker_header not found'
content = content.replace(old_tracker_header, new_tracker_header, 1)

old_add_delta = '''        private void addTimeDelta(long deltaMs) {
            long deltaSec = deltaMs / 1000L;
            if (deltaSec > 0) {
                String today = getTodayDateStr();
                StatsStore.getInstance().addListeningTime(today, deltaSec, currentTitle, currentArtist, currentDurationSec);
            }

            currentTrackElapsedMs += deltaMs;
            long threshold = COUNT_TRACK_THRESHOLD_MS;
            if (currentDurationSec > 0 && currentDurationSec < 30) {
                threshold = (long) (currentDurationSec * 1000 * 0.5);
            }

            if (currentTrackElapsedMs >= threshold && !currentTrackCounted) {
                currentTrackCounted = true;
                String today = getTodayDateStr();
                StatsStore.getInstance().recordTrackPlayed(today, currentTitle, currentArtist, currentDurationSec);
            }
        }

        public synchronized boolean isCurrentlyPlayingMusic() {
            return isPlaying;
        }'''

new_add_delta = '''        private void addTimeDelta(long deltaMs) {
            accumulatedListeningMs += deltaMs;
            long deltaSec = accumulatedListeningMs / 1000L;
            if (deltaSec > 0) {
                accumulatedListeningMs -= deltaSec * 1000L;
                String today = getTodayDateStr();
                StatsStore.getInstance().addListeningTime(today, deltaSec, currentTitle, currentArtist, currentDurationSec);
            }

            currentTrackElapsedMs += deltaMs;
            long threshold = COUNT_TRACK_THRESHOLD_MS;
            if (currentDurationSec > 0 && currentDurationSec < 30) {
                threshold = (long) (currentDurationSec * 1000 * 0.5);
            }

            if (currentTrackElapsedMs >= threshold && !currentTrackCounted) {
                currentTrackCounted = true;
                String today = getTodayDateStr();
                StatsStore.getInstance().recordTrackPlayed(today, currentTitle, currentArtist, currentDurationSec);
            }
        }

        public synchronized boolean isCurrentlyPlayingMusic() {
            return isPlaying && (SystemClock.elapsedRealtime() - lastCommitRealtime < 3500);
        }'''

assert old_add_delta in content, 'old_add_delta not found'
content = content.replace(old_add_delta, new_add_delta, 1)

# In onStopProgressTimer and stopCurrentSession:
old_stop_timer = '''        public synchronized void onStopProgressTimer() {
            if (!isPlaying) return;
            flushActiveTimeToStore();
            isPlaying = false;
            handler.removeCallbacks(tickRunnable);
        }

        public synchronized void stopCurrentSession() {
            if (isPlaying) {
                flushActiveTimeToStore();
                isPlaying = false;
            }
            handler.removeCallbacks(tickRunnable);
            currentKey = "";
            currentTitle = "";
            currentArtist = "";
        }'''

new_stop_timer = '''        public synchronized void onStopProgressTimer() {
            if (!isPlaying) return;
            flushActiveTimeToStore();
            if (accumulatedListeningMs >= 500L) {
                String today = getTodayDateStr();
                StatsStore.getInstance().addListeningTime(today, 1L, currentTitle, currentArtist, currentDurationSec);
            }
            accumulatedListeningMs = 0;
            isPlaying = false;
            handler.removeCallbacks(tickRunnable);
        }

        public synchronized void stopCurrentSession() {
            if (isPlaying) {
                flushActiveTimeToStore();
                if (accumulatedListeningMs >= 500L) {
                    String today = getTodayDateStr();
                    StatsStore.getInstance().addListeningTime(today, 1L, currentTitle, currentArtist, currentDurationSec);
                }
                accumulatedListeningMs = 0;
                isPlaying = false;
            }
            handler.removeCallbacks(tickRunnable);
            currentKey = "";
            currentTitle = "";
            currentArtist = "";
        }'''

assert old_stop_timer in content, 'old_stop_timer not found'
content = content.replace(old_stop_timer, new_stop_timer, 1)

# In onStartProgressTimer when switching tracks:
old_switch_track = '''            // Switching or starting a new track
            if (isPlaying) {
                flushActiveTimeToStore();
            }

            isPlaying = true;'''

new_switch_track = '''            // Switching or starting a new track
            if (isPlaying) {
                flushActiveTimeToStore();
                if (accumulatedListeningMs >= 500L) {
                    String todayStr = getTodayDateStr();
                    StatsStore.getInstance().addListeningTime(todayStr, 1L, currentTitle, currentArtist, currentDurationSec);
                }
                accumulatedListeningMs = 0;
            }

            isPlaying = true;'''

assert old_switch_track in content, 'old_switch_track not found'
content = content.replace(old_switch_track, new_switch_track, 1)

with open('code/java.java', 'w', encoding='utf-8') as f:
    f.write(content)

print('Part 1 updated!')
