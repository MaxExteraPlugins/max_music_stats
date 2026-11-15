import sys

with open('code/java.java', 'r', encoding='utf-8') as f:
    text = f.read()

# Let's see the end of java.java
# We will append CardDrawer, CardPreviewView, and ShareStatsActivity right before the last closing brace of Main class
last_brace_index = text.rfind('}')
assert last_brace_index != -1

new_classes = '''
    // =========================================================================
    // CardDrawer: High-resolution vector renderer for shareable cards
    // =========================================================================
    public static class CardDrawer {
        public static final int TYPE_STREAK = 0;
        public static final int TYPE_OVERVIEW = 1;
        public static final int TYPE_TOP_SONGS = 2;
        public static final int TYPE_TOP_ARTISTS = 3;
        public static final int TYPE_WEEKLY = 4;

        public void draw(Canvas canvas, int width, int height, boolean isDark, int cardType, int subOption, boolean isRu) {
            drawBackground(canvas, width, height, isDark);
            String badgeText;
            switch (cardType) {
                case TYPE_STREAK:
                    badgeText = isRu ? "🔥 УДАРНЫЙ РЕЖИМ" : "🔥 STREAK";
                    break;
                case TYPE_TOP_SONGS:
                    badgeText = isRu ? "🎵 ТОП ПЕСЕН" : "🎵 TOP TRACKS";
                    break;
                case TYPE_TOP_ARTISTS:
                    badgeText = isRu ? "🎤 ИСПОЛНИТЕЛИ" : "🎤 TOP ARTISTS";
                    break;
                case TYPE_WEEKLY:
                    badgeText = isRu ? "📈 АКТИВНОСТЬ" : "📈 ACTIVITY";
                    break;
                case TYPE_OVERVIEW:
                default:
                    badgeText = isRu ? "📊 ОБЗОР МУЗЫКИ" : "📊 MUSIC OVERVIEW";
                    break;
            }
            drawHeader(canvas, width, isDark, badgeText, isRu);
            drawFooter(canvas, width, height, isDark, isRu);

            switch (cardType) {
                case TYPE_STREAK:
                    drawStreak(canvas, width, height, isDark, isRu);
                    break;
                case TYPE_TOP_SONGS:
                    drawTopSongs(canvas, width, height, isDark, subOption, isRu);
                    break;
                case TYPE_TOP_ARTISTS:
                    drawTopArtists(canvas, width, height, isDark, subOption, isRu);
                    break;
                case TYPE_WEEKLY:
                    drawWeekly(canvas, width, height, isDark, isRu);
                    break;
                case TYPE_OVERVIEW:
                default:
                    drawOverview(canvas, width, height, isDark, isRu);
                    break;
            }
        }

        private void drawBackground(Canvas canvas, int width, int height, boolean isDark) {
            Paint bgPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            int[] gradColors = isDark 
                ? new int[]{0xFF0B0F19, 0xFF151528, 0xFF1D1435}
                : new int[]{0xFFF8FAFC, 0xFFF1F5F9, 0xFFEDE9FE};
            bgPaint.setShader(new LinearGradient(0, 0, width * 0.5f, height, gradColors, null, Shader.TileMode.CLAMP));
            RectF cardRect = new RectF(0, 0, width, height);
            canvas.drawRoundRect(cardRect, 56, 56, bgPaint);

            Paint glowPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            glowPaint.setColor(isDark ? 0x228B5CF6 : 0x1A8B5CF6);
            canvas.drawCircle(width - 80, 160, 320, glowPaint);

            glowPaint.setColor(isDark ? 0x1A38BDF8 : 0x140284C7);
            canvas.drawCircle(100, height - 180, 360, glowPaint);

            Paint borderPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            borderPaint.setStyle(Paint.Style.STROKE);
            borderPaint.setStrokeWidth(3f);
            borderPaint.setColor(isDark ? 0x26FFFFFF : 0x1F000000);
            canvas.drawRoundRect(cardRect, 56, 56, borderPaint);
        }

        private void drawHeader(Canvas canvas, int width, boolean isDark, String badgeText, boolean isRu) {
            Paint badgeTextPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            badgeTextPaint.setTextSize(26);
            badgeTextPaint.setTypeface(Typeface.DEFAULT_BOLD);
            badgeTextPaint.setColor(isDark ? 0xFFC084FC : 0xFF7C3AED);

            float tw = badgeTextPaint.measureText(badgeText);
            float bw = tw + 44;
            RectF badgeRect = new RectF(70, 70, 70 + bw, 126);

            Paint badgeBg = new Paint(Paint.ANTI_ALIAS_FLAG);
            badgeBg.setColor(isDark ? 0x338B5CF6 : 0x267C3AED);
            canvas.drawRoundRect(badgeRect, 28, 28, badgeBg);

            canvas.drawText(badgeText, 70 + 22, 107, badgeTextPaint);

            Paint brandPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            brandPaint.setTextSize(26);
            brandPaint.setTypeface(Typeface.DEFAULT_BOLD);
            brandPaint.setColor(isDark ? 0x8094A3B8 : 0x8064748B);
            brandPaint.setTextAlign(Paint.Align.RIGHT);
            canvas.drawText("Music Stats • Telegram", width - 70, 106, brandPaint);
        }

        private void drawFooter(Canvas canvas, int width, int height, boolean isDark, boolean isRu) {
            Paint divPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            divPaint.setColor(isDark ? 0x1FFFFFFF : 0x1F000000);
            divPaint.setStrokeWidth(2f);
            canvas.drawLine(70, 1240, width - 70, 1240, divPaint);

            Paint textPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            textPaint.setTextSize(24);
            textPaint.setColor(isDark ? 0x8094A3B8 : 0x8064748B);
            canvas.drawText(isRu ? "Статистика прослушивания" : "Listening Statistics", 70, 1290, textPaint);

            SimpleDateFormat sdf = new SimpleDateFormat(isRu ? "d MMMM yyyy г." : "MMMM d, yyyy", isRu ? Locale.forLanguageTag("ru") : Locale.US);
            String dateStr = sdf.format(new Date());
            textPaint.setTextAlign(Paint.Align.RIGHT);
            canvas.drawText(dateStr, width - 70, 1290, textPaint);
        }

        private void drawStreak(Canvas canvas, int width, int height, boolean isDark, boolean isRu) {
            int streak = StatsStore.getInstance().calculateCurrentStreak();

            Paint heroBg = new Paint(Paint.ANTI_ALIAS_FLAG);
            heroBg.setColor(isDark ? 0x2EF59E0B : 0x22F59E0B);
            canvas.drawCircle(540, 360, 120, heroBg);

            Paint heroBorder = new Paint(Paint.ANTI_ALIAS_FLAG);
            heroBorder.setStyle(Paint.Style.STROKE);
            heroBorder.setStrokeWidth(3f);
            heroBorder.setColor(0x80F59E0B);
            canvas.drawCircle(540, 360, 120, heroBorder);

            Paint flamePaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            flamePaint.setTextSize(110);
            flamePaint.setTextAlign(Paint.Align.CENTER);
            canvas.drawText("🔥", 540, 400, flamePaint);

            Paint numPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            numPaint.setTextSize(130);
            numPaint.setTypeface(Typeface.DEFAULT_BOLD);
            numPaint.setColor(0xFFF59E0B);
            numPaint.setTextAlign(Paint.Align.CENTER);
            canvas.drawText(String.valueOf(streak), 540, 560, numPaint);

            Paint titlePaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            titlePaint.setTextSize(38);
            titlePaint.setTypeface(Typeface.DEFAULT_BOLD);
            titlePaint.setColor(isDark ? 0xFFFFFFFF : 0xFF0F172A);
            titlePaint.setTextAlign(Paint.Align.CENTER);
            canvas.drawText(MusicStatsActivity.formatStreakDays(streak, isRu).toUpperCase(), 540, 625, titlePaint);

            Paint subPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            subPaint.setTextSize(26);
            subPaint.setColor(isDark ? 0x9994A3B8 : 0x9964748B);
            subPaint.setTextAlign(Paint.Align.CENTER);
            canvas.drawText(isRu ? "Музыка каждый день без перерывов!" : "Music non-stop every single day!", 540, 675, subPaint);

            RectF cardRect = new RectF(70, 740, width - 70, 1170);
            Paint cardPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            cardPaint.setColor(isDark ? 0x331E293B : 0x80FFFFFF);
            canvas.drawRoundRect(cardRect, 36, 36, cardPaint);

            Paint cardBorder = new Paint(Paint.ANTI_ALIAS_FLAG);
            cardBorder.setStyle(Paint.Style.STROKE);
            cardBorder.setStrokeWidth(2f);
            cardBorder.setColor(isDark ? 0x1FFFFFFF : 0x1F000000);
            canvas.drawRoundRect(cardRect, 36, 36, cardBorder);

            Paint headerPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            headerPaint.setTextSize(24);
            headerPaint.setTypeface(Typeface.DEFAULT_BOLD);
            headerPaint.setColor(isDark ? 0x9994A3B8 : 0x9964748B);
            headerPaint.setTextAlign(Paint.Align.CENTER);
            canvas.drawText(isRu ? "АКТИВНОСТЬ НА ЭТОЙ НЕДЕЛЕ" : "THIS WEEK'S ACTIVITY", 540, 810, headerPaint);

            Calendar nowCal = Calendar.getInstance();
            SimpleDateFormat daySdf = new SimpleDateFormat("yyyy-MM-dd", Locale.US);
            String todayStr = daySdf.format(nowCal.getTime());

            int dow = nowCal.get(Calendar.DAY_OF_WEEK);
            int daysFromMonday = (dow == Calendar.SUNDAY) ? 6 : (dow - Calendar.MONDAY);
            Calendar mondayCal = (Calendar) nowCal.clone();
            mondayCal.add(Calendar.DAY_OF_YEAR, -daysFromMonday);

            String[] dayLabelsRu = new String[]{"ПН", "ВТ", "СР", "ЧТ", "ПТ", "СБ", "ВС"};
            String[] dayLabelsEn = new String[]{"MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"};

            Paint circlePaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            Paint circleTextPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            circleTextPaint.setTextAlign(Paint.Align.CENTER);
            circleTextPaint.setTypeface(Typeface.DEFAULT_BOLD);

            Paint labelPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            labelPaint.setTextSize(26);
            labelPaint.setTypeface(Typeface.DEFAULT_BOLD);
            labelPaint.setTextAlign(Paint.Align.CENTER);
            labelPaint.setColor(isDark ? 0xCCFFFFFF : 0xCC0F172A);

            for (int i = 0; i < 7; i++) {
                Calendar dCal = (Calendar) mondayCal.clone();
                dCal.add(Calendar.DAY_OF_YEAR, i);
                String dStr = daySdf.format(dCal.getTime());

                DayData d = StatsStore.getInstance().getDayData(dStr);
                boolean listened = (d != null && (d.seconds >= 15 || d.tracks > 0));
                boolean isToday = dStr.equals(todayStr);
                boolean isPast = dStr.compareTo(todayStr) < 0;

                float cx = 140 + i * ((width - 280) / 6.0f);
                float cy = 930;
                float r = 42;

                if (listened) {
                    circlePaint.setStyle(Paint.Style.FILL);
                    circlePaint.setColor(0xFFF59E0B);
                    canvas.drawCircle(cx, cy, r, circlePaint);

                    circleTextPaint.setTextSize(36);
                    canvas.drawText("🔥", cx, cy + 13, circleTextPaint);
                } else if (isPast) {
                    circlePaint.setStyle(Paint.Style.FILL);
                    circlePaint.setColor(isDark ? 0x2EEF4444 : 0x22EF4444);
                    canvas.drawCircle(cx, cy, r, circlePaint);

                    circlePaint.setStyle(Paint.Style.STROKE);
                    circlePaint.setStrokeWidth(2f);
                    circlePaint.setColor(0x80EF4444);
                    canvas.drawCircle(cx, cy, r, circlePaint);

                    circleTextPaint.setTextSize(32);
                    circleTextPaint.setColor(0xFFEF4444);
                    canvas.drawText("✕", cx, cy + 11, circleTextPaint);
                } else {
                    circlePaint.setStyle(Paint.Style.STROKE);
                    circlePaint.setStrokeWidth(2.5f);
                    circlePaint.setColor(isDark ? 0x4094A3B8 : 0x4064748B);
                    canvas.drawCircle(cx, cy, r, circlePaint);

                    if (isToday) {
                        circlePaint.setStyle(Paint.Style.FILL);
                        circlePaint.setColor(isDark ? 0x208B5CF6 : 0x207C3AED);
                        canvas.drawCircle(cx, cy, r - 3, circlePaint);
                    }
                }

                String lbl = isRu ? dayLabelsRu[i] : dayLabelsEn[i];
                canvas.drawText(lbl, cx, cy + 76, labelPaint);
            }

            Paint tipPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            tipPaint.setTextSize(24);
            tipPaint.setColor(isDark ? 0x8094A3B8 : 0x8064748B);
            tipPaint.setTextAlign(Paint.Align.CENTER);
            canvas.drawText(isRu ? "🔥 Серия продолжается! Слушайте любимую музыку" : "🔥 Keep listening to extend your streak", 540, 1115, tipPaint);
        }

        private void drawOverview(Canvas canvas, int width, int height, boolean isDark, boolean isRu) {
            long totalSec = StatsStore.getInstance().getTotalSeconds();
            int totalTrk = StatsStore.getInstance().getTotalTracks();
            int streak = StatsStore.getInstance().calculateCurrentStreak();
            long maxDaySec = StatsStore.getInstance().getMaxDaySeconds();

            Paint titlePaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            titlePaint.setTextSize(48);
            titlePaint.setTypeface(Typeface.DEFAULT_BOLD);
            titlePaint.setColor(isDark ? 0xFFFFFFFF : 0xFF0F172A);
            canvas.drawText(isRu ? "📊 ОБЗОР МУЗЫКИ" : "📊 MUSIC OVERVIEW", 70, 230, titlePaint);

            Paint subPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            subPaint.setTextSize(26);
            subPaint.setColor(isDark ? 0x9994A3B8 : 0x9964748B);
            canvas.drawText(isRu ? "Вся статистика вашего прослушивания в Telegram" : "Your all-time Telegram listening statistics", 70, 275, subPaint);

            float colW = (width - 140 - 24) / 2.0f;
            float rowH = 250;
            float r1Top = 320;
            float r2Top = r1Top + rowH + 24;

            drawOverviewTile(canvas, 70, r1Top, colW, rowH, isDark, "⏱️ " + (isRu ? "ВРЕМЯ" : "TIME"), formatDuration(totalSec, isRu), isRu ? "чистого звучания" : "listening time", 0xFF8B5CF6);
            drawOverviewTile(canvas, 70 + colW + 24, r1Top, colW, rowH, isDark, "🎵 " + (isRu ? "ТРЕКИ" : "TRACKS"), String.valueOf(totalTrk), isRu ? "завершено треков" : "tracks completed", 0xFF38BDF8);
            drawOverviewTile(canvas, 70, r2Top, colW, rowH, isDark, "🔥 " + (isRu ? "УДАРНЫЙ РЕЖИМ" : "STREAK"), streak + (isRu ? " дн." : " days"), isRu ? "дней подряд" : "days in a row", 0xFFF59E0B);
            drawOverviewTile(canvas, 70 + colW + 24, r2Top, colW, rowH, isDark, "🏆 " + (isRu ? "РЕКОРД ДНЯ" : "RECORD DAY"), formatDuration(maxDaySec, isRu), isRu ? "максимум за сутки" : "best single day", 0xFFEC4899);

            RectF featRect = new RectF(70, r2Top + rowH + 30, width - 70, 1180);
            Paint featBg = new Paint(Paint.ANTI_ALIAS_FLAG);
            featBg.setColor(isDark ? 0x331E293B : 0x80FFFFFF);
            canvas.drawRoundRect(featRect, 32, 32, featBg);

            Paint featBorder = new Paint(Paint.ANTI_ALIAS_FLAG);
            featBorder.setStyle(Paint.Style.STROKE);
            featBorder.setStrokeWidth(2f);
            featBorder.setColor(isDark ? 0x1FFFFFFF : 0x1F000000);
            canvas.drawRoundRect(featRect, 32, 32, featBorder);

            Paint fHeaderPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            fHeaderPaint.setTextSize(24);
            fHeaderPaint.setTypeface(Typeface.DEFAULT_BOLD);
            fHeaderPaint.setColor(isDark ? 0xFFC084FC : 0xFF7C3AED);
            canvas.drawText(isRu ? "⭐ ЛЮБИМЫЕ ЗА ВСЕ ВРЕМЯ" : "⭐ ALL-TIME FAVORITES", 110, featRect.top + 55, fHeaderPaint);

            List<SongItem> topSongs = StatsStore.getInstance().getTopSongsAllTime(1);
            List<ArtistItem> topArtists = StatsStore.getInstance().getTopArtists(1);

            Paint itemTitlePaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            itemTitlePaint.setTextSize(30);
            itemTitlePaint.setTypeface(Typeface.DEFAULT_BOLD);
            itemTitlePaint.setColor(isDark ? 0xFFFFFFFF : 0xFF0F172A);

            Paint itemSubPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            itemSubPaint.setTextSize(24);
            itemSubPaint.setColor(isDark ? 0x9994A3B8 : 0x9964748B);

            if (!topSongs.isEmpty()) {
                SongItem s = topSongs.get(0);
                String songText = truncateText("🎵 " + s.title + " — " + s.artist, itemTitlePaint, width - 220);
                canvas.drawText(songText, 110, featRect.top + 115, itemTitlePaint);
                String sub = (isRu ? "Прослушан: " : "Listened: ") + s.playCount + (isRu ? " раз • " : " times • ") + formatTrackDuration(s.listenTimeSec);
                canvas.drawText(sub, 110, featRect.top + 155, itemSubPaint);
            }

            if (!topArtists.isEmpty()) {
                ArtistItem a = topArtists.get(0);
                String artistText = truncateText("🎤 " + a.artist, itemTitlePaint, width - 220);
                canvas.drawText(artistText, 110, featRect.top + 215, itemTitlePaint);
                String sub = (isRu ? "Всего треков: " : "Total tracks: ") + a.totalTracks + " • " + formatDuration(a.totalSeconds, isRu);
                canvas.drawText(sub, 110, featRect.top + 255, itemSubPaint);
            }
        }

        private void drawOverviewTile(Canvas canvas, float x, float y, float w, float h, boolean isDark, String title, String val, String sub, int accentColor) {
            RectF rect = new RectF(x, y, x + w, y + h);
            Paint bg = new Paint(Paint.ANTI_ALIAS_FLAG);
            bg.setColor(isDark ? 0x331E293B : 0x80FFFFFF);
            canvas.drawRoundRect(rect, 28, 28, bg);

            Paint border = new Paint(Paint.ANTI_ALIAS_FLAG);
            border.setStyle(Paint.Style.STROKE);
            border.setStrokeWidth(2f);
            border.setColor(isDark ? 0x1FFFFFFF : 0x1F000000);
            canvas.drawRoundRect(rect, 28, 28, border);

            Paint tPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            tPaint.setTextSize(22);
            tPaint.setTypeface(Typeface.DEFAULT_BOLD);
            tPaint.setColor(isDark ? 0x9994A3B8 : 0x9964748B);
            canvas.drawText(title, x + 26, y + 50, tPaint);

            Paint vPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            vPaint.setTextSize(44);
            vPaint.setTypeface(Typeface.DEFAULT_BOLD);
            vPaint.setColor(accentColor);
            String truncVal = truncateText(val, vPaint, w - 52);
            canvas.drawText(truncVal, x + 26, y + 130, vPaint);

            Paint sPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            sPaint.setTextSize(22);
            sPaint.setColor(isDark ? 0x8094A3B8 : 0x8064748B);
            canvas.drawText(sub, x + 26, y + 185, sPaint);
        }

        private void drawTopSongs(Canvas canvas, int width, int height, boolean isDark, int subOption, boolean isRu) {
            Paint titlePaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            titlePaint.setTextSize(48);
            titlePaint.setTypeface(Typeface.DEFAULT_BOLD);
            titlePaint.setColor(isDark ? 0xFFFFFFFF : 0xFF0F172A);
            canvas.drawText(isRu ? "🎵 ТОП ПЕСЕН" : "🎵 TOP TRACKS", 70, 220, titlePaint);

            Paint subPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            subPaint.setTextSize(26);
            subPaint.setColor(isDark ? 0x9994A3B8 : 0x9964748B);
            String subtitle = (subOption == 0)
                ? (isRu ? "Самые прослушиваемые треки за сегодня" : "Most listened tracks today")
                : (isRu ? "Самые прослушиваемые треки за все время" : "Most listened tracks all-time");
            canvas.drawText(subtitle, 70, 265, subPaint);

            List<SongItem> songs;
            if (subOption == 0) {
                songs = StatsStore.getInstance().getDayData(getTodayDateStr()).getTopSongs(5);
            } else {
                songs = StatsStore.getInstance().getTopSongsAllTime(5);
            }

            if (songs == null || songs.isEmpty()) {
                Paint emptyPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
                emptyPaint.setTextSize(32);
                emptyPaint.setColor(isDark ? 0x8094A3B8 : 0x8064748B);
                emptyPaint.setTextAlign(Paint.Align.CENTER);
                canvas.drawText(isRu ? "Пока нет данных о прослушанных треках." : "No listened tracks data yet.", 540, 650, emptyPaint);
                return;
            }

            Paint cardBg = new Paint(Paint.ANTI_ALIAS_FLAG);
            cardBg.setColor(isDark ? 0x331E293B : 0x80FFFFFF);

            Paint cardBorder = new Paint(Paint.ANTI_ALIAS_FLAG);
            cardBorder.setStyle(Paint.Style.STROKE);
            cardBorder.setStrokeWidth(2f);
            cardBorder.setColor(isDark ? 0x1FFFFFFF : 0x1F000000);

            Paint songTitlePaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            songTitlePaint.setTextSize(32);
            songTitlePaint.setTypeface(Typeface.DEFAULT_BOLD);
            songTitlePaint.setColor(isDark ? 0xFFFFFFFF : 0xFF0F172A);

            Paint artistPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            artistPaint.setTextSize(24);
            artistPaint.setColor(isDark ? 0x9994A3B8 : 0x9964748B);

            Paint badgePaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            badgePaint.setTextSize(26);
            badgePaint.setTypeface(Typeface.DEFAULT_BOLD);
            badgePaint.setColor(isDark ? 0xFFC084FC : 0xFF7C3AED);
            badgePaint.setTextAlign(Paint.Align.RIGHT);

            Paint rankBg = new Paint(Paint.ANTI_ALIAS_FLAG);
            Paint rankText = new Paint(Paint.ANTI_ALIAS_FLAG);
            rankText.setTextSize(28);
            rankText.setTypeface(Typeface.DEFAULT_BOLD);
            rankText.setTextAlign(Paint.Align.CENTER);
            rankText.setColor(0xFFFFFFFF);

            int count = Math.min(5, songs.size());
            for (int i = 0; i < count; i++) {
                SongItem s = songs.get(i);
                float y = 310 + i * 175;
                RectF r = new RectF(70, y, width - 70, y + 155);
                canvas.drawRoundRect(r, 26, 26, cardBg);
                canvas.drawRoundRect(r, 26, 26, cardBorder);

                int rankColor;
                if (i == 0) rankColor = 0xFFF59E0B;
                else if (i == 1) rankColor = 0xFF94A3B8;
                else if (i == 2) rankColor = 0xFFD97706;
                else rankColor = isDark ? 0xFF475569 : 0xFF64748B;

                rankBg.setColor(rankColor);
                canvas.drawCircle(135, y + 77, 34, rankBg);
                canvas.drawText(String.valueOf(i + 1), 135, y + 87, rankText);

                String tStr = truncateText(s.title, songTitlePaint, 520);
                canvas.drawText(tStr, 195, y + 65, songTitlePaint);

                String aStr = truncateText(s.artist, artistPaint, 520);
                canvas.drawText(aStr, 195, y + 115, artistPaint);

                String sub = MusicStatsActivity.formatSongSub(s, isRu);
                canvas.drawText(sub, width - 105, y + 88, badgePaint);
            }
        }

        private void drawTopArtists(Canvas canvas, int width, int height, boolean isDark, int subOption, boolean isRu) {
            Paint titlePaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            titlePaint.setTextSize(48);
            titlePaint.setTypeface(Typeface.DEFAULT_BOLD);
            titlePaint.setColor(isDark ? 0xFFFFFFFF : 0xFF0F172A);
            canvas.drawText(isRu ? "🎤 ЛЮБИМЫЕ ИСПОЛНИТЕЛИ" : "🎤 TOP ARTISTS", 70, 220, titlePaint);

            Paint subPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            subPaint.setTextSize(26);
            subPaint.setColor(isDark ? 0x9994A3B8 : 0x9964748B);
            String subtitle = (subOption == 0)
                ? (isRu ? "Топ исполнителей за текущий месяц" : "Top artists this month")
                : (isRu ? "Топ исполнителей за все время" : "Top artists all-time");
            canvas.drawText(subtitle, 70, 265, subPaint);

            List<ArtistItem> artists;
            if (subOption == 0) {
                Calendar c = Calendar.getInstance();
                artists = StatsStore.getInstance().getTopArtistsForMonth(c.get(Calendar.YEAR), c.get(Calendar.MONTH), 5);
            } else {
                artists = StatsStore.getInstance().getTopArtists(5);
            }

            if (artists == null || artists.isEmpty()) {
                Paint emptyPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
                emptyPaint.setTextSize(32);
                emptyPaint.setColor(isDark ? 0x8094A3B8 : 0x8064748B);
                emptyPaint.setTextAlign(Paint.Align.CENTER);
                canvas.drawText(isRu ? "Пока нет данных об исполнителях." : "No artist data yet.", 540, 650, emptyPaint);
                return;
            }

            Paint cardBg = new Paint(Paint.ANTI_ALIAS_FLAG);
            cardBg.setColor(isDark ? 0x331E293B : 0x80FFFFFF);

            Paint cardBorder = new Paint(Paint.ANTI_ALIAS_FLAG);
            cardBorder.setStyle(Paint.Style.STROKE);
            cardBorder.setStrokeWidth(2f);
            cardBorder.setColor(isDark ? 0x1FFFFFFF : 0x1F000000);

            Paint artistNamePaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            artistNamePaint.setTextSize(34);
            artistNamePaint.setTypeface(Typeface.DEFAULT_BOLD);
            artistNamePaint.setColor(isDark ? 0xFFFFFFFF : 0xFF0F172A);

            Paint badgePaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            badgePaint.setTextSize(26);
            badgePaint.setTypeface(Typeface.DEFAULT_BOLD);
            badgePaint.setColor(isDark ? 0xFFC084FC : 0xFF7C3AED);
            badgePaint.setTextAlign(Paint.Align.RIGHT);

            Paint rankBg = new Paint(Paint.ANTI_ALIAS_FLAG);
            Paint rankText = new Paint(Paint.ANTI_ALIAS_FLAG);
            rankText.setTextSize(28);
            rankText.setTypeface(Typeface.DEFAULT_BOLD);
            rankText.setTextAlign(Paint.Align.CENTER);
            rankText.setColor(0xFFFFFFFF);

            int count = Math.min(5, artists.size());
            for (int i = 0; i < count; i++) {
                ArtistItem a = artists.get(i);
                float y = 310 + i * 175;
                RectF r = new RectF(70, y, width - 70, y + 155);
                canvas.drawRoundRect(r, 26, 26, cardBg);
                canvas.drawRoundRect(r, 26, 26, cardBorder);

                int rankColor;
                if (i == 0) rankColor = 0xFFF59E0B;
                else if (i == 1) rankColor = 0xFF94A3B8;
                else if (i == 2) rankColor = 0xFFD97706;
                else rankColor = isDark ? 0xFF475569 : 0xFF64748B;

                rankBg.setColor(rankColor);
                canvas.drawCircle(135, y + 77, 34, rankBg);
                canvas.drawText(String.valueOf(i + 1), 135, y + 87, rankText);

                String aStr = truncateText(a.artist, artistNamePaint, 480);
                canvas.drawText(aStr, 195, y + 88, artistNamePaint);

                String sub = MusicStatsActivity.formatArtistSub(a, isRu) + " • " + formatDuration(a.totalSeconds, isRu);
                canvas.drawText(sub, width - 105, y + 88, badgePaint);
            }
        }

        private void drawWeekly(Canvas canvas, int width, int height, boolean isDark, boolean isRu) {
            Paint titlePaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            titlePaint.setTextSize(48);
            titlePaint.setTypeface(Typeface.DEFAULT_BOLD);
            titlePaint.setColor(isDark ? 0xFFFFFFFF : 0xFF0F172A);
            canvas.drawText(isRu ? "📈 АКТИВНОСТЬ ЗА НЕДЕЛЮ" : "📈 WEEKLY ACTIVITY", 70, 220, titlePaint);

            Calendar nowCal = Calendar.getInstance();
            SimpleDateFormat daySdf = new SimpleDateFormat("yyyy-MM-dd", Locale.US);
            String todayStr = daySdf.format(nowCal.getTime());

            int dow = nowCal.get(Calendar.DAY_OF_WEEK);
            int daysFromMonday = (dow == Calendar.SUNDAY) ? 6 : (dow - Calendar.MONDAY);
            Calendar mondayCal = (Calendar) nowCal.clone();
            mondayCal.add(Calendar.DAY_OF_YEAR, -daysFromMonday);

            String[] dayLabelsRu = new String[]{"ПН", "ВТ", "СР", "ЧТ", "ПТ", "СБ", "ВС"};
            String[] dayLabelsEn = new String[]{"MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"};
            String[] fullDaysRu = new String[]{"Понедельник", "Вторник", "Среда", "Четверг", "Пятница", "Суббота", "Воскресенье"};
            String[] fullDaysEn = new String[]{"Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"};

            long totalWeekSec = 0;
            long maxDaySec = 0;
            int bestDayIdx = 0;
            long[] daySecs = new long[7];
            int[] dayNums = new int[7];

            for (int i = 0; i < 7; i++) {
                Calendar dCal = (Calendar) mondayCal.clone();
                dCal.add(Calendar.DAY_OF_YEAR, i);
                dayNums[i] = dCal.get(Calendar.DAY_OF_MONTH);
                String dStr = daySdf.format(dCal.getTime());
                DayData d = StatsStore.getInstance().getDayData(dStr);
                long s = d != null ? d.seconds : 0L;
                daySecs[i] = s;
                totalWeekSec += s;
                if (s > maxDaySec) {
                    maxDaySec = s;
                    bestDayIdx = i;
                }
            }
            long avgDaySec = totalWeekSec / 7L;

            Paint subPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            subPaint.setTextSize(26);
            subPaint.setColor(isDark ? 0x9994A3B8 : 0x9964748B);
            String subtitle = (isRu ? "Всего: " : "Total: ") + formatDuration(totalWeekSec, isRu)
                + (isRu ? " • В среднем: " : " • Avg: ") + formatDuration(avgDaySec, isRu) + (isRu ? "/день" : "/day");
            canvas.drawText(subtitle, 70, 265, subPaint);

            RectF chartCard = new RectF(70, 310, width - 70, 1000);
            Paint cardBg = new Paint(Paint.ANTI_ALIAS_FLAG);
            cardBg.setColor(isDark ? 0x331E293B : 0x80FFFFFF);
            canvas.drawRoundRect(chartCard, 36, 36, cardBg);

            Paint cardBorder = new Paint(Paint.ANTI_ALIAS_FLAG);
            cardBorder.setStyle(Paint.Style.STROKE);
            cardBorder.setStrokeWidth(2f);
            cardBorder.setColor(isDark ? 0x1FFFFFFF : 0x1F000000);
            canvas.drawRoundRect(chartCard, 36, 36, cardBorder);

            float baseLineY = 850;
            Paint linePaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            linePaint.setColor(isDark ? 0x1FFFFFFF : 0x1F000000);
            linePaint.setStrokeWidth(2f);
            canvas.drawLine(100, baseLineY, width - 100, baseLineY, linePaint);

            long chartScaleMax = Math.max(3600L, maxDaySec);
            float maxBarH = 430;
            float barW = 68;

            Paint barPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            Paint topTextPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            topTextPaint.setTextSize(22);
            topTextPaint.setTypeface(Typeface.DEFAULT_BOLD);
            topTextPaint.setTextAlign(Paint.Align.CENTER);

            Paint dayLabelPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            dayLabelPaint.setTextSize(24);
            dayLabelPaint.setTypeface(Typeface.DEFAULT_BOLD);
            dayLabelPaint.setTextAlign(Paint.Align.CENTER);

            Paint dateLabelPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            dateLabelPaint.setTextSize(20);
            dateLabelPaint.setTextAlign(Paint.Align.CENTER);
            dateLabelPaint.setColor(isDark ? 0x8094A3B8 : 0x8064748B);

            for (int i = 0; i < 7; i++) {
                Calendar dCal = (Calendar) mondayCal.clone();
                dCal.add(Calendar.DAY_OF_YEAR, i);
                String dStr = daySdf.format(dCal.getTime());
                boolean isToday = dStr.equals(todayStr);

                float cx = 135 + i * ((width - 270) / 6.0f);
                float barLeft = cx - barW / 2.0f;
                float barRight = cx + barW / 2.0f;
                long s = daySecs[i];

                if (s > 0) {
                    float bH = Math.max(16f, (float) s / (float) chartScaleMax * maxBarH);
                    float barTop = baseLineY - bH;
                    RectF bRect = new RectF(barLeft, barTop, barRight, baseLineY);

                    if (isToday) {
                        int[] bGrad = new int[]{0xFFC084FC, 0xFF7C3AED};
                        barPaint.setShader(new LinearGradient(0, barTop, 0, baseLineY, bGrad, null, Shader.TileMode.CLAMP));
                    } else {
                        barPaint.setShader(null);
                        barPaint.setColor(isDark ? 0xFF6366F1 : 0xFF818CF8);
                    }
                    canvas.drawRoundRect(bRect, 16, 16, barPaint);

                    topTextPaint.setColor(isToday ? 0xFFC084FC : (isDark ? 0xCCFFFFFF : 0xCC0F172A));
                    String valText;
                    if (s >= 3600) {
                        valText = String.format(Locale.US, "%.1fч", s / 3600.0f);
                    } else {
                        valText = (s / 60) + "м";
                    }
                    canvas.drawText(valText, cx, barTop - 12, topTextPaint);
                } else {
                    Paint emptyDot = new Paint(Paint.ANTI_ALIAS_FLAG);
                    emptyDot.setColor(isDark ? 0x33FFFFFF : 0x33000000);
                    canvas.drawCircle(cx, baseLineY - 8, 6, emptyDot);
                }

                dayLabelPaint.setColor(isToday ? (isDark ? 0xFFC084FC : 0xFF7C3AED) : (isDark ? 0xCCFFFFFF : 0xCC0F172A));
                canvas.drawText(isRu ? dayLabelsRu[i] : dayLabelsEn[i], cx, baseLineY + 50, dayLabelPaint);
                canvas.drawText(String.valueOf(dayNums[i]), cx, baseLineY + 86, dateLabelPaint);
            }

            RectF sumRect = new RectF(70, 1030, width - 70, 1180);
            Paint sumBg = new Paint(Paint.ANTI_ALIAS_FLAG);
            sumBg.setColor(isDark ? 0x331E293B : 0x80FFFFFF);
            canvas.drawRoundRect(sumRect, 28, 28, sumBg);

            Paint sumBorder = new Paint(Paint.ANTI_ALIAS_FLAG);
            sumBorder.setStyle(Paint.Style.STROKE);
            sumBorder.setStrokeWidth(2f);
            sumBorder.setColor(isDark ? 0x1FFFFFFF : 0x1F000000);
            canvas.drawRoundRect(sumRect, 28, 28, sumBorder);

            Paint sumText = new Paint(Paint.ANTI_ALIAS_FLAG);
            sumText.setTextSize(26);
            sumText.setTypeface(Typeface.DEFAULT_BOLD);
            sumText.setTextAlign(Paint.Align.CENTER);
            sumText.setColor(isDark ? 0xFFFFFFFF : 0xFF0F172A);

            String bestDayName = isRu ? fullDaysRu[bestDayIdx] : fullDaysEn[bestDayIdx];
            String sumLine = "🔥 " + (isRu ? "Самый активный день: " : "Most active day: ")
                + bestDayName + (maxDaySec > 0 ? (" (" + formatDuration(maxDaySec, isRu) + ")") : "");
            canvas.drawText(sumLine, 540, 1115, sumText);
        }
    }

    // =========================================================================
    // CardPreviewView: Live scaling preview widget
    // =========================================================================
    public static class CardPreviewView extends View {
        private final CardDrawer drawer = new CardDrawer();
        private int cardType = CardDrawer.TYPE_OVERVIEW;
        private boolean isDark = true;
        private int subTab = 0;
        private boolean isRu = true;

        public CardPreviewView(Context context) {
            super(context);
        }

        public void update(int cardType, boolean isDark, int subTab, boolean isRu) {
            this.cardType = cardType;
            this.isDark = isDark;
            this.subTab = subTab;
            this.isRu = isRu;
            invalidate();
        }

        @Override
        protected void onMeasure(int widthMeasureSpec, int heightMeasureSpec) {
            int width = MeasureSpec.getSize(widthMeasureSpec);
            int height = (int) (width * (1350.0f / 1080.0f));
            setMeasuredDimension(width, height);
        }

        @Override
        protected void onDraw(Canvas canvas) {
            super.onDraw(canvas);
            int w = getWidth();
            int h = getHeight();
            if (w <= 0 || h <= 0) return;

            float scale = (float) w / 1080.0f;
            canvas.save();
            canvas.scale(scale, scale);
            drawer.draw(canvas, 1080, 1350, isDark, cardType, subTab, isRu);
            canvas.restore();
        }
    }

    // =========================================================================
    // ShareStatsActivity: Modal UI to customize, preview, save, and share cards
    // =========================================================================
    public static class ShareStatsActivity extends BaseFragment {
        public static final int CARD_STREAK = 0;
        public static final int CARD_OVERVIEW = 1;
        public static final int CARD_TOP_SONGS = 2;
        public static final int CARD_TOP_ARTISTS = 3;
        public static final int CARD_WEEKLY = 4;

        private int selectedCardType = CARD_OVERVIEW;
        private boolean isDarkTheme = true;
        private int selectedSubTab = 0;

        private CardPreviewView previewView;
        private LinearLayout subTabRow;
        private TextView btnSubTab0;
        private TextView btnSubTab1;

        private TextView btnThemeDark;
        private TextView btnThemeLight;
        private final List<TextView> cardTypePills = new ArrayList<TextView>();

        public ShareStatsActivity() {
            this(CARD_OVERVIEW);
        }

        public ShareStatsActivity(int initialCardType) {
            this.selectedCardType = initialCardType;
        }

        @Override
        public View createView(final Context context) {
            if (actionBar == null) {
                actionBar = createActionBar(context);
            }
            actionBar.setBackButtonDrawable(new BackDrawable(false));
            actionBar.setTitle(isRussian() ? "Поделиться статистикой" : "Share Stats");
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

            LinearLayout root = new LinearLayout(context);
            root.setOrientation(LinearLayout.VERTICAL);
            root.setPadding(AndroidUtilities.dp(14), AndroidUtilities.dp(12), AndroidUtilities.dp(14), AndroidUtilities.dp(24));
            scrollView.addView(root, LayoutHelper.createFrame(MP, WC));

            // 1. Theme toggle: [🌙 Тёмная]  [☀️ Светлая]
            LinearLayout themeRow = new LinearLayout(context);
            themeRow.setOrientation(LinearLayout.HORIZONTAL);
            root.addView(themeRow, LayoutHelper.createLinear(MP, WC, 0, 0, 0, 10));

            btnThemeDark = MusicStatsActivity.createFilterPill(context, isRussian() ? "🌙 Тёмная тема" : "🌙 Dark Theme");
            btnThemeLight = MusicStatsActivity.createFilterPill(context, isRussian() ? "☀️ Светлая тема" : "☀️ Light Theme");
            themeRow.addView(btnThemeDark, new LinearLayout.LayoutParams(0, AndroidUtilities.dp(34), 1.0f));
            themeRow.addView(btnThemeLight, new LinearLayout.LayoutParams(0, AndroidUtilities.dp(34), 1.0f));

            btnThemeDark.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    if (!isDarkTheme) {
                        isDarkTheme = true;
                        updateThemeButtons();
                        updatePreview();
                    }
                }
            });

            btnThemeLight.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    if (isDarkTheme) {
                        isDarkTheme = false;
                        updateThemeButtons();
                        updatePreview();
                    }
                }
            });

            // 2. Card types scrollable row
            HorizontalScrollView typesScroll = new HorizontalScrollView(context);
            typesScroll.setHorizontalScrollBarEnabled(false);
            LinearLayout typesRow = new LinearLayout(context);
            typesRow.setOrientation(LinearLayout.HORIZONTAL);

            final String[] typeLabels = new String[]{
                isRussian() ? "🔥 Ударный режим" : "🔥 Streak",
                isRussian() ? "📊 Обзор" : "📊 Overview",
                isRussian() ? "🎵 Топ песен" : "🎵 Top Tracks",
                isRussian() ? "🎤 Исполнители" : "🎤 Top Artists",
                isRussian() ? "📈 Неделя" : "📈 Weekly"
            };

            cardTypePills.clear();
            for (int i = 0; i < typeLabels.length; i++) {
                final int typeIndex = i;
                TextView pill = MusicStatsActivity.createFilterPill(context, typeLabels[i]);
                pill.setPadding(AndroidUtilities.dp(14), 0, AndroidUtilities.dp(14), 0);
                pill.setOnClickListener(new View.OnClickListener() {
                    @Override
                    public void onClick(View v) {
                        selectedCardType = typeIndex;
                        selectedSubTab = 0;
                        updateTypeButtons();
                        updateSubTabRow();
                        updatePreview();
                    }
                });
                cardTypePills.add(pill);
                typesRow.addView(pill, LayoutHelper.createLinear(WC, 34, 0, 0, 8, 0));
            }
            typesScroll.addView(typesRow, LayoutHelper.createFrame(WC, WC));
            root.addView(typesScroll, LayoutHelper.createLinear(MP, WC, 0, 0, 0, 10));

            // 3. Sub-tab row (for Top Songs / Artists)
            subTabRow = new LinearLayout(context);
            subTabRow.setOrientation(LinearLayout.HORIZONTAL);

            btnSubTab0 = MusicStatsActivity.createFilterPill(context, "");
            btnSubTab1 = MusicStatsActivity.createFilterPill(context, "");
            subTabRow.addView(btnSubTab0, new LinearLayout.LayoutParams(0, AndroidUtilities.dp(30), 1.0f));
            subTabRow.addView(btnSubTab1, new LinearLayout.LayoutParams(0, AndroidUtilities.dp(30), 1.0f));

            btnSubTab0.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    selectedSubTab = 0;
                    updateSubTabButtons();
                    updatePreview();
                }
            });

            btnSubTab1.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    selectedSubTab = 1;
                    updateSubTabButtons();
                    updatePreview();
                }
            });

            root.addView(subTabRow, LayoutHelper.createLinear(MP, WC, 0, 0, 0, 12));

            // 4. Preview View
            FrameLayout previewCard = new FrameLayout(context);
            previewCard.setBackground(Theme.createRoundRectDrawable(AndroidUtilities.dp(16), Theme.getColor(Theme.key_windowBackgroundWhite)));
            previewCard.setPadding(AndroidUtilities.dp(4), AndroidUtilities.dp(4), AndroidUtilities.dp(4), AndroidUtilities.dp(4));

            previewView = new CardPreviewView(context);
            previewCard.addView(previewView, LayoutHelper.createFrame(MP, WC));
            root.addView(previewCard, LayoutHelper.createLinear(MP, WC, 0, 0, 0, 16));

            // 5. Action Buttons: [ 💾 Сохранить ]  [ ↗ Поделиться ]
            LinearLayout actionsRow = new LinearLayout(context);
            actionsRow.setOrientation(LinearLayout.HORIZONTAL);

            TextView btnSave = new TextView(context);
            btnSave.setText(isRussian() ? "💾 Сохранить в галерею" : "💾 Save to Gallery");
            btnSave.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 14);
            btnSave.setTypeface(Typeface.DEFAULT_BOLD);
            btnSave.setGravity(Gravity.CENTER);
            btnSave.setTextColor(Color.WHITE);
            btnSave.setBackground(MusicStatsActivity.createButtonDrawable(0xFF475569, AndroidUtilities.dp(12)));
            btnSave.setPadding(0, AndroidUtilities.dp(12), 0, AndroidUtilities.dp(12));
            btnSave.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    saveCard(context);
                }
            });

            TextView btnShare = new TextView(context);
            btnShare.setText(isRussian() ? "↗ Поделиться" : "↗ Share");
            btnShare.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 14);
            btnShare.setTypeface(Typeface.DEFAULT_BOLD);
            btnShare.setGravity(Gravity.CENTER);
            btnShare.setTextColor(Color.WHITE);
            btnShare.setBackground(MusicStatsActivity.createButtonDrawable(Theme.getColor(Theme.key_featuredStickers_addButton), AndroidUtilities.dp(12)));
            btnShare.setPadding(0, AndroidUtilities.dp(12), 0, AndroidUtilities.dp(12));
            btnShare.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    shareCard(context);
                }
            });

            actionsRow.addView(btnSave, new LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1.0f));
            View spacer = new View(context);
            actionsRow.addView(spacer, LayoutHelper.createLinear(10, MP));
            actionsRow.addView(btnShare, new LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1.0f));

            root.addView(actionsRow, LayoutHelper.createLinear(MP, WC));

            updateThemeButtons();
            updateTypeButtons();
            updateSubTabRow();
            updatePreview();

            return fragmentView;
        }

        private void updateThemeButtons() {
            MusicStatsActivity.applyPillStyle(btnThemeDark, isDarkTheme);
            MusicStatsActivity.applyPillStyle(btnThemeLight, !isDarkTheme);
        }

        private void updateTypeButtons() {
            for (int i = 0; i < cardTypePills.size(); i++) {
                MusicStatsActivity.applyPillStyle(cardTypePills.get(i), selectedCardType == i);
            }
        }

        private void updateSubTabRow() {
            if (subTabRow == null) return;
            boolean isRu = isRussian();
            if (selectedCardType == CARD_TOP_SONGS) {
                subTabRow.setVisibility(View.VISIBLE);
                btnSubTab0.setText(isRu ? "За сегодня" : "Today");
                btnSubTab1.setText(isRu ? "За все время" : "All Time");
                updateSubTabButtons();
            } else if (selectedCardType == CARD_TOP_ARTISTS) {
                subTabRow.setVisibility(View.VISIBLE);
                btnSubTab0.setText(isRu ? "За этот месяц" : "This Month");
                btnSubTab1.setText(isRu ? "За все время" : "All Time");
                updateSubTabButtons();
            } else {
                subTabRow.setVisibility(View.GONE);
            }
        }

        private void updateSubTabButtons() {
            MusicStatsActivity.applyPillStyle(btnSubTab0, selectedSubTab == 0);
            MusicStatsActivity.applyPillStyle(btnSubTab1, selectedSubTab == 1);
        }

        private void updatePreview() {
            if (previewView != null) {
                previewView.update(selectedCardType, isDarkTheme, selectedSubTab, isRussian());
            }
        }

        private Bitmap renderCardBitmap() {
            Bitmap bmp = Bitmap.createBitmap(1080, 1350, Bitmap.Config.ARGB_8888);
            Canvas canvas = new Canvas(bmp);
            new CardDrawer().draw(canvas, 1080, 1350, isDarkTheme, selectedCardType, selectedSubTab, isRussian());
            return bmp;
        }

        private void saveCard(Context context) {
            try {
                Bitmap bmp = renderCardBitmap();
                boolean ok = saveBitmapToGallery(context, bmp, "music_stats");
                if (ok) {
                    Toast.makeText(context, isRussian() ? "Картинка сохранена в галерею!" : "Saved to gallery!", Toast.LENGTH_SHORT).show();
                } else {
                    Toast.makeText(context, isRussian() ? "Не удалось сохранить картинку" : "Failed to save image", Toast.LENGTH_SHORT).show();
                }
            } catch (Throwable t) {
                FileLog.e(t);
                Toast.makeText(context, isRussian() ? "Ошибка сохранения" : "Save error", Toast.LENGTH_SHORT).show();
            }
        }

        private void shareCard(Context context) {
            try {
                Bitmap bmp = renderCardBitmap();
                shareBitmap(context, bmp, "music_stats", isRussian());
            } catch (Throwable t) {
                FileLog.e(t);
                Toast.makeText(context, isRussian() ? "Ошибка отправки" : "Share error", Toast.LENGTH_SHORT).show();
            }
        }
    }
'''

text = text[:last_brace_index] + new_classes + '\n}\n'

with open('code/java.java', 'w', encoding='utf-8') as f:
    f.write(text)

# Also update python.py
with open('code/python.py', 'r', encoding='utf-8') as f:
    py_text = f.read()

assert '__version__ = "1.0.13"' in py_text
py_text = py_text.replace('__version__ = "1.0.13"', '__version__ = "1.0.14"')

with open('code/python.py', 'w', encoding='utf-8') as f:
    f.write(py_text)

print('Part 2 applied successfully!')
