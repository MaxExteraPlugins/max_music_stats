# -*- coding: utf-8 -*-
import re

# =========================================================================
# 1. PATCH code/java.java
# =========================================================================
with open('code/java.java', 'r', encoding='utf-8') as f:
    j = f.read()

# Fields in MusicStatsActivity
old_act_fields = '''        private LinearLayout topSongsContainer;
        private TextView emptyTopSongsTv;
        private TextView showAllSongsBtn;

        private LinearLayout favoriteArtistsContainer;
        private TextView emptyFavoriteArtistsTv;
        private TextView showAllArtistsBtn;'''

new_act_fields = '''        private static final int SONGS_TAB_TODAY = 0;
        private static final int SONGS_TAB_ALL_TIME = 1;
        private int selectedSongsTab = SONGS_TAB_TODAY;
        private TextView btnSongToday;
        private TextView btnSongAllTime;

        private static final int ARTISTS_TAB_MONTH = 0;
        private static final int ARTISTS_TAB_ALL_TIME = 1;
        private int selectedArtistsTab = ARTISTS_TAB_MONTH;
        private TextView btnArtistMonth;
        private TextView btnArtistAllTime;

        private LinearLayout topSongsContainer;
        private TextView emptyTopSongsTv;
        private TextView showAllSongsBtn;

        private LinearLayout favoriteArtistsContainer;
        private TextView emptyFavoriteArtistsTv;
        private TextView showAllArtistsBtn;'''

if old_act_fields in j:
    j = j.replace(old_act_fields, new_act_fields)
    print("Replaced MusicStatsActivity fields")
else:
    print("WARNING: old_act_fields not found")

