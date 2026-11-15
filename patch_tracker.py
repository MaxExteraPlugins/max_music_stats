import re

with open('code/java.java', 'r', encoding='utf-8') as f:
    text = f.read()

# 1. Update VERSION and VERSION_CODE
assert 'public static final String VERSION = "1.0.12";' in text
assert 'public static final int VERSION_CODE = 13;' in text

text = text.replace('public static final String VERSION = "1.0.12";', 'public static final String VERSION = "1.0.13";')
text = text.replace('public static final int VERSION_CODE = 13;', 'public static final int VERSION_CODE = 14;')

# 2. Update formatSongSub to remove % from top songs
target_format_song_sub = '''        public static String formatSongSub(SongItem s, boolean isRu) {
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

replacement_format_song_sub = '''        public static String formatSongSub(SongItem s, boolean isRu) {
            StringBuilder sb = new StringBuilder();
            if (s.playCount > 0) {
                sb.append(s.playCount).append(isRu ? " раз" : "x");
                if (s.listenTimeSec > 0) {
                    sb.append(" • ").append(formatTrackDuration(s.listenTimeSec));
                }
            } else {
                sb.append(formatTrackDuration(s.listenTimeSec));
            }
            return sb.toString();
        }'''

if target_format_song_sub.replace('\n', '\r\n') in text:
    text = text.replace(target_format_song_sub.replace('\n', '\r\n'), replacement_format_song_sub.replace('\n', '\r\n'))
elif target_format_song_sub in text:
    text = text.replace(target_format_song_sub, replacement_format_song_sub)
else:
    raise ValueError('target_format_song_sub not found')

# 3. Update StatsTracker with the new completion tracking logic
target_stats_tracker_start = '''    public static class StatsTracker {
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
        private long currentAccountKey = 0L;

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

            handler.removeCallbacks(tickRunnable);
            handler.postDelayed(tickRunnable, 5000L);
        }

        public synchronized void onStopProgressTimer() {
            if (!isPlaying) return;
            flushActiveTimeToStore();
            if (accumulatedListeningMs >= 500L) {
                String today = getTodayDateStr();
                StatsStore.getInstance(currentAccountKey).addListeningTime(today, 1L, currentTitle, currentArtist, currentDurationSec);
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
                    StatsStore.getInstance(currentAccountKey).addListeningTime(today, 1L, currentTitle, currentArtist, currentDurationSec);
                }
                accumulatedListeningMs = 0;
                isPlaying = false;
            }
            handler.removeCallbacks(tickRunnable);
            currentKey = "";
            currentTitle = "";
            currentArtist = "";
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
            }
        }

        public synchronized boolean isCurrentlyPlayingMusic() {
            return isPlaying && (SystemClock.elapsedRealtime() - lastCommitRealtime < 3500);
        }'''

replacement_stats_tracker = '''    public static class StatsTracker {
        private static final StatsTracker INSTANCE = new StatsTracker();

        private static class TrackSessionState {
            long elapsedMs = 0L;
            boolean counted = false;
            long lastPositionMs = -1L;
            long lastUpdatedRealtime = 0L;
        }

        private final Handler handler = new Handler(Looper.getMainLooper());
        private final Map<String, TrackSessionState> recentTrackSessions = new HashMap<String, TrackSessionState>();

        private boolean isPlaying = false;
        private long lastCommitRealtime = 0;
        private long currentTrackElapsedMs = 0;
        private boolean currentTrackCounted = false;
        private long accumulatedListeningMs = 0;

        private String currentKey = "";
        private String currentTitle = "";
        private String currentArtist = "";
        private long currentDurationSec = 0;
        private long currentAccountKey = 0L;
        private MessageObject currentMo = null;
        private long lastKnownPositionMs = -1L;

        private final Runnable tickRunnable = new Runnable() { // from class: com.exteraplugins.music_stats.Main.StatsTracker.1
            @Override
            public void run() {
                if (!isPlaying) return;
                flushActiveTimeToStore();
                checkTrackCompletion(currentMo);
                handler.postDelayed(this, 2500L);
            }
        };

        public static StatsTracker getInstance() {
            return INSTANCE;
        }

        private void saveCurrentTrackToRecent() {
            if (TextUtils.isEmpty(currentKey)) return;
            TrackSessionState st = recentTrackSessions.get(currentKey);
            if (st == null) {
                st = new TrackSessionState();
                recentTrackSessions.put(currentKey, st);
            }
            st.elapsedMs = currentTrackElapsedMs;
            st.counted = currentTrackCounted;
            st.lastPositionMs = lastKnownPositionMs;
            st.lastUpdatedRealtime = SystemClock.elapsedRealtime();

            if (recentTrackSessions.size() > 25) {
                Iterator<Map.Entry<String, TrackSessionState>> it = recentTrackSessions.entrySet().iterator();
                if (it.hasNext()) {
                    it.next();
                    it.remove();
                }
            }
        }

        private long getPlayerPositionMs(MessageObject mo) {
            try {
                if (mo != null) {
                    long p = MediaController.getInstance().getProgressMs(mo);
                    if (p >= 0) return p;
                }
                long pos = MediaController.getInstance().getCurrentPosition();
                if (pos >= 0) return pos;
            } catch (Throwable ignored) {
            }
            if (mo != null && mo.audioProgress > 0 && currentDurationSec > 0) {
                return (long) (mo.audioProgress * currentDurationSec * 1000L);
            }
            return -1L;
        }

        private long getPlayerDurationMs() {
            try {
                long d = MediaController.getInstance().getDuration();
                if (d > 0) return d;
            } catch (Throwable ignored) {
            }
            if (currentDurationSec > 0) {
                return currentDurationSec * 1000L;
            }
            return 0L;
        }

        private void triggerTrackCompleted() {
            if (currentTrackCounted || TextUtils.isEmpty(currentTitle)) return;
            currentTrackCounted = true;
            String today = getTodayDateStr();
            StatsStore.getInstance(currentAccountKey).recordTrackPlayed(today, currentTitle, currentArtist, currentDurationSec);
        }

        private void checkTrackCompletion(MessageObject mo) {
            long pos = getPlayerPositionMs(mo);
            if (pos >= 0) {
                if (currentTrackCounted) {
                    // If previously completed, check if track rewound or restarted from beginning
                    if (pos < 12000L && lastKnownPositionMs > 30000L) {
                        currentTrackCounted = false;
                        currentTrackElapsedMs = 0;
                    }
                    lastKnownPositionMs = pos;
                    return;
                }
                lastKnownPositionMs = pos;
            }

            if (currentTrackCounted || TextUtils.isEmpty(currentTitle)) return;

            long durationMs = currentDurationSec > 0 ? (currentDurationSec * 1000L) : 0L;
            long playerDur = getPlayerDurationMs();
            if (playerDur > 0) durationMs = playerDur;

            if (durationMs <= 0) {
                if (currentTrackElapsedMs >= 60000L) {
                    triggerTrackCompleted();
                }
                return;
            }

            float progress = (mo != null && mo.audioProgress > 0) ? mo.audioProgress : 0.0f;
            if (pos > 0 && progress <= 0 && durationMs > 0) {
                progress = ((float) pos) / durationMs;
            }

            boolean isNearEnd = (pos >= durationMs - 4000L) || (progress >= 0.95f);
            long requiredListenMs = Math.min((long) (durationMs * 0.70f), Math.max(10000L, durationMs - 10000L));

            if (isNearEnd && currentTrackElapsedMs >= requiredListenMs) {
                triggerTrackCompleted();
            }
        }

        private void checkPreviousTrackCompletionBeforeSwitch() {
            if (currentTrackCounted || TextUtils.isEmpty(currentTitle)) return;
            long durationMs = currentDurationSec > 0 ? (currentDurationSec * 1000L) : 0L;
            long playerDur = getPlayerDurationMs();
            if (playerDur > 0) durationMs = playerDur;

            if (durationMs <= 0) return;

            long requiredListenMs = Math.min((long) (durationMs * 0.70f), Math.max(10000L, durationMs - 10000L));
            boolean nearEnd = (lastKnownPositionMs >= durationMs - 8000L) || (lastKnownPositionMs >= (long) (durationMs * 0.90f));
            if (currentTrackElapsedMs >= requiredListenMs && nearEnd) {
                triggerTrackCompleted();
            }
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

            if (trackKey.equals(currentKey)) {
                // Same track continuing (either regular tick while playing, or unpausing)
                if (isPlaying) {
                    long delta = now - lastCommitRealtime;
                    if (delta > 0) {
                        addTimeDelta(delta);
                    }
                }
                isPlaying = true;
                lastCommitRealtime = now;
                currentMo = mo;
                checkTrackCompletion(mo);
                handler.removeCallbacks(tickRunnable);
                handler.postDelayed(tickRunnable, 2500L);
                return;
            }

            // Switching or starting a new track
            if (!TextUtils.isEmpty(currentKey)) {
                if (isPlaying) {
                    flushActiveTimeToStore();
                }
                checkPreviousTrackCompletionBeforeSwitch();
                if (accumulatedListeningMs >= 500L) {
                    String todayStr = getTodayDateStr();
                    StatsStore.getInstance(currentAccountKey).addListeningTime(todayStr, 1L, currentTitle, currentArtist, currentDurationSec);
                }
                accumulatedListeningMs = 0;
                saveCurrentTrackToRecent();
            }

            isPlaying = true;
            lastCommitRealtime = now;
            currentKey = trackKey;
            currentTitle = title;
            currentArtist = artist;
            currentDurationSec = (long) mo.getDuration();
            currentAccountKey = getAccountKeyFor(mo.currentAccount);
            currentMo = mo;
            lastKnownPositionMs = getPlayerPositionMs(mo);

            // Restore from recentTrackSessions if returning to recently played track
            TrackSessionState saved = recentTrackSessions.get(trackKey);
            long sessionAge = (saved != null) ? (now - saved.lastUpdatedRealtime) : Long.MAX_VALUE;
            if (saved != null && sessionAge < 30 * 60 * 1000L) { // within 30 min
                if (saved.counted && lastKnownPositionMs >= 0 && lastKnownPositionMs < 15000L) {
                    currentTrackElapsedMs = 0;
                    currentTrackCounted = false;
                } else if (!saved.counted) {
                    currentTrackElapsedMs = saved.elapsedMs;
                    currentTrackCounted = false;
                } else {
                    currentTrackElapsedMs = saved.elapsedMs;
                    currentTrackCounted = saved.counted;
                }
            } else {
                currentTrackElapsedMs = 0;
                currentTrackCounted = false;
            }

            checkTrackCompletion(mo);

            handler.removeCallbacks(tickRunnable);
            handler.postDelayed(tickRunnable, 2500L);
        }

        public synchronized void onStopProgressTimer() {
            if (!isPlaying) return;
            flushActiveTimeToStore();
            checkTrackCompletion(currentMo);
            if (accumulatedListeningMs >= 500L) {
                String today = getTodayDateStr();
                StatsStore.getInstance(currentAccountKey).addListeningTime(today, 1L, currentTitle, currentArtist, currentDurationSec);
            }
            accumulatedListeningMs = 0;
            isPlaying = false;
            saveCurrentTrackToRecent();
            handler.removeCallbacks(tickRunnable);
        }

        public synchronized void stopCurrentSession() {
            if (isPlaying) {
                flushActiveTimeToStore();
                checkPreviousTrackCompletionBeforeSwitch();
                if (accumulatedListeningMs >= 500L) {
                    String today = getTodayDateStr();
                    StatsStore.getInstance(currentAccountKey).addListeningTime(today, 1L, currentTitle, currentArtist, currentDurationSec);
                }
                accumulatedListeningMs = 0;
                isPlaying = false;
            }
            saveCurrentTrackToRecent();
            handler.removeCallbacks(tickRunnable);
            currentKey = "";
            currentTitle = "";
            currentArtist = "";
            currentMo = null;
            lastKnownPositionMs = -1L;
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
            }

            currentTrackElapsedMs += effectiveDelta;
            checkTrackCompletion(currentMo);
        }

        public synchronized boolean isCurrentlyPlayingMusic() {
            return isPlaying && (SystemClock.elapsedRealtime() - lastCommitRealtime < 4500);
        }'''

if target_stats_tracker_start.replace('\n', '\r\n') in text:
    text = text.replace(target_stats_tracker_start.replace('\n', '\r\n'), replacement_stats_tracker.replace('\n', '\r\n'))
elif target_stats_tracker_start in text:
    text = text.replace(target_stats_tracker_start, replacement_stats_tracker)
else:
    raise ValueError('target_stats_tracker_start not found')

with open('code/java.java', 'w', encoding='utf-8') as f:
    f.write(text)

# 4. Update python.py version
with open('code/python.py', 'r', encoding='utf-8') as f:
    py_text = f.read()

assert '__version__ = "1.0.12"' in py_text
py_text = py_text.replace('__version__ = "1.0.12"', '__version__ = "1.0.13"')

with open('code/python.py', 'w', encoding='utf-8') as f:
    f.write(py_text)

print('Updated java.java and python.py successfully!')
