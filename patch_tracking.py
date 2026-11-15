path = r"C:\Users\max\Desktop\ETG\PluginSystem\projects\music_stats\code\java.java"
with open(path, "r", encoding="utf-8") as f:
    text = f.read()

# 1. Update version to 1.0.3, code 4
text = text.replace('public static final String VERSION = "1.0.2";', 'public static final String VERSION = "1.0.3";')
text = text.replace('public static final int VERSION_CODE = 3;', 'public static final int VERSION_CODE = 4;')

# 2. Update addListeningTime in StatsStore
old_add_listening = """        public void addListeningTime(String dateStr, long deltaSec) {
            if (deltaSec <= 0) return;
            synchronized (lock) {
                totalSeconds += deltaSec;
                DayData day = getOrCreateDay(dateStr);
                day.seconds += deltaSec;

                if (day.seconds > maxDaySeconds) {
                    maxDaySeconds = day.seconds;
                    maxDaySecondsDate = dateStr;
                }
                isDirty = true;
            }
        }"""

new_add_listening = """        public void addListeningTime(String dateStr, long deltaSec) {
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
        }"""

text = text.replace(old_add_listening, new_add_listening)

# 3. Update recordTrackPlayed in StatsStore
old_record_track = """        public void recordTrackPlayed(String dateStr, String title, String artist, long durationSec) {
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
                song.totalDurationSec += durationSec;

                if (day.tracks > maxDayTracks) {
                    maxDayTracks = day.tracks;
                    maxDayTracksDate = dateStr;
                }
                isDirty = true;
            }
            saveToFileAsync();
        }"""

new_record_track = """        public void recordTrackPlayed(String dateStr, String title, String artist, long durationSec) {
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
        }"""

text = text.replace(old_record_track, new_record_track)

# 4. Update toJson in StatsStore
old_to_json_song = """                            JSONObject sObj = new JSONObject();
                            sObj.put("title", s.title);
                            sObj.put("artist", s.artist);
                            sObj.put("count", s.playCount);
                            sObj.put("duration", s.totalDurationSec);
                            songsArr.put(sObj);"""

new_to_json_song = """                            JSONObject sObj = new JSONObject();
                            sObj.put("title", s.title);
                            sObj.put("artist", s.artist);
                            sObj.put("count", s.playCount);
                            sObj.put("listen_time", s.listenTimeSec);
                            sObj.put("duration", s.listenTimeSec);
                            sObj.put("track_duration", s.trackDurationSec);
                            songsArr.put(sObj);"""

text = text.replace(old_to_json_song, new_to_json_song)

# 5. Update loadFromFile in StatsStore
old_load_song = """                                    SongItem s = new SongItem(
                                            sObj.optString("title", ""),
                                            sObj.optString("artist", ""),
                                            sObj.optLong("duration", 0)
                                    );
                                    s.playCount = sObj.optInt("count", 1);
                                    String songKey = (s.artist != null ? s.artist.trim() : "") + " - " + (s.title != null ? s.title.trim() : "");
                                    d.songs.put(songKey, s);"""

new_load_song = """                                    SongItem s = new SongItem(
                                            sObj.optString("title", ""),
                                            sObj.optString("artist", ""),
                                            sObj.optLong("track_duration", 0)
                                    );
                                    s.playCount = sObj.optInt("count", 0);
                                    s.listenTimeSec = sObj.optLong("listen_time", sObj.optLong("duration", 0));
                                    String songKey = (s.artist != null ? s.artist.trim() : "") + " - " + (s.title != null ? s.title.trim() : "");
                                    d.songs.put(songKey, s);"""

text = text.replace(old_load_song, new_load_song)

# 6. Update DayData.getTopSongs
old_get_top = """        public List<SongItem> getTopSongs(int limit) {
            List<SongItem> list = new ArrayList<SongItem>(songs.values());
            Collections.sort(list, new Comparator<SongItem>() { // from class: com.exteraplugins.music_stats.Main.DayData.1
                @Override
                public int compare(SongItem a, SongItem b) {
                    if (b.playCount != a.playCount) {
                        return Integer.compare(b.playCount, a.playCount);
                    }
                    return Long.compare(b.totalDurationSec, a.totalDurationSec);
                }
            });
            if (list.size() > limit) {
                return new ArrayList<SongItem>(list.subList(0, limit));
            }
            return list;
        }"""

