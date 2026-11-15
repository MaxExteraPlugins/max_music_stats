import re

java_path = r"code/java.java"
with open(java_path, "r", encoding="utf-8") as f:
    code = f.read()

# 1. Fix ai.listenTimeSec -> ai.totalSeconds
code = code.replace("ai.listenTimeSec += s.listenTimeSec;", "ai.totalSeconds += s.listenTimeSec;")

# 2. Make createCardHeader static in MusicStatsActivity
code = code.replace("private TextView createCardHeader(Context context, String title) {", "public static TextView createCardHeader(Context context, String title) {")

# 3. Fix showArtistStatsDialog to use AlertDialog.Builder instead of BottomSheet.Builder
old_show_artist_start = "public static void showArtistStatsDialog(String artist, Context context) {"
idx_start = code.find(old_show_artist_start)
assert idx_start != -1, "showArtistStatsDialog start not found"

old_show_artist_end = "public static void showTrackStatsDialog("
idx_end = code.find(old_show_artist_end, idx_start)
assert idx_end != -1, "showTrackStatsDialog not found"

new_show_artist_dialog = """public static void showArtistStatsDialog(String artist, Context context) {
        if (context == null || TextUtils.isEmpty(artist)) return;
        try {
            boolean isRu = isRussian();
            AlertDialog.Builder builder = new AlertDialog.Builder(context);
            builder.setTitle(isRu ? "Статистика исполнителя" : "Artist Statistics");

            ScrollView sv = new ScrollView(context);
            LinearLayout l = new LinearLayout(context);
            l.setOrientation(LinearLayout.VERTICAL);
            l.setPadding(AndroidUtilities.dp(20), AndroidUtilities.dp(12), AndroidUtilities.dp(20), AndroidUtilities.dp(16));
            sv.addView(l);

            TextView artistTitle = new TextView(context);
            artistTitle.setText(artist);
            artistTitle.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 20);
            artistTitle.setTypeface(Typeface.DEFAULT_BOLD);
            artistTitle.setTextColor(Theme.getColor(Theme.key_dialogTextBlack));
            l.addView(artistTitle);

            TextView subTitle = new TextView(context);
            subTitle.setText(isRu ? "Общая статистика прослушивания" : "Overall listening statistics");
            subTitle.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13);
            subTitle.setTextColor(Theme.getColor(Theme.key_dialogTextGray));
            subTitle.setPadding(0, AndroidUtilities.dp(2), 0, AndroidUtilities.dp(14));
            l.addView(subTitle);

            StatsStore.ArtistStats stats = StatsStore.getInstance().getArtistStats(artist);

            LinearLayout tilesRow = new LinearLayout(context);
            tilesRow.setOrientation(LinearLayout.HORIZONTAL);

            LinearLayout tile1 = new LinearLayout(context);
            tile1.setOrientation(LinearLayout.VERTICAL);
            tile1.setBackground(createPillDrawable(Theme.getColor(Theme.key_windowBackgroundGray), AndroidUtilities.dp(10)));
            tile1.setPadding(AndroidUtilities.dp(12), AndroidUtilities.dp(10), AndroidUtilities.dp(12), AndroidUtilities.dp(10));
            TextView l1 = new TextView(context);
            l1.setText(isRu ? "Время музыки" : "Listening time");
            l1.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 12);
            l1.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteGrayText));
            tile1.addView(l1);
            TextView v1 = new TextView(context);
            v1.setText(formatDuration(stats.totalListenTimeSec, isRu));
            v1.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 16);
            v1.setTypeface(Typeface.DEFAULT_BOLD);
            v1.setTextColor(Theme.getColor(Theme.key_featuredStickers_addButton));
            tile1.addView(v1);

            LinearLayout tile2 = new LinearLayout(context);
            tile2.setOrientation(LinearLayout.VERTICAL);
            tile2.setBackground(createPillDrawable(Theme.getColor(Theme.key_windowBackgroundGray), AndroidUtilities.dp(10)));
            tile2.setPadding(AndroidUtilities.dp(12), AndroidUtilities.dp(10), AndroidUtilities.dp(12), AndroidUtilities.dp(10));
            TextView l2 = new TextView(context);
            l2.setText(isRu ? "Всего треков" : "Total tracks");
            l2.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 12);
            l2.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteGrayText));
            tile2.addView(l2);
            TextView v2 = new TextView(context);
            v2.setText(String.valueOf(stats.uniqueTracksCount) + (isRu ? " тр." : " tr."));
            v2.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 16);
            v2.setTypeface(Typeface.DEFAULT_BOLD);
            v2.setTextColor(Theme.getColor(Theme.key_dialogTextBlack));
            tile2.addView(v2);

            tilesRow.addView(tile1, new LinearLayout.LayoutParams(0, WC, 1.0f));
            View sp = new View(context);
            tilesRow.addView(sp, LayoutHelper.createLinear(10, MP));
            tilesRow.addView(tile2, new LinearLayout.LayoutParams(0, WC, 1.0f));
            l.addView(tilesRow, LayoutHelper.createLinear(MP, WC, 0, 0, 0, 16));

            TextView topSongsHeader = new TextView(context);
            topSongsHeader.setText(isRu ? "ТОП ПЕСЕН ИСПОЛНИТЕЛЯ" : "TOP SONGS OF ARTIST");
            topSongsHeader.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13);
            topSongsHeader.setTypeface(Typeface.DEFAULT_BOLD);
            topSongsHeader.setTextColor(Theme.getColor(Theme.key_dialogTextGray));
            topSongsHeader.setPadding(0, AndroidUtilities.dp(4), 0, AndroidUtilities.dp(8));
            l.addView(topSongsHeader);

            List<SongItem> songs = StatsStore.getInstance().getTopSongsForArtist(artist, 10);
            if (songs.isEmpty()) {
                TextView empty = new TextView(context);
                empty.setText(isRu ? "Нет прослушанных треков" : "No tracks listened");
                empty.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13);
                empty.setTextColor(Theme.getColor(Theme.key_dialogTextGray));
                l.addView(empty);
            } else {
                for (int i = 0; i < songs.size(); i++) {
                    final SongItem s = songs.get(i);
                    LinearLayout row = new LinearLayout(context);
                    row.setOrientation(LinearLayout.HORIZONTAL);
                    row.setGravity(Gravity.CENTER_VERTICAL);
                    row.setPadding(0, AndroidUtilities.dp(6), 0, AndroidUtilities.dp(6));

                    TextView rank = new TextView(context);
                    rank.setText(String.valueOf(i + 1));
                    rank.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13);
                    rank.setTypeface(Typeface.DEFAULT_BOLD);
                    rank.setTextColor(Theme.getColor(Theme.key_featuredStickers_addButton));
                    rank.setPadding(0, 0, AndroidUtilities.dp(10), 0);
                    row.addView(rank);

                    LinearLayout textCol = new LinearLayout(context);
                    textCol.setOrientation(LinearLayout.VERTICAL);
                    TextView songName = new TextView(context);
                    songName.setText(s.title);
                    songName.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 14);
                    songName.setTextColor(Theme.getColor(Theme.key_dialogTextBlack));
                    textCol.addView(songName);

                    TextView songSub = new TextView(context);
                    songSub.setText(formatDuration(s.listenTimeSec, isRu) + " • " + s.playCount + (isRu ? " просл." : " plays"));
                    songSub.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 12);
                    songSub.setTextColor(Theme.getColor(Theme.key_dialogTextGray));
                    textCol.addView(songSub);

                    row.addView(textCol, new LinearLayout.LayoutParams(0, WC, 1.0f));

                    row.setBackground(Theme.createSelectorDrawable(Theme.getColor(Theme.key_listSelector), 2));
                    row.setOnClickListener(new View.OnClickListener() {
                        @Override
                        public void onClick(View v) {
                            showTrackStatsDialog(s.id, s.title, s.artist, context);
                        }
                    });

                    l.addView(row);
                }
            }

            builder.setView(sv);
            builder.setPositiveButton(isRu ? "Закрыть" : "Close", null);
            builder.show();
        } catch (Throwable t) {
            FileLog.e(t);
        }
    }

    """

code = code[:idx_start] + new_show_artist_dialog + code[idx_end:]

# 4. In ShareStatsActivity, use AlertDialog.OnButtonClickListener
old_button_listener = """                    b.setPositiveButton(isRussian() ? "Сохранить" : "Save", new DialogInterface.OnClickListener() {
                        @Override
                        public void onClick(DialogInterface dialog, int which) {"""

new_button_listener = """                    b.setPositiveButton(isRussian() ? "Сохранить" : "Save", new AlertDialog.OnButtonClickListener() {
                        @Override
                        public void onClick(AlertDialog dialog, int which) {"""

assert old_button_listener in code, "old_button_listener not found"
code = code.replace(old_button_listener, new_button_listener)

with open(java_path, "w", encoding="utf-8") as f:
    f.write(code)

print("Compile fixes applied successfully!")