# buildTopSongsCard
old_build_top_songs = '''        private void buildTopSongsCard(Context context, LinearLayout parent) {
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

new_build_top_songs = '''        private void buildTopSongsCard(Context context, LinearLayout parent) {
            LinearLayout card = createCardLayout(context);
            parent.addView(card, LayoutHelper.createLinear(MP, WC, 0, 0, 0, 12));

            TextView header = createCardHeader(context, isRussian() ? "ТОП ПЕСЕН" : "TOP TRACKS");
            card.addView(header);

            LinearLayout tabRow = new LinearLayout(context);
            tabRow.setOrientation(LinearLayout.HORIZONTAL);
            card.addView(tabRow, LayoutHelper.createLinear(MP, WC, 0, 0, 0, 10));

            btnSongToday = createFilterPill(context, isRussian() ? "За сегодня" : "Today");
            btnSongAllTime = createFilterPill(context, isRussian() ? "За все время" : "All time");
            tabRow.addView(btnSongToday, new LinearLayout.LayoutParams(0, AndroidUtilities.dp(30), 1.0f));
            tabRow.addView(btnSongAllTime, new LinearLayout.LayoutParams(0, AndroidUtilities.dp(30), 1.0f));

            final Runnable updateSongPills = new Runnable() {
                @Override
                public void run() {
                    applyPillStyle(btnSongToday, selectedSongsTab == SONGS_TAB_TODAY);
                    applyPillStyle(btnSongAllTime, selectedSongsTab == SONGS_TAB_ALL_TIME);
                    updateTopSongs();
                }
            };

            btnSongToday.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    selectedSongsTab = SONGS_TAB_TODAY;
                    updateSongPills.run();
                }
            });
            btnSongAllTime.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    selectedSongsTab = SONGS_TAB_ALL_TIME;
                    updateSongPills.run();
                }
            });

            emptyTopSongsTv = new TextView(context);
            emptyTopSongsTv.setText(isRussian() ? "Пока нет прослушанных треков." : "No tracks listened yet.");
            emptyTopSongsTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13);
            emptyTopSongsTv.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteGrayText));
            emptyTopSongsTv.setGravity(Gravity.CENTER);
            emptyTopSongsTv.setPadding(0, AndroidUtilities.dp(14), 0, AndroidUtilities.dp(14));
            card.addView(emptyTopSongsTv);

            topSongsContainer = new LinearLayout(context);
            topSongsContainer.setOrientation(LinearLayout.VERTICAL);
            card.addView(topSongsContainer, LayoutHelper.createLinear(MP, WC));

            showAllSongsBtn = new TextView(context);
            showAllSongsBtn.setText(isRussian() ? "Полный список →" : "Full list →");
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

            applyPillStyle(btnSongToday, true);
            applyPillStyle(btnSongAllTime, false);
        }'''

if old_build_top_songs in j:
    j = j.replace(old_build_top_songs, new_build_top_songs)
    print("Replaced buildTopSongsCard")
else:
    print("WARNING: old_build_top_songs not found")

# buildFavoriteArtistsCard
old_build_artists = '''        private void buildFavoriteArtistsCard(Context context, LinearLayout parent) {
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

new_build_artists = '''        private void buildFavoriteArtistsCard(Context context, LinearLayout parent) {
            LinearLayout card = createCardLayout(context);
            parent.addView(card, LayoutHelper.createLinear(MP, WC, 0, 0, 0, 12));

            TextView header = createCardHeader(context, isRussian() ? "ЛЮБИМЫЕ ИСПОЛНИТЕЛИ" : "FAVORITE ARTISTS");
            card.addView(header);

            LinearLayout tabRow = new LinearLayout(context);
            tabRow.setOrientation(LinearLayout.HORIZONTAL);
            card.addView(tabRow, LayoutHelper.createLinear(MP, WC, 0, 0, 0, 10));

            btnArtistMonth = createFilterPill(context, isRussian() ? "За месяц" : "This month");
            btnArtistAllTime = createFilterPill(context, isRussian() ? "За все время" : "All time");
            tabRow.addView(btnArtistMonth, new LinearLayout.LayoutParams(0, AndroidUtilities.dp(30), 1.0f));
            tabRow.addView(btnArtistAllTime, new LinearLayout.LayoutParams(0, AndroidUtilities.dp(30), 1.0f));

            final Runnable updateArtistPills = new Runnable() {
                @Override
                public void run() {
                    applyPillStyle(btnArtistMonth, selectedArtistsTab == ARTISTS_TAB_MONTH);
                    applyPillStyle(btnArtistAllTime, selectedArtistsTab == ARTISTS_TAB_ALL_TIME);
                    updateFavoriteArtists();
                }
            };

            btnArtistMonth.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    selectedArtistsTab = ARTISTS_TAB_MONTH;
                    updateArtistPills.run();
                }
            });
            btnArtistAllTime.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    selectedArtistsTab = ARTISTS_TAB_ALL_TIME;
                    updateArtistPills.run();
                }
            });

            emptyFavoriteArtistsTv = new TextView(context);
            emptyFavoriteArtistsTv.setText(isRussian() ? "Пока нет данных об исполнителях." : "No artist statistics yet.");
            emptyFavoriteArtistsTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13);
            emptyFavoriteArtistsTv.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteGrayText));
            emptyFavoriteArtistsTv.setGravity(Gravity.CENTER);
            emptyFavoriteArtistsTv.setPadding(0, AndroidUtilities.dp(14), 0, AndroidUtilities.dp(14));
            card.addView(emptyFavoriteArtistsTv);

            favoriteArtistsContainer = new LinearLayout(context);
            favoriteArtistsContainer.setOrientation(LinearLayout.VERTICAL);
            card.addView(favoriteArtistsContainer, LayoutHelper.createLinear(MP, WC));

            showAllArtistsBtn = new TextView(context);
            showAllArtistsBtn.setText(isRussian() ? "Полный список →" : "Full list →");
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

            applyPillStyle(btnArtistMonth, true);
            applyPillStyle(btnArtistAllTime, false);
        }'''

if old_build_artists in j:
    j = j.replace(old_build_artists, new_build_artists)
    print("Replaced buildFavoriteArtistsCard")
else:
    print("WARNING: old_build_artists not found")

# updateTopSongs in MusicStatsActivity
old_update_songs = '''        private void updateTopSongs() {
            if (topSongsContainer == null) return;
            String today = getTodayDateStr();
            DayData td = StatsStore.getInstance().getDayData(today);
            List<SongItem> topSongs = td.getTopSongs(10);
            Context context = topSongsContainer.getContext();
            boolean isRu = isRussian();

            if (topSongs.isEmpty()) {
                emptyTopSongsTv.setVisibility(View.VISIBLE);
                topSongsContainer.setVisibility(View.GONE);
                if (showAllSongsBtn != null) showAllSongsBtn.setVisibility(View.GONE);
                topSongsContainer.removeAllViews();
                return;
            }
            if (showAllSongsBtn != null) {
                showAllSongsBtn.setVisibility(td.songs.size() > 5 ? View.VISIBLE : View.GONE);
            }'''

new_update_songs = '''        private void updateTopSongs() {
            if (topSongsContainer == null) return;
            Context context = topSongsContainer.getContext();
            boolean isRu = isRussian();

            List<SongItem> topSongs;
            int totalCount;
            if (selectedSongsTab == SONGS_TAB_TODAY) {
                String today = getTodayDateStr();
                DayData td = StatsStore.getInstance().getDayData(today);
                topSongs = td.getTopSongs(5);
                totalCount = td.songs.size();
            } else {
                topSongs = StatsStore.getInstance().getTopSongsAllTime(5);
                totalCount = StatsStore.getInstance().getTopSongsAllTime(-1).size();
            }

            if (topSongs.isEmpty()) {
                emptyTopSongsTv.setVisibility(View.VISIBLE);
                topSongsContainer.setVisibility(View.GONE);
                if (showAllSongsBtn != null) showAllSongsBtn.setVisibility(View.GONE);
                topSongsContainer.removeAllViews();
                return;
            }
            if (showAllSongsBtn != null) {
                showAllSongsBtn.setText(isRu ? "Полный список →" : "Full list →");
                showAllSongsBtn.setVisibility(totalCount > 5 ? View.VISIBLE : View.GONE);
            }'''

if old_update_songs in j:
    j = j.replace(old_update_songs, new_update_songs)
    print("Replaced updateTopSongs")
else:
    print("WARNING: old_update_songs not found")

# updateFavoriteArtists in MusicStatsActivity
old_update_artists = '''        private void updateFavoriteArtists() {
            if (favoriteArtistsContainer == null) return;
            List<ArtistItem> artists = StatsStore.getInstance().getTopArtists(10);
            Context context = favoriteArtistsContainer.getContext();
            boolean isRu = isRussian();

            if (artists.isEmpty()) {
                emptyFavoriteArtistsTv.setVisibility(View.VISIBLE);
                favoriteArtistsContainer.setVisibility(View.GONE);
                if (showAllArtistsBtn != null) showAllArtistsBtn.setVisibility(View.GONE);
                favoriteArtistsContainer.removeAllViews();
                return;
            }
            if (showAllArtistsBtn != null) {
                showAllArtistsBtn.setVisibility(artists.size() > 5 ? View.VISIBLE : View.GONE);
            }'''

new_update_artists = '''        private void updateFavoriteArtists() {
            if (favoriteArtistsContainer == null) return;
            Context context = favoriteArtistsContainer.getContext();
            boolean isRu = isRussian();

            List<ArtistItem> artists;
            int totalCount;
            if (selectedArtistsTab == ARTISTS_TAB_MONTH) {
                Calendar nowCal = Calendar.getInstance();
                artists = StatsStore.getInstance().getTopArtistsForMonth(nowCal.get(Calendar.YEAR), nowCal.get(Calendar.MONTH), 5);
                totalCount = StatsStore.getInstance().getTopArtistsForMonth(nowCal.get(Calendar.YEAR), nowCal.get(Calendar.MONTH), -1).size();
            } else {
                artists = StatsStore.getInstance().getTopArtists(5);
                totalCount = StatsStore.getInstance().getTopArtists(-1).size();
            }

            if (artists.isEmpty()) {
                emptyFavoriteArtistsTv.setVisibility(View.VISIBLE);
                favoriteArtistsContainer.setVisibility(View.GONE);
                if (showAllArtistsBtn != null) showAllArtistsBtn.setVisibility(View.GONE);
                favoriteArtistsContainer.removeAllViews();
                return;
            }
            if (showAllArtistsBtn != null) {
                showAllArtistsBtn.setText(isRu ? "Полный список →" : "Full list →");
                showAllArtistsBtn.setVisibility(totalCount > 5 ? View.VISIBLE : View.GONE);
            }'''

if old_update_artists in j:
    j = j.replace(old_update_artists, new_update_artists)
    print("Replaced updateFavoriteArtists")
else:
    print("WARNING: old_update_artists not found")

# Replace FullTopSongsActivity with tabbed version
old_full_songs_regex = r'public static class FullTopSongsActivity extends BaseFragment \{[\s\S]*?\n    \}'

new_full_songs = '''public static class FullTopSongsActivity extends BaseFragment {
        private int selectedTab = 0; // 0 = today, 1 = all time
        private LinearLayout card;
        private LinearLayout songsContainer;
        private TextView emptyTv;
        private TextView btnToday;
        private TextView btnAllTime;

        @Override
        public View createView(final Context context) {
            if (actionBar == null) {
                actionBar = createActionBar(context);
            }
            actionBar.setBackButtonDrawable(new BackDrawable(false));
            actionBar.setTitle(isRussian() ? "Топ песен" : "Top Tracks");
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

            card = new LinearLayout(context);
            card.setOrientation(LinearLayout.VERTICAL);
            card.setBackground(Theme.createRoundRectDrawable(AndroidUtilities.dp(14), Theme.getColor(Theme.key_windowBackgroundWhite)));
            card.setPadding(AndroidUtilities.dp(14), AndroidUtilities.dp(14), AndroidUtilities.dp(14), AndroidUtilities.dp(14));
            content.addView(card, LayoutHelper.createLinear(MP, WC));

            LinearLayout tabRow = new LinearLayout(context);
            tabRow.setOrientation(LinearLayout.HORIZONTAL);
            card.addView(tabRow, LayoutHelper.createLinear(MP, WC, 0, 0, 0, 12));

            btnToday = createFilterPill(context, isRussian() ? "За сегодня" : "Today");
            btnAllTime = createFilterPill(context, isRussian() ? "За все время" : "All time");
            tabRow.addView(btnToday, new LinearLayout.LayoutParams(0, AndroidUtilities.dp(30), 1.0f));
            tabRow.addView(btnAllTime, new LinearLayout.LayoutParams(0, AndroidUtilities.dp(30), 1.0f));

            emptyTv = new TextView(context);
            emptyTv.setText(isRussian() ? "Пока нет прослушанных треков." : "No tracks listened yet.");
            emptyTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 14);
            emptyTv.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteGrayText));
            emptyTv.setGravity(Gravity.CENTER);
            emptyTv.setPadding(0, AndroidUtilities.dp(24), 0, AndroidUtilities.dp(24));
            card.addView(emptyTv);

            songsContainer = new LinearLayout(context);
            songsContainer.setOrientation(LinearLayout.VERTICAL);
            card.addView(songsContainer, LayoutHelper.createLinear(MP, WC));

            final Runnable updateList = new Runnable() {
                @Override
                public void run() {
                    applyPillStyle(btnToday, selectedTab == 0);
                    applyPillStyle(btnAllTime, selectedTab == 1);
                    songsContainer.removeAllViews();

                    List<SongItem> songs;
                    if (selectedTab == 0) {
                        String today = getTodayDateStr();
                        DayData td = StatsStore.getInstance().getDayData(today);
                        songs = td.getTopSongs(-1);
                    } else {
                        songs = StatsStore.getInstance().getTopSongsAllTime(-1);
                    }

                    boolean isRu = isRussian();
                    if (songs.isEmpty()) {
                        emptyTv.setVisibility(View.VISIBLE);
                        songsContainer.setVisibility(View.GONE);
                    } else {
                        emptyTv.setVisibility(View.GONE);
                        songsContainer.setVisibility(View.VISIBLE);

                        for (int i = 0; i < songs.size(); i++) {
                            final SongItem s = songs.get(i);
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
                            badgeTv.setText(MusicStatsActivity.formatSongSub(s, isRu));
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

                            songsContainer.addView(row);

                            if (i < songs.size() - 1) {
                                View divider = new View(context);
                                divider.setBackgroundColor(Theme.getColor(Theme.key_divider));
                                songsContainer.addView(divider, LayoutHelper.createLinear(MP, 1, 34, 2, 0, 2));
                            }
                        }
                    }
                }
            };

            btnToday.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    selectedTab = 0;
                    updateList.run();
                }
            });
            btnAllTime.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    selectedTab = 1;
                    updateList.run();
                }
            });

            updateList.run();
            return fragmentView;
        }
    }'''

j = re.sub(r'public static class FullTopSongsActivity extends BaseFragment \{[\s\S]*?\n    \}', new_full_songs, j, count=1)
print("Replaced FullTopSongsActivity")

# Replace FullTopArtistsActivity with month switcher version
new_full_artists = '''public static class FullTopArtistsActivity extends BaseFragment {
        private final Calendar selectedMonthCal = Calendar.getInstance();
        private TextView monthTitleTv;
        private TextView btnPrevMonth;
        private TextView btnNextMonth;
        private LinearLayout artistsContainer;
        private TextView emptyTv;

        @Override
        public View createView(final Context context) {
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

            // Month navigation card
            LinearLayout monthNavCard = new LinearLayout(context);
            monthNavCard.setOrientation(LinearLayout.HORIZONTAL);
            monthNavCard.setGravity(Gravity.CENTER_VERTICAL);
            monthNavCard.setBackground(Theme.createRoundRectDrawable(AndroidUtilities.dp(14), Theme.getColor(Theme.key_windowBackgroundWhite)));
            monthNavCard.setPadding(AndroidUtilities.dp(8), AndroidUtilities.dp(8), AndroidUtilities.dp(8), AndroidUtilities.dp(8));
            content.addView(monthNavCard, LayoutHelper.createLinear(MP, WC, 0, 0, 0, 12));

            btnPrevMonth = new TextView(context);
            btnPrevMonth.setText("‹");
            btnPrevMonth.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 24);
            btnPrevMonth.setTypeface(Typeface.DEFAULT_BOLD);
            btnPrevMonth.setTextColor(Theme.getColor(Theme.key_featuredStickers_addButton));
            btnPrevMonth.setGravity(Gravity.CENTER);
            btnPrevMonth.setBackground(Theme.createSimpleSelectorRoundRectDrawable(AndroidUtilities.dp(20), Color.TRANSPARENT, Theme.getColor(Theme.key_listSelector)));
            monthNavCard.addView(btnPrevMonth, LayoutHelper.createLinear(40, 40));

            monthTitleTv = new TextView(context);
            monthTitleTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 16);
            monthTitleTv.setTypeface(Typeface.DEFAULT_BOLD);
            monthTitleTv.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteBlackText));
            monthTitleTv.setGravity(Gravity.CENTER);
            monthNavCard.addView(monthTitleTv, new LinearLayout.LayoutParams(0, WC, 1.0f));

            btnNextMonth = new TextView(context);
            btnNextMonth.setText("›");
            btnNextMonth.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 24);
            btnNextMonth.setTypeface(Typeface.DEFAULT_BOLD);
            btnNextMonth.setTextColor(Theme.getColor(Theme.key_featuredStickers_addButton));
            btnNextMonth.setGravity(Gravity.CENTER);
            btnNextMonth.setBackground(Theme.createSimpleSelectorRoundRectDrawable(AndroidUtilities.dp(20), Color.TRANSPARENT, Theme.getColor(Theme.key_listSelector)));
            monthNavCard.addView(btnNextMonth, LayoutHelper.createLinear(40, 40));

            // Artists list card
            LinearLayout card = new LinearLayout(context);
            card.setOrientation(LinearLayout.VERTICAL);
            card.setBackground(Theme.createRoundRectDrawable(AndroidUtilities.dp(14), Theme.getColor(Theme.key_windowBackgroundWhite)));
            card.setPadding(AndroidUtilities.dp(14), AndroidUtilities.dp(14), AndroidUtilities.dp(14), AndroidUtilities.dp(14));
            content.addView(card, LayoutHelper.createLinear(MP, WC));

            emptyTv = new TextView(context);
            emptyTv.setText(isRussian() ? "Пока нет данных за этот месяц." : "No statistics for this month.");
            emptyTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 14);
            emptyTv.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteGrayText));
            emptyTv.setGravity(Gravity.CENTER);
            emptyTv.setPadding(0, AndroidUtilities.dp(24), 0, AndroidUtilities.dp(24));
            card.addView(emptyTv);

            artistsContainer = new LinearLayout(context);
            artistsContainer.setOrientation(LinearLayout.VERTICAL);
            card.addView(artistsContainer, LayoutHelper.createLinear(MP, WC));

            final Runnable updateMonthView = new Runnable() {
                @Override
                public void run() {
                    boolean isRu = isRussian();
                    Calendar nowCal = Calendar.getInstance();
                    boolean isCurrentMonth = (selectedMonthCal.get(Calendar.YEAR) == nowCal.get(Calendar.YEAR) && selectedMonthCal.get(Calendar.MONTH) == nowCal.get(Calendar.MONTH));
                    boolean isFutureMonth = (selectedMonthCal.compareTo(nowCal) > 0);

                    if (isCurrentMonth || isFutureMonth) {
                        btnNextMonth.setEnabled(false);
                        btnNextMonth.setAlpha(0.3f);
                    } else {
                        btnNextMonth.setEnabled(true);
                        btnNextMonth.setAlpha(1.0f);
                    }

                    SimpleDateFormat sdf = new SimpleDateFormat(isRu ? "LLLL yyyy" : "MMMM yyyy", isRu ? Locale.forLanguageTag("ru") : Locale.US);
                    monthTitleTv.setText(capitalizeFirst(sdf.format(selectedMonthCal.getTime())));

                    artistsContainer.removeAllViews();
                    List<ArtistItem> artists = StatsStore.getInstance().getTopArtistsForMonth(selectedMonthCal.get(Calendar.YEAR), selectedMonthCal.get(Calendar.MONTH), -1);

                    if (artists.isEmpty()) {
                        emptyTv.setVisibility(View.VISIBLE);
                        artistsContainer.setVisibility(View.GONE);
                    } else {
                        emptyTv.setVisibility(View.GONE);
                        artistsContainer.setVisibility(View.VISIBLE);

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
                            countTv.setText(MusicStatsActivity.formatArtistSub(a, isRu));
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

                            artistsContainer.addView(row);

                            if (i < artists.size() - 1) {
                                View divider = new View(context);
                                divider.setBackgroundColor(Theme.getColor(Theme.key_divider));
                                artistsContainer.addView(divider, LayoutHelper.createLinear(MP, 1, 34, 2, 0, 2));
                            }
                        }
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

            updateMonthView.run();
            return fragmentView;
        }
    }'''

j = re.sub(r'public static class FullTopArtistsActivity extends BaseFragment \{[\s\S]*?\n    \}', new_full_artists, j, count=1)
print("Replaced FullTopArtistsActivity")

with open('code/java.java', 'w', encoding='utf-8') as f:
    f.write(j)

print("Saved code/java.java successfully!")