new_get_top = """        public List<SongItem> getTopSongs(int limit) {
            List<SongItem> list = new ArrayList<SongItem>();
            for (SongItem s : songs.values()) {
                if (s.playCount > 0 || s.listenTimeSec >= 15) {
                    list.add(s);
                }
            }
            Collections.sort(list, new Comparator<SongItem>() { // from class: com.exteraplugins.music_stats.Main.DayData.1
                @Override
                public int compare(SongItem a, SongItem b) {
                    if (b.playCount != a.playCount) {
                        return Integer.compare(b.playCount, a.playCount);
                    }
                    return Long.compare(b.listenTimeSec, a.listenTimeSec);
                }
            });
            if (list.size() > limit) {
                return new ArrayList<SongItem>(list.subList(0, limit));
            }
            return list;
        }"""

text = text.replace(old_get_top, new_get_top)

# 7. Update SongItem class
old_song_item = """    public static class SongItem {
        public String title;
        public String artist;
        public int playCount = 0;
        public long totalDurationSec = 0;

        public SongItem(String title, String artist, long durationSec) {
            this.title = title != null ? title : "";
            this.artist = artist != null ? artist : "";
            this.totalDurationSec = durationSec;
        }

        public SongItem copy() {
            SongItem c = new SongItem(this.title, this.artist, this.totalDurationSec);
            c.playCount = this.playCount;
            return c;
        }
    }"""

new_song_item = """    public static class SongItem {
        public String title;
        public String artist;
        public int playCount = 0;
        public long listenTimeSec = 0;
        public long trackDurationSec = 0;

        public SongItem(String title, String artist, long durationSec) {
            this.title = title != null ? title : "";
            this.artist = artist != null ? artist : "";
            this.trackDurationSec = durationSec;
            this.listenTimeSec = 0;
            this.playCount = 0;
        }

        public SongItem copy() {
            SongItem c = new SongItem(this.title, this.artist, this.trackDurationSec);
            c.playCount = this.playCount;
            c.listenTimeSec = this.listenTimeSec;
            return c;
        }
    }"""

text = text.replace(old_song_item, new_song_item)

# 8. Update StatsTracker: threshold and addTimeDelta
old_tracker_threshold = "private static final long COUNT_TRACK_THRESHOLD_MS = 5000L; // 5 sec to count track play"
new_tracker_threshold = "private static final long COUNT_TRACK_THRESHOLD_MS = 20000L; // 20 sec to count track play"
text = text.replace(old_tracker_threshold, new_tracker_threshold)

old_add_time_delta = """        private void addTimeDelta(long deltaMs) {
            long deltaSec = deltaMs / 1000L;
            if (deltaSec > 0) {
                String today = getTodayDateStr();
                StatsStore.getInstance().addListeningTime(today, deltaSec);
            }

            currentTrackElapsedMs += deltaMs;
            if (currentTrackElapsedMs >= COUNT_TRACK_THRESHOLD_MS && !currentTrackCounted) {
                currentTrackCounted = true;
                String today = getTodayDateStr();
                StatsStore.getInstance().recordTrackPlayed(today, currentTitle, currentArtist, currentDurationSec);
            }
        }"""

new_add_time_delta = """        private void addTimeDelta(long deltaMs) {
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
        }"""

text = text.replace(old_add_time_delta, new_add_time_delta)

# 9. Update format of song item in MusicStatsActivity.updateTopSongs
old_display_count = """                // Play count & duration badge
                TextView countTv = new TextView(context);
                String countStr = s.playCount + (isRu ? " раз" : "x");
                if (s.totalDurationSec > 0) {
                    countStr += " • " + formatTrackDuration(s.totalDurationSec);
                }
                countTv.setText(countStr);"""

new_display_count = """                // Play count & duration badge
                TextView countTv = new TextView(context);
                String countStr;
                if (s.playCount > 0) {
                    countStr = s.playCount + (isRu ? " раз" : "x");
                    if (s.listenTimeSec > 0) {
                        countStr += " • " + formatTrackDuration(s.listenTimeSec);
                    }
                } else {
                    countStr = formatTrackDuration(s.listenTimeSec);
                }
                countTv.setText(countStr);"""

text = text.replace(old_display_count, new_display_count)

with open(path, "w", encoding="utf-8") as f:
    f.write(text)

print("Patch applied to code/java.java")
