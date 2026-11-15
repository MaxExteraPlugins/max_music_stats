with open('code/java.java', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Version
old_v = 'public static final String VERSION = "1.0.6";\n    public static final int VERSION_CODE = 7;'
new_v = 'public static final String VERSION = "1.0.7";\n    public static final int VERSION_CODE = 8;'
assert old_v in content
content = content.replace(old_v, new_v, 1)

# 2. streakSubTv field removal
old_f = '''        private TextView streakCountTv;
        private TextView streakSubTv;
        private LinearLayout streakDaysRow;'''
new_f = '''        private TextView streakCountTv;
        private LinearLayout streakDaysRow;'''
assert old_f in content
content = content.replace(old_f, new_f, 1)

# 3. buildStreakCard streakSubTv removal
old_b = '''            LinearLayout streakRow = new LinearLayout(context);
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
            card.addView(streakRow);'''

new_b = '''            LinearLayout streakRow = new LinearLayout(context);
            streakRow.setOrientation(LinearLayout.HORIZONTAL);
            streakRow.setGravity(Gravity.CENTER_VERTICAL);
            streakRow.setPadding(0, AndroidUtilities.dp(4), 0, AndroidUtilities.dp(12));

            TextView flameTv = new TextView(context);
            flameTv.setText("🔥");
            flameTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 30);
            flameTv.setPadding(0, 0, AndroidUtilities.dp(10), 0);
            streakRow.addView(flameTv);

            streakCountTv = new TextView(context);
            streakCountTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 20);
            streakCountTv.setTypeface(Typeface.DEFAULT_BOLD);
            streakCountTv.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteBlackText));
            streakRow.addView(streakCountTv, LayoutHelper.createLinear(MP, WC));

            card.addView(streakRow);'''

assert old_b in content
content = content.replace(old_b, new_b, 1)

# 4. updateStreakCard
old_u = '''        private void updateStreakCard() {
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
        }'''

new_u = '''        private void updateStreakCard() {
            if (streakCountTv == null || streakDaysRow == null) return;
            boolean isRu = isRussian();
            int streak = StatsStore.getInstance().calculateCurrentStreak();
            streakCountTv.setText(formatStreakDays(streak, isRu));
            populateStreakCircles(streakDaysRow, isRu);
        }'''

assert old_u in content
content = content.replace(old_u, new_u, 1)

# 5. formatArtistSub: " прослыш." -> " прослуш."
old_sub = 'return trkStr + " • " + a.totalTracks + " прослыш.";'
new_sub = 'return trkStr + " • " + a.totalTracks + " прослуш.";'
assert old_sub in content
content = content.replace(old_sub, new_sub, 1)

with open('code/java.java', 'w', encoding='utf-8') as f:
    f.write(content)

print('java.java updated successfully!')
