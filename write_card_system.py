import os

new_card_code = '''    // =========================================================================
    // CardDrawer: High-resolution vector renderer for shareable cards
    // =========================================================================
    public static class CardDrawer {
        public static final int TYPE_STREAK = 0;
        public static final int TYPE_OVERVIEW = 1;
        public static final int TYPE_TOP = 2;
        public static final int TYPE_WEEKLY = 3;

        public static String formatStreakSuffix(int days, boolean isRu) {
            if (!isRu) return days == 1 ? "DAY IN A ROW" : "DAYS IN A ROW";
            int rem100 = days % 100;
            int rem10 = days % 10;
            if (rem100 >= 11 && rem100 <= 19) return "ДНЕЙ ПОДРЯД";
            if (rem10 == 1) return "ДЕНЬ ПОДРЯД";
            if (rem10 >= 2 && rem10 <= 4) return "ДНЯ ПОДРЯД";
            return "ДНЕЙ ПОДРЯД";
        }

        public void draw(Canvas canvas, int width, int height, boolean isDark,
                         int cardType, int streakStyle, int overviewPeriod, int topTarget, int topPeriod,
                         boolean isRu, boolean showAvatar, boolean showUsername, Bitmap avatarBitmap, String username, Bitmap customBg) {
            drawBackground(canvas, width, height, isDark, customBg);

            String badgeText;
            switch (cardType) {
                case TYPE_STREAK:
                    badgeText = isRu ? "УДАРНЫЙ РЕЖИМ" : "STREAK";
                    break;
                case TYPE_TOP:
                    badgeText = (topTarget == 0) ? (isRu ? "ТОП ПЕСЕН" : "TOP TRACKS") : (isRu ? "ЛЮБИМЫЕ ИСПОЛНИТЕЛИ" : "TOP ARTISTS");
                    break;
                case TYPE_WEEKLY:
                    badgeText = isRu ? "АКТИВНОСТЬ" : "ACTIVITY";
                    break;
                case TYPE_OVERVIEW:
                default:
                    badgeText = isRu ? "ОБЗОР МУЗЫКИ" : "MUSIC OVERVIEW";
                    break;
            }

            drawHeader(canvas, width, isDark, badgeText, isRu);
            drawFooter(canvas, width, height, isDark, isRu, showAvatar, showUsername, avatarBitmap, username);

            switch (cardType) {
                case TYPE_STREAK:
                    drawStreak(canvas, width, height, isDark, streakStyle, isRu);
                    break;
                case TYPE_TOP:
                    drawTop(canvas, width, height, isDark, topTarget, topPeriod, isRu);
                    break;
                case TYPE_WEEKLY:
                    drawWeekly(canvas, width, height, isDark, isRu);
                    break;
                case TYPE_OVERVIEW:
                default:
                    drawOverview(canvas, width, height, isDark, overviewPeriod, isRu);
                    break;
            }
        }

        private void drawBackground(Canvas canvas, int width, int height, boolean isDark, Bitmap customBg) {
            RectF cardRect = new RectF(0, 0, width, height);

            if (customBg != null) {
                Paint bmpPaint = new Paint(Paint.ANTI_ALIAS_FLAG | Paint.FILTER_BITMAP_FLAG);
                BitmapShader shader = new BitmapShader(customBg, Shader.TileMode.CLAMP, Shader.TileMode.CLAMP);
                Matrix matrix = new Matrix();
                float scale = Math.max((float) width / customBg.getWidth(), (float) height / customBg.getHeight());
                float dx = (width - customBg.getWidth() * scale) / 2.0f;
                float dy = (height - customBg.getHeight() * scale) / 2.0f;
                matrix.setScale(scale, scale);
                matrix.postTranslate(dx, dy);
                shader.setLocalMatrix(matrix);
                bmpPaint.setShader(shader);
                canvas.drawRoundRect(cardRect, 56, 56, bmpPaint);

                Paint overlay = new Paint(Paint.ANTI_ALIAS_FLAG);
                overlay.setColor(isDark ? 0xC80F172A : 0x99F8FAFC);
                canvas.drawRoundRect(cardRect, 56, 56, overlay);

                Paint borderPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
                borderPaint.setStyle(Paint.Style.STROKE);
                borderPaint.setStrokeWidth(3f);
                borderPaint.setColor(isDark ? 0x26FFFFFF : 0x1F000000);
                canvas.drawRoundRect(cardRect, 56, 56, borderPaint);
                return;
            }

            Paint bgPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            int[] gradColors = isDark 
                ? new int[]{0xFF0B0F19, 0xFF151528, 0xFF1D1435}
                : new int[]{0xFFF8FAFC, 0xFFF1F5F9, 0xFFEDE9FE};
            bgPaint.setShader(new LinearGradient(0, 0, width * 0.5f, height, gradColors, null, Shader.TileMode.CLAMP));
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
            canvas.drawText("Music Stats • @MaxExteraPlugins", width - 70, 106, brandPaint);
        }

        private void drawFooter(Canvas canvas, int width, int height, boolean isDark, boolean isRu,
                                boolean showAvatar, boolean showUsername, Bitmap avatarBitmap, String username) {
            Paint divPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            divPaint.setColor(isDark ? 0x1FFFFFFF : 0x1F000000);
            divPaint.setStrokeWidth(2f);
            canvas.drawLine(70, 1225, width - 70, 1225, divPaint);

            float curLeft = 70;
            float footerCenterY = 1282;

            if (showAvatar) {
                float avatarRadius = 34;
                float avatarCx = curLeft + avatarRadius;
                float avatarCy = footerCenterY;

                if (avatarBitmap != null) {
                    Paint avPaint = new Paint(Paint.ANTI_ALIAS_FLAG | Paint.FILTER_BITMAP_FLAG);
                    BitmapShader shader = new BitmapShader(avatarBitmap, Shader.TileMode.CLAMP, Shader.TileMode.CLAMP);
                    Matrix matrix = new Matrix();
                    float minDim = Math.min(avatarBitmap.getWidth(), avatarBitmap.getHeight());
                    float scale = (avatarRadius * 2.0f) / minDim;
                    float dx = avatarCx - (avatarBitmap.getWidth() * scale) / 2.0f;
                    float dy = avatarCy - (avatarBitmap.getHeight() * scale) / 2.0f;
                    matrix.setScale(scale, scale);
                    matrix.postTranslate(dx, dy);
                    shader.setLocalMatrix(matrix);
                    avPaint.setShader(shader);
                    canvas.drawCircle(avatarCx, avatarCy, avatarRadius, avPaint);

                    Paint avBorder = new Paint(Paint.ANTI_ALIAS_FLAG);
                    avBorder.setStyle(Paint.Style.STROKE);
                    avBorder.setStrokeWidth(2f);
                    avBorder.setColor(isDark ? 0x4DFFFFFF : 0x33000000);
                    canvas.drawCircle(avatarCx, avatarCy, avatarRadius, avBorder);
                } else {
                    Paint fbPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
                    fbPaint.setColor(isDark ? 0xFF7C3AED : 0xFF8B5CF6);
                    canvas.drawCircle(avatarCx, avatarCy, avatarRadius, fbPaint);

                    Paint fbText = new Paint(Paint.ANTI_ALIAS_FLAG);
                    fbText.setTextSize(26);
                    fbText.setTypeface(Typeface.DEFAULT_BOLD);
                    fbText.setColor(Color.WHITE);
                    fbText.setTextAlign(Paint.Align.CENTER);
                    String initial = (!TextUtils.isEmpty(username)) ? username.substring(0, 1).toUpperCase(Locale.US) : "M";
                    canvas.drawText(initial, avatarCx, avatarCy + 9, fbText);
                }
                curLeft += (avatarRadius * 2 + 18);
            }

            if (showUsername && !TextUtils.isEmpty(username)) {
                Paint userPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
                userPaint.setTextSize(24);
                userPaint.setTypeface(Typeface.DEFAULT_BOLD);
                userPaint.setColor(isDark ? 0xFFFFFFFF : 0xFF0F172A);
                String truncUser = truncateText(username, userPaint, 440);
                canvas.drawText(truncUser, curLeft, footerCenterY - 4, userPaint);

                Paint subUserPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
                subUserPaint.setTextSize(18);
                subUserPaint.setColor(isDark ? 0x8094A3B8 : 0x8064748B);
                canvas.drawText(isRu ? "Слушатель" : "Music Listener", curLeft, footerCenterY + 22, subUserPaint);
            } else if (!showAvatar) {
                Paint textPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
                textPaint.setTextSize(24);
                textPaint.setColor(isDark ? 0x8094A3B8 : 0x8064748B);
                canvas.drawText(isRu ? "Статистика прослушивания" : "Listening Statistics", 70, footerCenterY + 8, textPaint);
            }

            Paint datePaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            datePaint.setTextSize(24);
            datePaint.setColor(isDark ? 0x8094A3B8 : 0x8064748B);
            datePaint.setTextAlign(Paint.Align.RIGHT);
            SimpleDateFormat sdf = new SimpleDateFormat(isRu ? "d MMMM yyyy г." : "MMMM d, yyyy", isRu ? Locale.forLanguageTag("ru") : Locale.US);
            String dateStr = sdf.format(new Date());
            canvas.drawText(dateStr, width - 70, footerCenterY + 8, datePaint);
        }

        private void drawStreak(Canvas canvas, int width, int height, boolean isDark, int streakStyle, boolean isRu) {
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
            canvas.drawText(formatStreakSuffix(streak, isRu), 540, 625, titlePaint);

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

            if (streakStyle == 0) {
                // Style 1: Weekly Breakdown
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
                canvas.drawText(isRu ? "Серия продолжается! Слушайте любимую музыку" : "Keep listening to extend your streak", 540, 1115, tipPaint);
            } else {
                // Style 2: Achievement & Progress Dashboard
                Paint headerPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
                headerPaint.setTextSize(24);
                headerPaint.setTypeface(Typeface.DEFAULT_BOLD);
                headerPaint.setColor(isDark ? 0xFFC084FC : 0xFF7C3AED);
                headerPaint.setTextAlign(Paint.Align.CENTER);
                canvas.drawText(isRu ? "ДОСТИЖЕНИЯ И РЕКОРДЫ" : "STREAK ACHIEVEMENTS", 540, 805, headerPaint);

                float tW = (cardRect.width() - 80) / 2.0f;
                float tH = 125;
                float row1Y = 835;
                float row2Y = row1Y + tH + 16;

                int activeDays = StatsStore.getInstance().getActiveDaysCount();
                int maxTracks = StatsStore.getInstance().getMaxDayTracks();

                String statusTitle;
                if (streak >= 30) statusTitle = isRu ? "Легенда" : "Legend";
                else if (streak >= 14) statusTitle = isRu ? "Мастер" : "Master";
                else if (streak >= 7) statusTitle = isRu ? "Меломан" : "Music Fan";
                else if (streak >= 3) statusTitle = isRu ? "Любитель" : "Enthusiast";
                else statusTitle = isRu ? "Новичок" : "Beginner";

                drawStreakTile(canvas, cardRect.left + 28, row1Y, tW, tH, isDark, isRu ? "АКТИВНЫХ ДНЕЙ" : "ACTIVE DAYS", String.valueOf(activeDays), 0xFF8B5CF6);
                drawStreakTile(canvas, cardRect.left + 28 + tW + 24, row1Y, tW, tH, isDark, isRu ? "РЕКОРД ТРЕКОВ" : "BEST TRACKS", maxTracks + (isRu ? " тр." : " tr."), 0xFF38BDF8);
                drawStreakTile(canvas, cardRect.left + 28, row2Y, tW, tH, isDark, isRu ? "СЕРИЯ ДНЕЙ" : "STREAK DAYS", streak + (isRu ? " дн." : " d."), 0xFFF59E0B);
                drawStreakTile(canvas, cardRect.left + 28 + tW + 24, row2Y, tW, tH, isDark, isRu ? "СТАТУС" : "STATUS", statusTitle, 0xFFEC4899);

                Paint tipPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
                tipPaint.setTextSize(23);
                tipPaint.setColor(isDark ? 0x8094A3B8 : 0x8064748B);
                tipPaint.setTextAlign(Paint.Align.CENTER);
                canvas.drawText(isRu ? "Музыка каждый день заряжает вдохновением!" : "Daily music brings inspiration!", 540, 1135, tipPaint);
            }
        }

        private void drawStreakTile(Canvas canvas, float x, float y, float w, float h, boolean isDark, String title, String val, int color) {
            RectF r = new RectF(x, y, x + w, y + h);
            Paint bg = new Paint(Paint.ANTI_ALIAS_FLAG);
            bg.setColor(isDark ? 0x260F172A : 0x40F1F5F9);
            canvas.drawRoundRect(r, 20, 20, bg);

            Paint b = new Paint(Paint.ANTI_ALIAS_FLAG);
            b.setStyle(Paint.Style.STROKE);
            b.setStrokeWidth(1.5f);
            b.setColor(isDark ? 0x1AFFFFFF : 0x14000000);
            canvas.drawRoundRect(r, 20, 20, b);

            Paint tp = new Paint(Paint.ANTI_ALIAS_FLAG);
            tp.setTextSize(20);
            tp.setTypeface(Typeface.DEFAULT_BOLD);
            tp.setColor(isDark ? 0x8094A3B8 : 0x8064748B);
            canvas.drawText(title, x + 20, y + 40, tp);

            Paint vp = new Paint(Paint.ANTI_ALIAS_FLAG);
            vp.setTextSize(34);
            vp.setTypeface(Typeface.DEFAULT_BOLD);
            vp.setColor(color);
            canvas.drawText(truncateText(val, vp, w - 40), x + 20, y + 88, vp);
        }

        private void drawOverview(Canvas canvas, int width, int height, boolean isDark, int overviewPeriod, boolean isRu) {
            long totalSec;
            int totalTrk;
            int streak = StatsStore.getInstance().calculateCurrentStreak();
            long maxDaySec = StatsStore.getInstance().getMaxDaySeconds();

            String title = isRu ? "ОБЗОР МУЗЫКИ" : "MUSIC OVERVIEW";
            String subtitle;
            List<SongItem> topSongs;
            List<ArtistItem> topArtists;

            if (overviewPeriod == 0) {
                // Today
                subtitle = isRu ? "Статистика вашего прослушивания за сегодня" : "Your music listening statistics today";
                DayData today = StatsStore.getInstance().getDayData(getTodayDateStr());
                totalSec = today != null ? today.seconds : 0L;
                totalTrk = today != null ? today.tracks : 0;
                topSongs = today != null ? today.getTopSongs(1) : Collections.<SongItem>emptyList();
                topArtists = StatsStore.getInstance().getTopArtistsForDay(getTodayDateStr(), 1);
            } else {
                // All Time
                subtitle = isRu ? "Вся статистика вашего прослушивания в Telegram" : "Your all-time Telegram listening statistics";
                totalSec = StatsStore.getInstance().getTotalSeconds();
                totalTrk = StatsStore.getInstance().getTotalTracks();
                topSongs = StatsStore.getInstance().getTopSongsAllTime(1);
                topArtists = StatsStore.getInstance().getTopArtists(1);
            }

            Paint titlePaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            titlePaint.setTextSize(48);
            titlePaint.setTypeface(Typeface.DEFAULT_BOLD);
            titlePaint.setColor(isDark ? 0xFFFFFFFF : 0xFF0F172A);
            canvas.drawText(title, 70, 230, titlePaint);

            Paint subPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            subPaint.setTextSize(26);
            subPaint.setColor(isDark ? 0x9994A3B8 : 0x9964748B);
            canvas.drawText(subtitle, 70, 275, subPaint);

            float colW = (width - 140 - 24) / 2.0f;
            float rowH = 250;
            float r1Top = 320;
            float r2Top = r1Top + rowH + 24;

            drawOverviewTile(canvas, 70, r1Top, colW, rowH, isDark, isRu ? "ВРЕМЯ" : "TIME", formatDuration(totalSec, isRu), isRu ? "чистого звучания" : "listening time", 0xFF8B5CF6);
            drawOverviewTile(canvas, 70 + colW + 24, r1Top, colW, rowH, isDark, isRu ? "ТРЕКИ" : "TRACKS", String.valueOf(totalTrk), isRu ? "прослушано треков" : "tracks completed", 0xFF38BDF8);
            drawOverviewTile(canvas, 70, r2Top, colW, rowH, isDark, isRu ? "УДАРНЫЙ РЕЖИМ" : "STREAK", streak + (isRu ? " дн." : " days"), isRu ? "дней подряд" : "days in a row", 0xFFF59E0B);
            drawOverviewTile(canvas, 70 + colW + 24, r2Top, colW, rowH, isDark, isRu ? "РЕКОРД ДНЯ" : "RECORD DAY", formatDuration(maxDaySec, isRu), isRu ? "максимум за сутки" : "best single day", 0xFFEC4899);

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
            canvas.drawText(overviewPeriod == 0 ? (isRu ? "ТОП ЗА СЕГОДНЯ" : "TODAY'S FAVORITES") : (isRu ? "ЛЮБИМЫЕ ЗА ВСЕ ВРЕМЯ" : "ALL-TIME FAVORITES"), 110, featRect.top + 55, fHeaderPaint);

            Paint itemTitlePaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            itemTitlePaint.setTextSize(30);
            itemTitlePaint.setTypeface(Typeface.DEFAULT_BOLD);
            itemTitlePaint.setColor(isDark ? 0xFFFFFFFF : 0xFF0F172A);

            Paint itemSubPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            itemSubPaint.setTextSize(24);
            itemSubPaint.setColor(isDark ? 0x9994A3B8 : 0x9964748B);

            if (!topSongs.isEmpty()) {
                SongItem s = topSongs.get(0);
                String songText = truncateText(s.title + " — " + s.artist, itemTitlePaint, width - 220);
                canvas.drawText(songText, 110, featRect.top + 115, itemTitlePaint);
                String sub = (isRu ? "Прослушан: " : "Listened: ") + s.playCount + (isRu ? " раз • " : " times • ") + formatTrackDuration(s.listenTimeSec);
                canvas.drawText(sub, 110, featRect.top + 155, itemSubPaint);
            } else {
                canvas.drawText(isRu ? "Треков за сегодня нет" : "No tracks listened today", 110, featRect.top + 115, itemTitlePaint);
            }

            if (!topArtists.isEmpty()) {
                ArtistItem a = topArtists.get(0);
                String artistText = truncateText(a.artist, itemTitlePaint, width - 220);
                canvas.drawText(artistText, 110, featRect.top + 215, itemTitlePaint);
                String sub = (isRu ? "Всего треков: " : "Total tracks: ") + a.totalTracks + " • " + formatDuration(a.totalSeconds, isRu);
                canvas.drawText(sub, 110, featRect.top + 255, itemSubPaint);
            } else {
                canvas.drawText(isRu ? "Исполнителей нет" : "No artists yet", 110, featRect.top + 215, itemTitlePaint);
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

        private void drawTop(Canvas canvas, int width, int height, boolean isDark, int topTarget, int topPeriod, boolean isRu) {
            if (topTarget == 0) {
                // Top Songs
                Paint titlePaint = new Paint(Paint.ANTI_ALIAS_FLAG);
                titlePaint.setTextSize(48);
                titlePaint.setTypeface(Typeface.DEFAULT_BOLD);
                titlePaint.setColor(isDark ? 0xFFFFFFFF : 0xFF0F172A);
                canvas.drawText(isRu ? "ТОП ПЕСЕН" : "TOP TRACKS", 70, 220, titlePaint);

                Paint subPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
                subPaint.setTextSize(26);
                subPaint.setColor(isDark ? 0x9994A3B8 : 0x9964748B);
                String subtitle = (topPeriod == 0)
                    ? (isRu ? "Самые прослушиваемые треки за сегодня" : "Most listened tracks today")
                    : (isRu ? "Самые прослушиваемые треки за все время" : "Most listened tracks all-time");
                canvas.drawText(subtitle, 70, 265, subPaint);

                List<SongItem> songs;
                if (topPeriod == 0) {
                    DayData today = StatsStore.getInstance().getDayData(getTodayDateStr());
                    songs = today != null ? today.getTopSongs(5) : Collections.<SongItem>emptyList();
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
            } else {
                // Top Artists
                Paint titlePaint = new Paint(Paint.ANTI_ALIAS_FLAG);
                titlePaint.setTextSize(48);
                titlePaint.setTypeface(Typeface.DEFAULT_BOLD);
                titlePaint.setColor(isDark ? 0xFFFFFFFF : 0xFF0F172A);
                canvas.drawText(isRu ? "ЛЮБИМЫЕ ИСПОЛНИТЕЛИ" : "TOP ARTISTS", 70, 220, titlePaint);

                Paint subPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
                subPaint.setTextSize(26);
                subPaint.setColor(isDark ? 0x9994A3B8 : 0x9964748B);
                String subtitle = (topPeriod == 0)
                    ? (isRu ? "Топ исполнителей за сегодня" : "Top artists today")
                    : (isRu ? "Топ исполнителей за все время" : "Top artists all-time");
                canvas.drawText(subtitle, 70, 265, subPaint);

                List<ArtistItem> artists;
                if (topPeriod == 0) {
                    artists = StatsStore.getInstance().getTopArtistsForDay(getTodayDateStr(), 5);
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
        }

        private void drawWeekly(Canvas canvas, int width, int height, boolean isDark, boolean isRu) {
            Paint titlePaint = new Paint(Paint.ANTI_ALIAS_FLAG);
            titlePaint.setTextSize(48);
            titlePaint.setTypeface(Typeface.DEFAULT_BOLD);
            titlePaint.setColor(isDark ? 0xFFFFFFFF : 0xFF0F172A);
            canvas.drawText(isRu ? "АКТИВНОСТЬ ЗА НЕДЕЛЮ" : "WEEKLY ACTIVITY", 70, 220, titlePaint);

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
            String sumLine = (isRu ? "Самый активный день: " : "Most active day: ")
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
        private int streakStyle = 0;
        private int overviewPeriod = 0;
        private int topTarget = 0;
        private int topPeriod = 0;
        private boolean isRu = true;
        private boolean showAvatar = true;
        private boolean showUsername = true;
        private Bitmap avatarBitmap = null;
        private String username = null;
        private Bitmap customBg = null;

        public CardPreviewView(Context context) {
            super(context);
        }

        public void update(int cardType, boolean isDark,
                           int streakStyle, int overviewPeriod, int topTarget, int topPeriod,
                           boolean isRu, boolean showAvatar, boolean showUsername,
                           Bitmap avatarBitmap, String username, Bitmap customBg) {
            this.cardType = cardType;
            this.isDark = isDark;
            this.streakStyle = streakStyle;
            this.overviewPeriod = overviewPeriod;
            this.topTarget = topTarget;
            this.topPeriod = topPeriod;
            this.isRu = isRu;
            this.showAvatar = showAvatar;
            this.showUsername = showUsername;
            this.avatarBitmap = avatarBitmap;
            this.username = username;
            this.customBg = customBg;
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
            drawer.draw(canvas, 1080, 1350, isDark, cardType, streakStyle, overviewPeriod, topTarget, topPeriod, isRu, showAvatar, showUsername, avatarBitmap, username, customBg);
            canvas.restore();
        }
    }

    // =========================================================================
    // ShareStatsActivity: Modal UI to customize, preview, save, and share cards
    // =========================================================================
    public static class ShareStatsActivity extends BaseFragment {
        public static final int CARD_STREAK = 0;
        public static final int CARD_OVERVIEW = 1;
        public static final int CARD_TOP = 2;
        public static final int CARD_WEEKLY = 3;

        private static final int REQUEST_PICK_AVATAR = 1001;
        private static final int REQUEST_PICK_BG = 1002;

        private static boolean sShowAvatar = true;
        private static boolean sShowUsername = true;
        private static Bitmap sCustomAvatar = null;
        private static String sCustomUsername = null;
        private static Bitmap sCustomBg = null;
        private static boolean sIsCustomBg = false;

        private int selectedCardType = CARD_OVERVIEW;
        private boolean isDarkTheme = true;
        private int streakStyle = 0;       // 0 = Week breakdown, 1 = Achievements
        private int overviewPeriod = 0;    // 0 = Today, 1 = All time
        private int topTarget = 0;         // 0 = Songs, 1 = Artists
        private int topPeriod = 0;         // 0 = Today, 1 = All time

        private CardPreviewView previewView;
        private LinearLayout subTabRow1;
        private LinearLayout subTabRow2;
        private TextView btnSub1_0;
        private TextView btnSub1_1;
        private TextView btnSub2_0;
        private TextView btnSub2_1;

        private TextView btnThemeDark;
        private TextView btnThemeLight;
        private final List<TextView> cardTypePills = new ArrayList<TextView>();

        // Settings row controls
        private TextView btnAvatarToggle;
        private TextView btnAvatarPick;
        private TextView btnAvatarReset;
        private TextView btnUsernameToggle;
        private TextView btnUsernameEdit;
        private TextView btnUsernameReset;
        private TextView btnBgGradient;
        private TextView btnBgPick;
        private TextView btnBgReset;

        public ShareStatsActivity() {
            this(CARD_OVERVIEW);
        }

        public ShareStatsActivity(int initialCardType) {
            this.selectedCardType = initialCardType;
        }

        public static Bitmap getDefaultAvatar() {
            try {
                int act = UserConfig.selectedAccount;
                TLRPC.User u = UserConfig.getInstance(act).getCurrentUser();
                if (u != null && u.photo != null && u.photo.photo_small != null) {
                    File f = FileLoader.getInstance(act).getPathToAttach(u.photo.photo_small, true);
                    if (f != null && f.exists()) {
                        return BitmapFactory.decodeFile(f.getAbsolutePath());
                    }
                }
            } catch (Throwable t) {
                FileLog.e(t);
            }
            return null;
        }

        public static String getDefaultUsername() {
            try {
                int act = UserConfig.selectedAccount;
                TLRPC.User u = UserConfig.getInstance(act).getCurrentUser();
                if (u != null) {
                    if (!TextUtils.isEmpty(u.username)) {
                        return "@" + u.username;
                    }
                    return ContactsController.formatName(u.first_name, u.last_name);
                }
            } catch (Throwable t) {
                FileLog.e(t);
            }
            return "@user";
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

            // 2. Card Settings Panel
            buildSettingsCard(context, root);

            // 3. Card types scrollable row: [🔥 Ударный режим] [📊 Обзор] [🏆 Топ] [📈 Неделя]
            HorizontalScrollView typesScroll = new HorizontalScrollView(context);
            typesScroll.setHorizontalScrollBarEnabled(false);
            LinearLayout typesRow = new LinearLayout(context);
            typesRow.setOrientation(LinearLayout.HORIZONTAL);

            final String[] typeLabels = new String[]{
                isRussian() ? "🔥 Ударный режим" : "🔥 Streak",
                isRussian() ? "📊 Обзор" : "📊 Overview",
                isRussian() ? "🏆 Топ" : "🏆 Top",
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
                        updateTypeButtons();
                        updateSubTabRows();
                        updatePreview();
                    }
                });
                cardTypePills.add(pill);
                typesRow.addView(pill, LayoutHelper.createLinear(WC, 34, 0, 0, 8, 0));
            }
            typesScroll.addView(typesRow, LayoutHelper.createFrame(WC, WC));
            root.addView(typesScroll, LayoutHelper.createLinear(MP, WC, 0, 10, 0, 10));

            // 4. Sub-tab rows
            subTabRow1 = new LinearLayout(context);
            subTabRow1.setOrientation(LinearLayout.HORIZONTAL);
            btnSub1_0 = MusicStatsActivity.createFilterPill(context, "");
            btnSub1_1 = MusicStatsActivity.createFilterPill(context, "");
            subTabRow1.addView(btnSub1_0, new LinearLayout.LayoutParams(0, AndroidUtilities.dp(30), 1.0f));
            subTabRow1.addView(btnSub1_1, new LinearLayout.LayoutParams(0, AndroidUtilities.dp(30), 1.0f));
            root.addView(subTabRow1, LayoutHelper.createLinear(MP, WC, 0, 0, 0, 6));

            subTabRow2 = new LinearLayout(context);
            subTabRow2.setOrientation(LinearLayout.HORIZONTAL);
            btnSub2_0 = MusicStatsActivity.createFilterPill(context, isRussian() ? "За сегодня" : "Today");
            btnSub2_1 = MusicStatsActivity.createFilterPill(context, isRussian() ? "За все время" : "All time");
            subTabRow2.addView(btnSub2_0, new LinearLayout.LayoutParams(0, AndroidUtilities.dp(30), 1.0f));
            subTabRow2.addView(btnSub2_1, new LinearLayout.LayoutParams(0, AndroidUtilities.dp(30), 1.0f));
            root.addView(subTabRow2, LayoutHelper.createLinear(MP, WC, 0, 0, 0, 12));

            btnSub1_0.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    if (selectedCardType == CARD_STREAK) streakStyle = 0;
                    else if (selectedCardType == CARD_OVERVIEW) overviewPeriod = 0;
                    else if (selectedCardType == CARD_TOP) topTarget = 0;
                    updateSubTabButtons();
                    updatePreview();
                }
            });

            btnSub1_1.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    if (selectedCardType == CARD_STREAK) streakStyle = 1;
                    else if (selectedCardType == CARD_OVERVIEW) overviewPeriod = 1;
                    else if (selectedCardType == CARD_TOP) topTarget = 1;
                    updateSubTabButtons();
                    updatePreview();
                }
            });

            btnSub2_0.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    topPeriod = 0;
                    updateSubTabButtons();
                    updatePreview();
                }
            });

            btnSub2_1.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    topPeriod = 1;
                    updateSubTabButtons();
                    updatePreview();
                }
            });

            // 5. Preview Card View
            FrameLayout previewCard = new FrameLayout(context);
            previewCard.setBackground(Theme.createRoundRectDrawable(AndroidUtilities.dp(16), Theme.getColor(Theme.key_windowBackgroundWhite)));
            previewCard.setPadding(AndroidUtilities.dp(4), AndroidUtilities.dp(4), AndroidUtilities.dp(4), AndroidUtilities.dp(4));

            previewView = new CardPreviewView(context);
            previewCard.addView(previewView, LayoutHelper.createFrame(MP, WC));
            root.addView(previewCard, LayoutHelper.createLinear(MP, WC, 0, 0, 0, 16));

            // 6. Action Buttons: [ 💾 Сохранить ]  [ ↗ Поделиться ]
            LinearLayout actionsRow = new LinearLayout(context);
            actionsRow.setOrientation(LinearLayout.HORIZONTAL);

            TextView btnSave = new TextView(context);
            btnSave.setText(isRussian() ? "💾 Сохранить в галерею" : "💾 Save to Gallery");
            btnSave.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 14);
            btnSave.setTypeface(Typeface.DEFAULT_BOLD);
            btnSave.setGravity(Gravity.CENTER);
            btnSave.setTextColor(Color.WHITE);
            btnSave.setBackground(createPillDrawable(0xFF475569, AndroidUtilities.dp(12)));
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
            btnShare.setBackground(createPillDrawable(Theme.getColor(Theme.key_featuredStickers_addButton), AndroidUtilities.dp(12)));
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
            updateSettingsUI();
            updateTypeButtons();
            updateSubTabRows();
            updatePreview();

            return fragmentView;
        }

        private void buildSettingsCard(final Context context, LinearLayout parent) {
            boolean isRu = isRussian();
            LinearLayout card = new LinearLayout(context);
            card.setOrientation(LinearLayout.VERTICAL);
            card.setBackground(Theme.createRoundRectDrawable(AndroidUtilities.dp(14), Theme.getColor(Theme.key_windowBackgroundWhite)));
            card.setPadding(AndroidUtilities.dp(12), AndroidUtilities.dp(10), AndroidUtilities.dp(12), AndroidUtilities.dp(10));

            TextView header = MusicStatsActivity.createCardHeader(context, isRu ? "НАСТРОЙКИ КАРТОЧКИ" : "CARD SETTINGS");
            header.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 12);
            header.setPadding(0, 0, 0, AndroidUtilities.dp(8));
            card.addView(header);

            // Row 1: Avatar
            LinearLayout rowAvatar = new LinearLayout(context);
            rowAvatar.setOrientation(LinearLayout.HORIZONTAL);
            rowAvatar.setGravity(Gravity.CENTER_VERTICAL);
            rowAvatar.setPadding(0, 0, 0, AndroidUtilities.dp(6));

            TextView lblAvatar = new TextView(context);
            lblAvatar.setText(isRu ? "Аватарка:" : "Avatar:");
            lblAvatar.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13);
            lblAvatar.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteBlackText));
            rowAvatar.addView(lblAvatar, new LinearLayout.LayoutParams(0, WC, 1.0f));

            btnAvatarToggle = MusicStatsActivity.createFilterPill(context, "");
            btnAvatarToggle.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    sShowAvatar = !sShowAvatar;
                    updateSettingsUI();
                    updatePreview();
                }
            });
            rowAvatar.addView(btnAvatarToggle, LayoutHelper.createLinear(WC, 28, 0, 0, 6, 0));

            btnAvatarPick = MusicStatsActivity.createFilterPill(context, isRu ? "Из галереи" : "Gallery");
            btnAvatarPick.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    try {
                        Intent intent = new Intent(Intent.ACTION_PICK);
                        intent.setType("image/*");
                        startActivityForResult(intent, REQUEST_PICK_AVATAR);
                    } catch (Throwable t) {
                        FileLog.e(t);
                    }
                }
            });
            rowAvatar.addView(btnAvatarPick, LayoutHelper.createLinear(WC, 28, 0, 0, 6, 0));

            btnAvatarReset = MusicStatsActivity.createFilterPill(context, isRu ? "Сброс" : "Reset");
            btnAvatarReset.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    sCustomAvatar = null;
                    updateSettingsUI();
                    updatePreview();
                }
            });
            rowAvatar.addView(btnAvatarReset, LayoutHelper.createLinear(WC, 28));
            card.addView(rowAvatar);

            // Row 2: Username
            LinearLayout rowUsername = new LinearLayout(context);
            rowUsername.setOrientation(LinearLayout.HORIZONTAL);
            rowUsername.setGravity(Gravity.CENTER_VERTICAL);
            rowUsername.setPadding(0, 0, 0, AndroidUtilities.dp(6));

            TextView lblUsername = new TextView(context);
            lblUsername.setText(isRu ? "Юзернейм:" : "Username:");
            lblUsername.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13);
            lblUsername.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteBlackText));
            rowUsername.addView(lblUsername, new LinearLayout.LayoutParams(0, WC, 1.0f));

            btnUsernameToggle = MusicStatsActivity.createFilterPill(context, "");
            btnUsernameToggle.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    sShowUsername = !sShowUsername;
                    updateSettingsUI();
                    updatePreview();
                }
            });
            rowUsername.addView(btnUsernameToggle, LayoutHelper.createLinear(WC, 28, 0, 0, 6, 0));

            btnUsernameEdit = MusicStatsActivity.createFilterPill(context, isRu ? "Изменить" : "Edit");
            btnUsernameEdit.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    AlertDialog.Builder b = new AlertDialog.Builder(context);
                    b.setTitle(isRussian() ? "Имя пользователя" : "Username");
                    final EditText et = new EditText(context);
                    et.setText(sCustomUsername != null ? sCustomUsername : getDefaultUsername());
                    et.setSingleLine(true);
                    et.setTextColor(Theme.getColor(Theme.key_dialogTextBlack));
                    FrameLayout frame = new FrameLayout(context);
                    frame.setPadding(AndroidUtilities.dp(20), AndroidUtilities.dp(10), AndroidUtilities.dp(20), AndroidUtilities.dp(10));
                    frame.addView(et, LayoutHelper.createFrame(MP, WC));
                    b.setView(frame);
                    b.setPositiveButton(isRussian() ? "Сохранить" : "Save", new DialogInterface.OnClickListener() {
                        @Override
                        public void onClick(DialogInterface dialog, int which) {
                            String input = et.getText().toString().trim();
                            if (!TextUtils.isEmpty(input)) {
                                sCustomUsername = input;
                            } else {
                                sCustomUsername = null;
                            }
                            updateSettingsUI();
                            updatePreview();
                        }
                    });
                    b.setNegativeButton(isRussian() ? "Отмена" : "Cancel", null);
                    showDialog(b.create());
                }
            });
            rowUsername.addView(btnUsernameEdit, LayoutHelper.createLinear(WC, 28, 0, 0, 6, 0));

            btnUsernameReset = MusicStatsActivity.createFilterPill(context, isRu ? "Сброс" : "Reset");
            btnUsernameReset.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    sCustomUsername = null;
                    updateSettingsUI();
                    updatePreview();
                }
            });
            rowUsername.addView(btnUsernameReset, LayoutHelper.createLinear(WC, 28));
            card.addView(rowUsername);

            // Row 3: Background
            LinearLayout rowBg = new LinearLayout(context);
            rowBg.setOrientation(LinearLayout.HORIZONTAL);
            rowBg.setGravity(Gravity.CENTER_VERTICAL);

            TextView lblBg = new TextView(context);
            lblBg.setText(isRu ? "Фон:" : "Background:");
            lblBg.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13);
            lblBg.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteBlackText));
            rowBg.addView(lblBg, new LinearLayout.LayoutParams(0, WC, 1.0f));

            btnBgGradient = MusicStatsActivity.createFilterPill(context, isRu ? "Градиент" : "Gradient");
            btnBgGradient.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    sIsCustomBg = false;
                    updateSettingsUI();
                    updatePreview();
                }
            });
            rowBg.addView(btnBgGradient, LayoutHelper.createLinear(WC, 28, 0, 0, 6, 0));

            btnBgPick = MusicStatsActivity.createFilterPill(context, isRu ? "Из галереи" : "Gallery");
            btnBgPick.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    try {
                        Intent intent = new Intent(Intent.ACTION_PICK);
                        intent.setType("image/*");
                        startActivityForResult(intent, REQUEST_PICK_BG);
                    } catch (Throwable t) {
                        FileLog.e(t);
                    }
                }
            });
            rowBg.addView(btnBgPick, LayoutHelper.createLinear(WC, 28, 0, 0, 6, 0));

            btnBgReset = MusicStatsActivity.createFilterPill(context, isRu ? "Сброс" : "Reset");
            btnBgReset.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    sCustomBg = null;
                    sIsCustomBg = false;
                    updateSettingsUI();
                    updatePreview();
                }
            });
            rowBg.addView(btnBgReset, LayoutHelper.createLinear(WC, 28));
            card.addView(rowBg);

            parent.addView(card, LayoutHelper.createLinear(MP, WC, 0, 0, 0, 8));
        }

        private void updateSettingsUI() {
            boolean isRu = isRussian();
            if (btnAvatarToggle != null) {
                btnAvatarToggle.setText(sShowAvatar ? (isRu ? "Вкл" : "On") : (isRu ? "Выкл" : "Off"));
                MusicStatsActivity.applyPillStyle(btnAvatarToggle, sShowAvatar);
                btnAvatarPick.setVisibility(sShowAvatar ? View.VISIBLE : View.GONE);
                btnAvatarReset.setVisibility((sShowAvatar && sCustomAvatar != null) ? View.VISIBLE : View.GONE);
            }
            if (btnUsernameToggle != null) {
                btnUsernameToggle.setText(sShowUsername ? (isRu ? "Вкл" : "On") : (isRu ? "Выкл" : "Off"));
                MusicStatsActivity.applyPillStyle(btnUsernameToggle, sShowUsername);
                btnUsernameEdit.setVisibility(sShowUsername ? View.VISIBLE : View.GONE);
                btnUsernameReset.setVisibility((sShowUsername && sCustomUsername != null) ? View.VISIBLE : View.GONE);
            }
            if (btnBgGradient != null) {
                MusicStatsActivity.applyPillStyle(btnBgGradient, !sIsCustomBg);
                MusicStatsActivity.applyPillStyle(btnBgPick, sIsCustomBg);
                btnBgReset.setVisibility((sIsCustomBg || sCustomBg != null) ? View.VISIBLE : View.GONE);
            }
        }

        @Override
        public void onActivityResultFragment(int requestCode, int resultCode, Intent data) {
            if (resultCode == Activity.RESULT_OK && data != null && data.getData() != null) {
                try {
                    Activity act = getParentActivity();
                    if (act == null && LaunchActivity.instance != null) act = LaunchActivity.instance;
                    if (act != null) {
                        InputStream is = act.getContentResolver().openInputStream(data.getData());
                        Bitmap b = BitmapFactory.decodeStream(is);
                        if (is != null) is.close();
                        if (b != null) {
                            if (requestCode == REQUEST_PICK_AVATAR) {
                                sCustomAvatar = b;
                            } else if (requestCode == REQUEST_PICK_BG) {
                                sCustomBg = b;
                                sIsCustomBg = true;
                            }
                            updateSettingsUI();
                            updatePreview();
                        }
                    }
                } catch (Throwable t) {
                    FileLog.e(t);
                }
            }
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

        private void updateSubTabRows() {
            if (subTabRow1 == null) return;
            boolean isRu = isRussian();

            if (selectedCardType == CARD_STREAK) {
                subTabRow1.setVisibility(View.VISIBLE);
                subTabRow2.setVisibility(View.GONE);
                btnSub1_0.setText(isRu ? "Стиль 1" : "Style 1");
                btnSub1_1.setText(isRu ? "Стиль 2" : "Style 2");
            } else if (selectedCardType == CARD_OVERVIEW) {
                subTabRow1.setVisibility(View.VISIBLE);
                subTabRow2.setVisibility(View.GONE);
                btnSub1_0.setText(isRu ? "За сегодня" : "Today");
                btnSub1_1.setText(isRu ? "За все время" : "All Time");
            } else if (selectedCardType == CARD_TOP) {
                subTabRow1.setVisibility(View.VISIBLE);
                subTabRow2.setVisibility(View.VISIBLE);
                btnSub1_0.setText(isRu ? "Песни" : "Tracks");
                btnSub1_1.setText(isRu ? "Исполнители" : "Artists");
                btnSub2_0.setText(isRu ? "За сегодня" : "Today");
                btnSub2_1.setText(isRu ? "За все время" : "All Time");
            } else {
                subTabRow1.setVisibility(View.GONE);
                subTabRow2.setVisibility(View.GONE);
            }
            updateSubTabButtons();
        }

        private void updateSubTabButtons() {
            if (selectedCardType == CARD_STREAK) {
                MusicStatsActivity.applyPillStyle(btnSub1_0, streakStyle == 0);
                MusicStatsActivity.applyPillStyle(btnSub1_1, streakStyle == 1);
            } else if (selectedCardType == CARD_OVERVIEW) {
                MusicStatsActivity.applyPillStyle(btnSub1_0, overviewPeriod == 0);
                MusicStatsActivity.applyPillStyle(btnSub1_1, overviewPeriod == 1);
            } else if (selectedCardType == CARD_TOP) {
                MusicStatsActivity.applyPillStyle(btnSub1_0, topTarget == 0);
                MusicStatsActivity.applyPillStyle(btnSub1_1, topTarget == 1);
                MusicStatsActivity.applyPillStyle(btnSub2_0, topPeriod == 0);
                MusicStatsActivity.applyPillStyle(btnSub2_1, topPeriod == 1);
            }
        }

        private void updatePreview() {
            if (previewView != null) {
                Bitmap av = sCustomAvatar != null ? sCustomAvatar : getDefaultAvatar();
                String un = sCustomUsername != null ? sCustomUsername : getDefaultUsername();
                Bitmap bg = sIsCustomBg ? sCustomBg : null;
                previewView.update(selectedCardType, isDarkTheme,
                                   streakStyle, overviewPeriod, topTarget, topPeriod,
                                   isRussian(), sShowAvatar, sShowUsername, av, un, bg);
            }
        }

        private Bitmap renderCardBitmap() {
            Bitmap bmp = Bitmap.createBitmap(1080, 1350, Bitmap.Config.ARGB_8888);
            Canvas canvas = new Canvas(bmp);
            Bitmap av = sCustomAvatar != null ? sCustomAvatar : getDefaultAvatar();
            String un = sCustomUsername != null ? sCustomUsername : getDefaultUsername();
            Bitmap bg = sIsCustomBg ? sCustomBg : null;
            new CardDrawer().draw(canvas, 1080, 1350, isDarkTheme,
                                  selectedCardType, streakStyle, overviewPeriod, topTarget, topPeriod,
                                  isRussian(), sShowAvatar, sShowUsername, av, un, bg);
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

}
'''

java_path = r"code/java.java"
with open(java_path, "r", encoding="utf-8") as f:
    code = f.read()

# Find start of CardDrawer
idx = code.find("    // CardDrawer: High-resolution vector renderer for shareable cards")
if idx == -1:
    idx = code.find("    public static class CardDrawer {")
    assert idx != -1, "CardDrawer not found"
    # Find start of line
    idx = code.rfind("\n", 0, idx) + 1

code_before = code[:idx]
new_full_code = code_before + new_card_code

with open(java_path, "w", encoding="utf-8") as f:
    f.write(new_full_code)

print("Card system successfully rewritten!")
