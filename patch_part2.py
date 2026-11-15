with open('code/java.java', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Update fields in MusicStatsActivity: add streakCountTv, streakSubTv, streakDaysRow, favoriteArtistsContainer, emptyFavoriteArtistsTv
old_fields = '''        private TextView todayTimeTv;
        private TextView todayTracksTv;
        private TextView nowPlayingTv;
        private View nowPlayingBox;

        private StatsChartView chartView;
        private TextView chartSummaryTv;

        private LinearLayout topSongsContainer;
        private TextView emptyTopSongsTv;

        private TextView recordTracksValTv;
        private TextView recordTracksDateTv;
        private TextView recordTimeValTv;
        private TextView recordTimeDateTv;

        private TextView totalTimeValTv;
        private TextView totalTracksValTv;
        private TextView totalDaysValTv;

        private final Handler uiHandler = new Handler(Looper.getMainLooper());
        private final Runnable liveUpdateRunnable = new Runnable() { // from class: com.exteraplugins.music_stats.Main.MusicStatsActivity.1
            @Override
            public void run() {
                if (fragmentView != null && isAttachedToWindow()) {
                    updateLiveStats();
                    uiHandler.postDelayed(this, 1000L);
                }
            }
        };'''

new_fields = '''        private TextView streakCountTv;
        private TextView streakSubTv;
        private LinearLayout streakDaysRow;

        private TextView todayTimeTv;
        private TextView todayTracksTv;
        private TextView nowPlayingTv;
        private View nowPlayingBox;

        private StatsChartView chartView;
        private TextView chartSummaryTv;

        private LinearLayout topSongsContainer;
        private TextView emptyTopSongsTv;

        private LinearLayout favoriteArtistsContainer;
        private TextView emptyFavoriteArtistsTv;

        private TextView recordTracksValTv;
        private TextView recordTracksDateTv;
        private TextView recordTimeValTv;
        private TextView recordTimeDateTv;

        private TextView totalTimeValTv;
        private TextView totalTracksValTv;
        private TextView totalDaysValTv;

        private final Handler uiHandler = new Handler(Looper.getMainLooper());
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
                        updateRecords();
                        updateAllTimeStats();
                    } else {
                        if (nowPlayingBox != null && nowPlayingBox.getVisibility() == View.VISIBLE) {
                            nowPlayingBox.setVisibility(View.GONE);
                        }
                    }
                    uiHandler.postDelayed(this, 1000L);
                }
            }
        };'''

assert old_fields in content, 'old_fields not found'
content = content.replace(old_fields, new_fields, 1)

# 2. In createView, add buildStreakCard and buildFavoriteArtistsCard:
old_cards = '''            // Card 1: Today
            buildTodayCard(context, content);

            // Card 2: Interactive Chart
            buildChartCard(context, content);

            // Card 3: Top Songs of Today
            buildTopSongsCard(context, content);

            // Card 4: Records
            buildRecordsCard(context, content);

            // Card 5: All-time Stats
            buildAllTimeCard(context, content);'''

new_cards = '''            // Card 1: Streak (at the very top)
            buildStreakCard(context, content);

            // Card 2: Today
            buildTodayCard(context, content);

            // Card 3: Interactive Chart
            buildChartCard(context, content);

            // Card 4: Top Songs of Today
            buildTopSongsCard(context, content);

            // Card 5: Favorite Artists of All Time
            buildFavoriteArtistsCard(context, content);

            // Card 6: Records
            buildRecordsCard(context, content);

            // Card 7: All-time Stats
            buildAllTimeCard(context, content);'''

assert old_cards in content, 'old_cards not found'
content = content.replace(old_cards, new_cards, 1)

# 3. Add buildStreakCard and remove emoji from buildTodayCard
streak_and_today = '''        private void buildStreakCard(Context context, LinearLayout parent) {
            LinearLayout card = createCardLayout(context);
            parent.addView(card, LayoutHelper.createLinear(MP, WC, 0, 0, 0, 12));

            TextView header = createCardHeader(context, isRussian() ? "УДАРНЫЙ РЕЖИМ" : "STREAK");
            card.addView(header);

            LinearLayout streakRow = new LinearLayout(context);
            streakRow.setOrientation(LinearLayout.HORIZONTAL);
            streakRow.setGravity(Gravity.CENTER_VERTICAL);
            streakRow.setPadding(0, AndroidUtilities.dp(4), 0, AndroidUtilities.dp(12));

            TextView flameTv = new TextView(context);
            flameTv.setText("🔥");
            flameTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 32);
            flameTv.setPadding(0, 0, AndroidUtilities.dp(10), 0);
            streakRow.addView(flameTv);

            LinearLayout textCol = new LinearLayout(context);
            textCol.setOrientation(LinearLayout.VERTICAL);

            streakCountTv = new TextView(context);
            streakCountTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 20);
            streakCountTv.setTypeface(Typeface.DEFAULT_BOLD);
            streakCountTv.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteBlackText));
            textCol.addView(streakCountTv);

            streakSubTv = new TextView(context);
            streakSubTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 12);
            streakSubTv.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteGrayText));
            textCol.addView(streakSubTv);

            streakRow.addView(textCol, LayoutHelper.createLinear(MP, WC));
            card.addView(streakRow);

            streakDaysRow = new LinearLayout(context);
            streakDaysRow.setOrientation(LinearLayout.HORIZONTAL);
            streakDaysRow.setPadding(0, AndroidUtilities.dp(4), 0, AndroidUtilities.dp(4));
            card.addView(streakDaysRow, LayoutHelper.createLinear(MP, WC));
        }

        private void buildTodayCard(Context context, LinearLayout parent) {
            LinearLayout card = createCardLayout(context);
            parent.addView(card, LayoutHelper.createLinear(MP, WC, 0, 0, 0, 12));

            TextView header = createCardHeader(context, isRussian() ? "СЕГОДНЯ" : "TODAY");
            card.addView(header);

            SimpleDateFormat sdf = new SimpleDateFormat(isRussian() ? "EEEE, d MMMM yyyy г." : "EEEE, MMMM d, yyyy", isRussian() ? Locale.forLanguageTag("ru") : Locale.US);
            TextView dateSub = new TextView(context);
            dateSub.setText(capitalizeFirst(sdf.format(new Date())));
            dateSub.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13);
            dateSub.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteGrayText));
            dateSub.setPadding(0, 0, 0, AndroidUtilities.dp(12));
            card.addView(dateSub);

            // Live Now Playing banner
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
            card.addView(nowPlayingBox, LayoutHelper.createLinear(MP, WC, 0, 0, 0, 10));

            // Two stat columns
            LinearLayout row = new LinearLayout(context);
            row.setOrientation(LinearLayout.HORIZONTAL);

            // Left tile: Time
            LinearLayout timeTile = new LinearLayout(context);
            timeTile.setOrientation(LinearLayout.VERTICAL);
            timeTile.setBackground(createPillDrawable(Theme.getColor(Theme.key_windowBackgroundGray), AndroidUtilities.dp(10)));
            timeTile.setPadding(AndroidUtilities.dp(12), AndroidUtilities.dp(10), AndroidUtilities.dp(12), AndroidUtilities.dp(10));
            TextView timeLabel = new TextView(context);
            timeLabel.setText(isRussian() ? "Время музыки" : "Listening time");
            timeLabel.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 12);
            timeLabel.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteGrayText));
            timeTile.addView(timeLabel);

            todayTimeTv = new TextView(context);
            todayTimeTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 18);
            todayTimeTv.setTypeface(Typeface.DEFAULT_BOLD);
            todayTimeTv.setTextColor(Theme.getColor(Theme.key_featuredStickers_addButton));
            todayTimeTv.setPadding(0, AndroidUtilities.dp(4), 0, 0);
            timeTile.addView(todayTimeTv);

            row.addView(timeTile, new LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1.0f));

            View spacer = new View(context);
            row.addView(spacer, LayoutHelper.createLinear(10, MP));

            // Right tile: Tracks
            LinearLayout tracksTile = new LinearLayout(context);
            tracksTile.setOrientation(LinearLayout.VERTICAL);
            tracksTile.setBackground(createPillDrawable(Theme.getColor(Theme.key_windowBackgroundGray), AndroidUtilities.dp(10)));
            tracksTile.setPadding(AndroidUtilities.dp(12), AndroidUtilities.dp(10), AndroidUtilities.dp(12), AndroidUtilities.dp(10));
            TextView tracksLabel = new TextView(context);
            tracksLabel.setText(isRussian() ? "Прослушано треков" : "Tracks played");
            tracksLabel.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 12);
            tracksLabel.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteGrayText));
            tracksTile.addView(tracksLabel);

            todayTracksTv = new TextView(context);
            todayTracksTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 18);
            todayTracksTv.setTypeface(Typeface.DEFAULT_BOLD);
            todayTracksTv.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteBlackText));
            todayTracksTv.setPadding(0, AndroidUtilities.dp(4), 0, 0);
            tracksTile.addView(todayTracksTv);

            row.addView(tracksTile, new LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1.0f));

            card.addView(row, LayoutHelper.createLinear(MP, WC));
        }'''

old_today = '''        private void buildTodayCard(Context context, LinearLayout parent) {
            LinearLayout card = createCardLayout(context);
            parent.addView(card, LayoutHelper.createLinear(MP, WC, 0, 0, 0, 12));

            TextView header = createCardHeader(context, isRussian() ? "🔥 СЕГОДНЯ" : "🔥 TODAY");
            card.addView(header);

            SimpleDateFormat sdf = new SimpleDateFormat(isRussian() ? "EEEE, d MMMM yyyy г." : "EEEE, MMMM d, yyyy", isRussian() ? Locale.forLanguageTag("ru") : Locale.US);
            TextView dateSub = new TextView(context);
            dateSub.setText(capitalizeFirst(sdf.format(new Date())));
            dateSub.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13);
            dateSub.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteGrayText));
            dateSub.setPadding(0, 0, 0, AndroidUtilities.dp(12));
            card.addView(dateSub);

            // Live Now Playing banner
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
            card.addView(nowPlayingBox, LayoutHelper.createLinear(MP, WC, 0, 0, 0, 10));

            // Two stat columns
            LinearLayout row = new LinearLayout(context);
            row.setOrientation(LinearLayout.HORIZONTAL);

            // Left tile: Time
            LinearLayout timeTile = new LinearLayout(context);
            timeTile.setOrientation(LinearLayout.VERTICAL);
            timeTile.setBackground(createPillDrawable(Theme.getColor(Theme.key_windowBackgroundGray), AndroidUtilities.dp(10)));
            timeTile.setPadding(AndroidUtilities.dp(12), AndroidUtilities.dp(10), AndroidUtilities.dp(12), AndroidUtilities.dp(10));
            TextView timeLabel = new TextView(context);
            timeLabel.setText(isRussian() ? "⏱ Время музыки" : "⏱ Listening time");
            timeLabel.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 12);
            timeLabel.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteGrayText));
            timeTile.addView(timeLabel);

            todayTimeTv = new TextView(context);
            todayTimeTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 18);
            todayTimeTv.setTypeface(Typeface.DEFAULT_BOLD);
            todayTimeTv.setTextColor(Theme.getColor(Theme.key_featuredStickers_addButton));
            todayTimeTv.setPadding(0, AndroidUtilities.dp(4), 0, 0);
            timeTile.addView(todayTimeTv);

            row.addView(timeTile, new LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1.0f));

            View spacer = new View(context);
            row.addView(spacer, LayoutHelper.createLinear(10, MP));

            // Right tile: Tracks
            LinearLayout tracksTile = new LinearLayout(context);
            tracksTile.setOrientation(LinearLayout.VERTICAL);
            tracksTile.setBackground(createPillDrawable(Theme.getColor(Theme.key_windowBackgroundGray), AndroidUtilities.dp(10)));
            tracksTile.setPadding(AndroidUtilities.dp(12), AndroidUtilities.dp(10), AndroidUtilities.dp(12), AndroidUtilities.dp(10));
            TextView tracksLabel = new TextView(context);
            tracksLabel.setText(isRussian() ? "🎵 Прослушано треков" : "🎵 Tracks played");
            tracksLabel.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 12);
            tracksLabel.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteGrayText));
            tracksTile.addView(tracksLabel);

            todayTracksTv = new TextView(context);
            todayTracksTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 18);
            todayTracksTv.setTypeface(Typeface.DEFAULT_BOLD);
            todayTracksTv.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteBlackText));
            todayTracksTv.setPadding(0, AndroidUtilities.dp(4), 0, 0);
            tracksTile.addView(todayTracksTv);

            row.addView(tracksTile, new LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1.0f));

            card.addView(row, LayoutHelper.createLinear(MP, WC));
        }'''

assert old_today in content, 'old_today not found'
content = content.replace(old_today, streak_and_today, 1)

# 4. Remove emoji from buildChartCard:
old_chart_header = 'TextView header = createCardHeader(context, isRussian() ? "📊 ГРАФИК АКТИВНОСТИ" : "📊 ACTIVITY CHART");'
new_chart_header = 'TextView header = createCardHeader(context, isRussian() ? "ГРАФИК АКТИВНОСТИ" : "ACTIVITY CHART");'
assert old_chart_header in content
content = content.replace(old_chart_header, new_chart_header, 1)

old_filter_pills = '''            final TextView btnTime = createFilterPill(context, isRussian() ? "⏱ По времени" : "⏱ By Time");
            final TextView btnTracks = createFilterPill(context, isRussian() ? "🎵 По трекам" : "🎵 By Tracks");'''
new_filter_pills = '''            final TextView btnTime = createFilterPill(context, isRussian() ? "По времени" : "By Time");
            final TextView btnTracks = createFilterPill(context, isRussian() ? "По трекам" : "By Tracks");'''
assert old_filter_pills in content
content = content.replace(old_filter_pills, new_filter_pills, 1)

# 5. Remove emoji from buildTopSongsCard and add buildFavoriteArtistsCard:
old_top_songs = '''        private void buildTopSongsCard(Context context, LinearLayout parent) {
            LinearLayout card = createCardLayout(context);
            parent.addView(card, LayoutHelper.createLinear(MP, WC, 0, 0, 0, 12));

            TextView header = createCardHeader(context, isRussian() ? "🎵 ТОП ПЕСЕН ЗА СЕГОДНЯ" : "🎵 TOP TRACKS TODAY");
            card.addView(header);

            emptyTopSongsTv = new TextView(context);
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

new_top_songs_and_artists = '''        private void buildTopSongsCard(Context context, LinearLayout parent) {
            LinearLayout card = createCardLayout(context);
            parent.addView(card, LayoutHelper.createLinear(MP, WC, 0, 0, 0, 12));

            TextView header = createCardHeader(context, isRussian() ? "ТОП ПЕСЕН ЗА СЕГОДНЯ" : "TOP TRACKS TODAY");
            card.addView(header);

            emptyTopSongsTv = new TextView(context);
            emptyTopSongsTv.setText(isRussian() ? "Сегодня вы еще не слушали музыку.\\nВключите любимый трек в Telegram!" : "No music listened today yet.\\nPlay a song in any chat to start tracking!");
            emptyTopSongsTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13);
            emptyTopSongsTv.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteGrayText));
            emptyTopSongsTv.setGravity(Gravity.CENTER);
            emptyTopSongsTv.setPadding(0, AndroidUtilities.dp(14), 0, AndroidUtilities.dp(14));
            card.addView(emptyTopSongsTv);

            topSongsContainer = new LinearLayout(context);
            topSongsContainer.setOrientation(LinearLayout.VERTICAL);
            card.addView(topSongsContainer, LayoutHelper.createLinear(MP, WC));
        }

        private void buildFavoriteArtistsCard(Context context, LinearLayout parent) {
            LinearLayout card = createCardLayout(context);
            parent.addView(card, LayoutHelper.createLinear(MP, WC, 0, 0, 0, 12));

            TextView header = createCardHeader(context, isRussian() ? "ЛЮБИМЫЕ ИСПОЛНИТЕЛИ" : "FAVORITE ARTISTS");
            card.addView(header);

            emptyFavoriteArtistsTv = new TextView(context);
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

assert old_top_songs in content, 'old_top_songs not found'
content = content.replace(old_top_songs, new_top_songs_and_artists, 1)

# 6. Remove emojis from buildRecordsCard:
old_rec_header = 'TextView header = createCardHeader(context, isRussian() ? "🏆 РЕКОРДЫ ЗА ВСЁ ВРЕМЯ" : "🏆 ALL-TIME RECORDS");'
new_rec_header = 'TextView header = createCardHeader(context, isRussian() ? "РЕКОРДЫ ЗА ВСЁ ВРЕМЯ" : "ALL-TIME RECORDS");'
assert old_rec_header in content
content = content.replace(old_rec_header, new_rec_header, 1)

old_rec1 = 'rec1Title.setText(isRussian() ? "🥇 Максимум прослушанных треков за день" : "🥇 Daily track record");'
new_rec1 = 'rec1Title.setText(isRussian() ? "Максимум прослушанных треков за день" : "Daily track record");'
assert old_rec1 in content
content = content.replace(old_rec1, new_rec1, 1)

old_rec2 = 'rec2Title.setText(isRussian() ? "⏱ Максимум времени музыки за день" : "⏱ Daily listening time record");'
new_rec2 = 'rec2Title.setText(isRussian() ? "Максимум времени музыки за день" : "Daily listening time record");'
assert old_rec2 in content
content = content.replace(old_rec2, new_rec2, 1)

# 7. Remove emoji from buildAllTimeCard:
old_all_header = 'TextView header = createCardHeader(context, isRussian() ? "🌐 ОБЩАЯ СТАТИСТИКА" : "🌐 ALL-TIME TOTALS");'
new_all_header = 'TextView header = createCardHeader(context, isRussian() ? "ОБЩАЯ СТАТИСТИКА" : "ALL-TIME TOTALS");'
assert old_all_header in content
content = content.replace(old_all_header, new_all_header, 1)

# 8. Update refreshAllUI and updateLiveStats (clean play prefix)
old_refresh = '''        private void refreshAllUI() {
            StatsTracker.getInstance().flushActiveTimeToStore();
            updateLiveStats();
            updateChartData();
            updateTopSongs();
            updateRecords();
            updateAllTimeStats();
        }'''

new_refresh = '''        private void refreshAllUI() {
            StatsTracker.getInstance().flushActiveTimeToStore();
            updateStreakCard();
            updateLiveStats();
            updateChartData();
            updateTopSongs();
            updateFavoriteArtists();
            updateRecords();
            updateAllTimeStats();
        }'''

assert old_refresh in content, 'old_refresh not found'
content = content.replace(old_refresh, new_refresh, 1)

old_now_playing = 'nowPlayingTv.setText((isRu ? "▶ Сейчас играет: " : "▶ Now playing: ") + desc);'
new_now_playing = 'nowPlayingTv.setText((isRu ? "Сейчас играет: " : "Now playing: ") + desc);'
assert old_now_playing in content
content = content.replace(old_now_playing, new_now_playing, 1)

# 9. Update updateTopSongs to use SongRowHolder reuse, and add updateStreakCard, populateStreakCircles, updateFavoriteArtists
old_top_songs_impl = '''        private void updateTopSongs() {
            if (topSongsContainer == null) return;
            topSongsContainer.removeAllViews();
            String today = getTodayDateStr();
            DayData td = StatsStore.getInstance().getDayData(today);
            List<SongItem> topSongs = td.getTopSongs(10);
            Context context = topSongsContainer.getContext();
            boolean isRu = isRussian();

            if (topSongs.isEmpty()) {
                emptyTopSongsTv.setVisibility(View.VISIBLE);
                topSongsContainer.setVisibility(View.GONE);
                return;
            }

            emptyTopSongsTv.setVisibility(View.GONE);
            topSongsContainer.setVisibility(View.VISIBLE);

            for (int i = 0; i < topSongs.size(); i++) {
                SongItem s = topSongs.get(i);
                LinearLayout itemRow = new LinearLayout(context);
                itemRow.setOrientation(LinearLayout.HORIZONTAL);
                itemRow.setGravity(Gravity.CENTER_VERTICAL);
                itemRow.setPadding(0, AndroidUtilities.dp(6), 0, AndroidUtilities.dp(6));

                // Rank badge
                TextView rankTv = new TextView(context);
                rankTv.setText(String.valueOf(i + 1));
                rankTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 12);
                rankTv.setTypeface(Typeface.DEFAULT_BOLD);
                rankTv.setGravity(Gravity.CENTER);

                int badgeColor;
                int textColor = Color.WHITE;
                if (i == 0) badgeColor = Color.parseColor("#FFB800"); // Gold
                else if (i == 1) badgeColor = Color.parseColor("#A0A5AD"); // Silver
                else if (i == 2) badgeColor = Color.parseColor("#CD7F32"); // Bronze
                else {
                    badgeColor = Theme.getColor(Theme.key_windowBackgroundGray);
                    textColor = Theme.getColor(Theme.key_windowBackgroundWhiteGrayText);
                }
                rankTv.setBackground(createPillDrawable(badgeColor, AndroidUtilities.dp(12)));
                rankTv.setTextColor(textColor);
                itemRow.addView(rankTv, LayoutHelper.createLinear(24, 24, 0, 0, 10, 0));

                // Title & Artist column
                LinearLayout textCol = new LinearLayout(context);
                textCol.setOrientation(LinearLayout.VERTICAL);

                TextView titleTv = new TextView(context);
                titleTv.setText(s.title);
                titleTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 14);
                titleTv.setTypeface(Typeface.DEFAULT_BOLD);
                titleTv.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteBlackText));
                titleTv.setSingleLine(true);
                titleTv.setEllipsize(TextUtils.TruncateAt.END);
                textCol.addView(titleTv);

                TextView artistTv = new TextView(context);
                artistTv.setText(s.artist);
                artistTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 12);
                artistTv.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteGrayText));
                artistTv.setSingleLine(true);
                artistTv.setEllipsize(TextUtils.TruncateAt.END);
                textCol.addView(artistTv);

                itemRow.addView(textCol, new LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1.0f));

                // Play count & duration badge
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
                countTv.setText(countStr);
                countTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 12);
                countTv.setTextColor(Theme.getColor(Theme.key_featuredStickers_addButton));
                countTv.setTypeface(Typeface.DEFAULT_BOLD);
                countTv.setPadding(AndroidUtilities.dp(8), 0, 0, 0);
                itemRow.addView(countTv);

                topSongsContainer.addView(itemRow);

                if (i < topSongs.size() - 1) {
                    View divider = new View(context);
                    divider.setBackgroundColor(Theme.getColor(Theme.key_divider));
                    topSongsContainer.addView(divider, LayoutHelper.createLinear(MP, 1, 34, 2, 0, 2));
                }
            }
        }'''

new_top_songs_and_helpers = '''        private void updateStreakCard() {
            if (streakCountTv == null || streakDaysRow == null) return;
            boolean isRu = isRussian();
            int streak = StatsStore.getInstance().calculateCurrentStreak();
            streakCountTv.setText(formatStreakDays(streak, isRu));

            String todayStr = getTodayDateStr();
            DayData todayData = StatsStore.getInstance().getDayData(todayStr);
            boolean listenedToday = (todayData != null && (todayData.seconds >= 15 || todayData.tracks > 0));

            if (streakSubTv != null) {
                if (listenedToday) {
                    streakSubTv.setText(isRu ? "Ударный режим активен! Отличная работа!" : "Streak active! Great job!");
                } else if (streak > 0) {
                    streakSubTv.setText(isRu ? "Послушайте музыку сегодня, чтобы продолжить ударный режим!" : "Play a song today to keep your streak going!");
                } else {
                    streakSubTv.setText(isRu ? "Слушайте музыку каждый день для поддержания серии!" : "Listen to music daily to build your streak!");
                }
            }

            populateStreakCircles(streakDaysRow, isRu);
        }

        private void populateStreakCircles(LinearLayout row, boolean isRu) {
            Context context = row.getContext();
            Calendar nowCal = Calendar.getInstance();
            SimpleDateFormat daySdf = new SimpleDateFormat("yyyy-MM-dd", Locale.US);
            String todayStr = daySdf.format(nowCal.getTime());

            int dow = nowCal.get(Calendar.DAY_OF_WEEK);
            int daysFromMonday = (dow == Calendar.SUNDAY) ? 6 : (dow - Calendar.MONDAY);

            Calendar mondayCal = (Calendar) nowCal.clone();
            mondayCal.add(Calendar.DAY_OF_YEAR, -daysFromMonday);

            String[] dayLabelsRu = new String[]{"Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"};
            String[] dayLabelsEn = new String[]{"Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"};

            boolean has7 = (row.getChildCount() == 7);
            if (!has7) {
                row.removeAllViews();
            }

            for (int i = 0; i < 7; i++) {
                Calendar dCal = (Calendar) mondayCal.clone();
                dCal.add(Calendar.DAY_OF_YEAR, i);
                String dStr = daySdf.format(dCal.getTime());

                DayData d = StatsStore.getInstance().getDayData(dStr);
                boolean listened = (d != null && (d.seconds >= 15 || d.tracks > 0));
                boolean isToday = dStr.equals(todayStr);
                boolean isPast = dStr.compareTo(todayStr) < 0;

                String dayLabel = isRu ? dayLabelsRu[i] : dayLabelsEn[i];

                LinearLayout col;
                FrameLayout circleBox;
                TextView circleIconTv;
                TextView dayLabelTv;

                if (!has7) {
                    col = new LinearLayout(context);
                    col.setOrientation(LinearLayout.VERTICAL);
                    col.setGravity(Gravity.CENTER);

                    circleBox = new FrameLayout(context);
                    circleIconTv = new TextView(context);
                    circleIconTv.setGravity(Gravity.CENTER);
                    circleBox.addView(circleIconTv, LayoutHelper.createFrame(MP, MP));

                    col.addView(circleBox, LayoutHelper.createLinear(34, 34, 0, 0, 0, 4));

                    dayLabelTv = new TextView(context);
                    dayLabelTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 11);
                    dayLabelTv.setTypeface(Typeface.DEFAULT_BOLD);
                    dayLabelTv.setGravity(Gravity.CENTER);
                    col.addView(dayLabelTv);

                    row.addView(col, new LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1.0f));
                } else {
                    col = (LinearLayout) row.getChildAt(i);
                    circleBox = (FrameLayout) col.getChildAt(0);
                    circleIconTv = (TextView) circleBox.getChildAt(0);
                    dayLabelTv = (TextView) col.getChildAt(1);
                }

                dayLabelTv.setText(dayLabel);
                if (isToday) {
                    dayLabelTv.setTextColor(Theme.getColor(Theme.key_featuredStickers_addButton));
                } else {
                    dayLabelTv.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteGrayText));
                }

                if (listened) {
                    circleBox.setBackground(createCircleDrawable(Color.parseColor("#FFF3E0"), Color.parseColor("#FF9800"), AndroidUtilities.dp(1.5f)));
                    circleIconTv.setText("🔥");
                    circleIconTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 15);
                    circleIconTv.setTextColor(Color.parseColor("#FF9800"));
                } else if (isPast) {
                    circleBox.setBackground(createCircleDrawable(Color.parseColor("#FFEBEE"), Color.parseColor("#EF9A9A"), AndroidUtilities.dp(1.5f)));
                    circleIconTv.setText("✕");
                    circleIconTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13);
                    circleIconTv.setTypeface(Typeface.DEFAULT_BOLD);
                    circleIconTv.setTextColor(Color.parseColor("#D32F2F"));
                } else if (isToday) {
                    circleBox.setBackground(createCircleDrawable(Color.TRANSPARENT, Theme.getColor(Theme.key_featuredStickers_addButton), AndroidUtilities.dp(2)));
                    circleIconTv.setText("");
                } else {
                    circleBox.setBackground(createCircleDrawable(Color.TRANSPARENT, Theme.getColor(Theme.key_divider), AndroidUtilities.dp(1.5f)));
                    circleIconTv.setText("");
                }
            }
        }

        private void updateTopSongs() {
            if (topSongsContainer == null) return;
            String today = getTodayDateStr();
            DayData td = StatsStore.getInstance().getDayData(today);
            List<SongItem> topSongs = td.getTopSongs(10);
            Context context = topSongsContainer.getContext();
            boolean isRu = isRussian();

            if (topSongs.isEmpty()) {
                emptyTopSongsTv.setVisibility(View.VISIBLE);
                topSongsContainer.setVisibility(View.GONE);
                topSongsContainer.removeAllViews();
                return;
            }

            emptyTopSongsTv.setVisibility(View.GONE);
            topSongsContainer.setVisibility(View.VISIBLE);

            int expectedCount = topSongs.size() + (topSongs.size() - 1);
            if (topSongsContainer.getChildCount() == expectedCount) {
                boolean canReuse = true;
                for (int i = 0; i < topSongs.size(); i++) {
                    View row = topSongsContainer.getChildAt(i * 2);
                    SongRowHolder holder = (row != null && row.getTag() instanceof SongRowHolder) ? (SongRowHolder) row.getTag() : null;
                    if (holder == null || !holder.title.equals(topSongs.get(i).title) || !holder.artist.equals(topSongs.get(i).artist)) {
                        canReuse = false;
                        break;
                    }
                }
                if (canReuse) {
                    for (int i = 0; i < topSongs.size(); i++) {
                        SongItem s = topSongs.get(i);
                        View row = topSongsContainer.getChildAt(i * 2);
                        SongRowHolder holder = (SongRowHolder) row.getTag();
                        holder.countTv.setText(formatSongSub(s, isRu));
                    }
                    return;
                }
            }

            topSongsContainer.removeAllViews();
            for (int i = 0; i < topSongs.size(); i++) {
                SongItem s = topSongs.get(i);
                LinearLayout itemRow = new LinearLayout(context);
                itemRow.setOrientation(LinearLayout.HORIZONTAL);
                itemRow.setGravity(Gravity.CENTER_VERTICAL);
                itemRow.setPadding(0, AndroidUtilities.dp(6), 0, AndroidUtilities.dp(6));

                // Rank badge
                TextView rankTv = new TextView(context);
                rankTv.setText(String.valueOf(i + 1));
                rankTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 12);
                rankTv.setTypeface(Typeface.DEFAULT_BOLD);
                rankTv.setGravity(Gravity.CENTER);

                int badgeColor;
                int textColor = Color.WHITE;
                if (i == 0) badgeColor = Color.parseColor("#FFB800"); // Gold
                else if (i == 1) badgeColor = Color.parseColor("#A0A5AD"); // Silver
                else if (i == 2) badgeColor = Color.parseColor("#CD7F32"); // Bronze
                else {
                    badgeColor = Theme.getColor(Theme.key_windowBackgroundGray);
                    textColor = Theme.getColor(Theme.key_windowBackgroundWhiteGrayText);
                }
                rankTv.setBackground(createPillDrawable(badgeColor, AndroidUtilities.dp(12)));
                rankTv.setTextColor(textColor);
                itemRow.addView(rankTv, LayoutHelper.createLinear(24, 24, 0, 0, 10, 0));

                // Title & Artist column
                LinearLayout textCol = new LinearLayout(context);
                textCol.setOrientation(LinearLayout.VERTICAL);

                TextView titleTv = new TextView(context);
                titleTv.setText(s.title);
                titleTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 14);
                titleTv.setTypeface(Typeface.DEFAULT_BOLD);
                titleTv.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteBlackText));
                titleTv.setSingleLine(true);
                titleTv.setEllipsize(TextUtils.TruncateAt.END);
                textCol.addView(titleTv);

                TextView artistTv = new TextView(context);
                artistTv.setText(s.artist);
                artistTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 12);
                artistTv.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteGrayText));
                artistTv.setSingleLine(true);
                artistTv.setEllipsize(TextUtils.TruncateAt.END);
                textCol.addView(artistTv);

                itemRow.addView(textCol, new LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1.0f));

                // Play count & duration badge
                TextView countTv = new TextView(context);
                countTv.setText(formatSongSub(s, isRu));
                countTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 12);
                countTv.setTextColor(Theme.getColor(Theme.key_featuredStickers_addButton));
                countTv.setTypeface(Typeface.DEFAULT_BOLD);
                countTv.setPadding(AndroidUtilities.dp(8), 0, 0, 0);
                itemRow.addView(countTv);

                itemRow.setTag(new SongRowHolder(s.title, s.artist, countTv));
                topSongsContainer.addView(itemRow);

                if (i < topSongs.size() - 1) {
                    View divider = new View(context);
                    divider.setBackgroundColor(Theme.getColor(Theme.key_divider));
                    topSongsContainer.addView(divider, LayoutHelper.createLinear(MP, 1, 34, 2, 0, 2));
                }
            }
        }

        private static String formatSongSub(SongItem s, boolean isRu) {
            if (s.playCount > 0) {
                String str = s.playCount + (isRu ? " раз" : "x");
                if (s.listenTimeSec > 0) {
                    str += " • " + formatTrackDuration(s.listenTimeSec);
                }
                return str;
            }
            return formatTrackDuration(s.listenTimeSec);
        }

        private void updateFavoriteArtists() {
            if (favoriteArtistsContainer == null) return;
            List<ArtistItem> artists = StatsStore.getInstance().getTopArtists(10);
            Context context = favoriteArtistsContainer.getContext();
            boolean isRu = isRussian();

            if (artists.isEmpty()) {
                emptyFavoriteArtistsTv.setVisibility(View.VISIBLE);
                favoriteArtistsContainer.setVisibility(View.GONE);
                favoriteArtistsContainer.removeAllViews();
                return;
            }

            emptyFavoriteArtistsTv.setVisibility(View.GONE);
            favoriteArtistsContainer.setVisibility(View.VISIBLE);

            int expectedCount = artists.size() + (artists.size() - 1);
            if (favoriteArtistsContainer.getChildCount() == expectedCount) {
                boolean canReuse = true;
                for (int i = 0; i < artists.size(); i++) {
                    View row = favoriteArtistsContainer.getChildAt(i * 2);
                    ArtistRowHolder holder = (row != null && row.getTag() instanceof ArtistRowHolder) ? (ArtistRowHolder) row.getTag() : null;
                    if (holder == null || !holder.artist.equals(artists.get(i).artist)) {
                        canReuse = false;
                        break;
                    }
                }
                if (canReuse) {
                    for (int i = 0; i < artists.size(); i++) {
                        ArtistItem a = artists.get(i);
                        View row = favoriteArtistsContainer.getChildAt(i * 2);
                        ArtistRowHolder holder = (ArtistRowHolder) row.getTag();
                        holder.timeTv.setText(formatDuration(a.totalSeconds, isRu));
                        holder.countTv.setText(formatArtistSub(a, isRu));
                    }
                    return;
                }
            }

            favoriteArtistsContainer.removeAllViews();
            for (int i = 0; i < artists.size(); i++) {
                ArtistItem a = artists.get(i);
                LinearLayout itemRow = new LinearLayout(context);
                itemRow.setOrientation(LinearLayout.HORIZONTAL);
                itemRow.setGravity(Gravity.CENTER_VERTICAL);
                itemRow.setPadding(0, AndroidUtilities.dp(6), 0, AndroidUtilities.dp(6));

                // Rank badge
                TextView rankTv = new TextView(context);
                rankTv.setText(String.valueOf(i + 1));
                rankTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 12);
                rankTv.setTypeface(Typeface.DEFAULT_BOLD);
                rankTv.setGravity(Gravity.CENTER);

                int badgeColor;
                int textColor = Color.WHITE;
                if (i == 0) badgeColor = Color.parseColor("#FFB800"); // Gold
                else if (i == 1) badgeColor = Color.parseColor("#A0A5AD"); // Silver
                else if (i == 2) badgeColor = Color.parseColor("#CD7F32"); // Bronze
                else {
                    badgeColor = Theme.getColor(Theme.key_windowBackgroundGray);
                    textColor = Theme.getColor(Theme.key_windowBackgroundWhiteGrayText);
                }
                rankTv.setBackground(createPillDrawable(badgeColor, AndroidUtilities.dp(12)));
                rankTv.setTextColor(textColor);
                itemRow.addView(rankTv, LayoutHelper.createLinear(24, 24, 0, 0, 10, 0));

                // Name & sub column
                LinearLayout textCol = new LinearLayout(context);
                textCol.setOrientation(LinearLayout.VERTICAL);

                TextView nameTv = new TextView(context);
                nameTv.setText(a.artist);
                nameTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 14);
                nameTv.setTypeface(Typeface.DEFAULT_BOLD);
                nameTv.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteBlackText));
                nameTv.setSingleLine(true);
                nameTv.setEllipsize(TextUtils.TruncateAt.END);
                textCol.addView(nameTv);

                TextView countTv = new TextView(context);
                countTv.setText(formatArtistSub(a, isRu));
                countTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 12);
                countTv.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteGrayText));
                countTv.setSingleLine(true);
                countTv.setEllipsize(TextUtils.TruncateAt.END);
                textCol.addView(countTv);

                itemRow.addView(textCol, new LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1.0f));

                // Total listening time badge
                TextView timeTv = new TextView(context);
                timeTv.setText(formatDuration(a.totalSeconds, isRu));
                timeTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13);
                timeTv.setTextColor(Theme.getColor(Theme.key_featuredStickers_addButton));
                timeTv.setTypeface(Typeface.DEFAULT_BOLD);
                timeTv.setPadding(AndroidUtilities.dp(8), 0, 0, 0);
                itemRow.addView(timeTv);

                itemRow.setTag(new ArtistRowHolder(a.artist, timeTv, countTv));
                favoriteArtistsContainer.addView(itemRow);

                if (i < artists.size() - 1) {
                    View divider = new View(context);
                    divider.setBackgroundColor(Theme.getColor(Theme.key_divider));
                    favoriteArtistsContainer.addView(divider, LayoutHelper.createLinear(MP, 1, 34, 2, 0, 2));
                }
            }
        }

        private static String formatArtistSub(ArtistItem a, boolean isRu) {
            int trackCount = a.songsCount;
            if (isRu) {
                String trkStr = formatTracksCount(trackCount, true);
                if (a.totalTracks > 0) {
                    return trkStr + " • " + a.totalTracks + " прослыш.";
                }
                return trkStr;
            } else {
                String trkStr = formatTracksCount(trackCount, false);
                if (a.totalTracks > 0) {
                    return trkStr + " • " + a.totalTracks + " plays";
                }
                return trkStr;
            }
        }'''

assert old_top_songs_impl in content, 'old_top_songs_impl not found'
content = content.replace(old_top_songs_impl, new_top_songs_and_helpers, 1)

# 10. Add helper classes and methods: SongRowHolder, ArtistRowHolder, formatStreakDays, createCircleDrawable
anchor_end = '''    public static GradientDrawable createPillDrawable(int color, int radiusPx) {
        GradientDrawable gd = new GradientDrawable();
        gd.setColor(color);
        gd.setCornerRadius(radiusPx);
        return gd;
    }
}'''

new_end = '''    public static GradientDrawable createPillDrawable(int color, int radiusPx) {
        GradientDrawable gd = new GradientDrawable();
        gd.setColor(color);
        gd.setCornerRadius(radiusPx);
        return gd;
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
        final TextView countTv;

        SongRowHolder(String title, String artist, TextView countTv) {
            this.title = title;
            this.artist = artist;
            this.countTv = countTv;
        }
    }

    private static class ArtistRowHolder {
        final String artist;
        final TextView timeTv;
        final TextView countTv;

        ArtistRowHolder(String artist, TextView timeTv, TextView countTv) {
            this.artist = artist;
            this.timeTv = timeTv;
            this.countTv = countTv;
        }
    }
}'''

assert anchor_end in content, 'anchor_end not found'
content = content.replace(anchor_end, new_end, 1)

with open('code/java.java', 'w', encoding='utf-8') as f:
    f.write(content)

print('Part 2 updated successfully!')
