import re

with open('code/java.java', 'r', encoding='utf-8') as f:
    text = f.read()

# 1. Update version to 1.0.14 and 15
assert 'public static final String VERSION = "1.0.13";' in text
assert 'public static final int VERSION_CODE = 14;' in text
text = text.replace('public static final String VERSION = "1.0.13";', 'public static final String VERSION = "1.0.14";')
text = text.replace('public static final int VERSION_CODE = 14;', 'public static final int VERSION_CODE = 15;')

# 2. Add imports
imports_anchor = 'import android.content.SharedPreferences;'
new_imports = '''import android.content.ContentValues;
import android.content.Intent;
import android.graphics.Bitmap;
import android.graphics.LinearGradient;
import android.graphics.Shader;
import android.net.Uri;
import android.os.Build;
import android.os.Environment;
import android.provider.MediaStore;
import android.widget.Toast;
import java.io.OutputStream;
import android.content.SharedPreferences;'''

assert imports_anchor in text
text = text.replace(imports_anchor, new_imports, 1)

# 3. Add getResDrawable helper if not present
res_helper_target = '''    public static int getMusicStatsIconRes() {
        int iconRes = 0;
        String[] candNames = new String[]{
            "msg_filled_data_music",
            "filter_note",
            "files_music",
            "search_music_filled",
            "msg_round_play_m"
        };
        try {
            Class<?> rDraw = Class.forName("org.telegram.messenger.R$drawable");
            for (String name : candNames) {
                try {
                    int res = rDraw.getField(name).getInt(null);
                    if (res != 0) return res;
                } catch (Throwable ignored) {}
            }
        } catch (Throwable ignored) {}
        return 0;
    }'''

res_helper_replacement = '''    public static int getResDrawable(String... candNames) {
        try {
            Class<?> rDraw = Class.forName("org.telegram.messenger.R$drawable");
            for (String name : candNames) {
                try {
                    Field f = rDraw.getField(name);
                    int res = f.getInt(null);
                    if (res != 0) return res;
                } catch (Throwable ignored) {}
            }
        } catch (Throwable ignored) {}
        return 0;
    }

    public static int getMusicStatsIconRes() {
        return getResDrawable("msg_filled_data_music", "filter_note", "files_music", "search_music_filled", "msg_round_play_m");
    }'''

if res_helper_target.replace('\n', '\r\n') in text:
    text = text.replace(res_helper_target.replace('\n', '\r\n'), res_helper_replacement.replace('\n', '\r\n'))
elif res_helper_target in text:
    text = text.replace(res_helper_target, res_helper_replacement)
else:
    raise ValueError('res_helper_target not found')

# 4. Add saveBitmapToGallery and shareBitmap helper methods
save_helpers = '''    public static boolean saveBitmapToGallery(Context context, Bitmap bitmap, String baseName) {
        if (context == null || bitmap == null) return false;
        try {
            String fileName = baseName + "_" + System.currentTimeMillis() + ".png";
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
                ContentValues values = new ContentValues();
                values.put(MediaStore.Images.Media.DISPLAY_NAME, fileName);
                values.put(MediaStore.Images.Media.MIME_TYPE, "image/png");
                values.put(MediaStore.Images.Media.RELATIVE_PATH, Environment.DIRECTORY_PICTURES + "/MusicStats");
                values.put(MediaStore.Images.Media.IS_PENDING, 1);

                Uri uri = context.getContentResolver().insert(MediaStore.Images.Media.EXTERNAL_CONTENT_URI, values);
                if (uri != null) {
                    OutputStream os = context.getContentResolver().openOutputStream(uri);
                    if (os != null) {
                        bitmap.compress(Bitmap.CompressFormat.PNG, 100, os);
                        os.flush();
                        os.close();
                    }
                    values.clear();
                    values.put(MediaStore.Images.Media.IS_PENDING, 0);
                    context.getContentResolver().update(uri, values, null, null);
                    return true;
                }
            }

            File picturesDir = Environment.getExternalStoragePublicDirectory(Environment.DIRECTORY_PICTURES);
            File statsDir = new File(picturesDir, "MusicStats");
            if (!statsDir.exists()) statsDir.mkdirs();
            File outFile = new File(statsDir, fileName);
            FileOutputStream fos = new FileOutputStream(outFile);
            bitmap.compress(Bitmap.CompressFormat.PNG, 100, fos);
            fos.flush();
            fos.close();
            AndroidUtilities.addMediaToGallery(outFile);
            return true;
        } catch (Throwable t) {
            FileLog.e(t);
            try {
                File fallbackFile = AndroidUtilities.generatePicturePath();
                FileOutputStream fos = new FileOutputStream(fallbackFile);
                bitmap.compress(Bitmap.CompressFormat.PNG, 100, fos);
                fos.flush();
                fos.close();
                AndroidUtilities.addMediaToGallery(fallbackFile);
                return true;
            } catch (Throwable t2) {
                FileLog.e(t2);
                return false;
            }
        }
    }

    public static void shareBitmap(Context context, Bitmap bitmap, String fileName, boolean isRu) {
        if (context == null || bitmap == null) return;
        try {
            Uri shareUri = AndroidUtilities.getBitmapShareUri(bitmap, fileName + ".png", Bitmap.CompressFormat.PNG);
            if (shareUri != null) {
                Intent intent = new Intent(Intent.ACTION_SEND);
                intent.setType("image/png");
                intent.putExtra(Intent.EXTRA_STREAM, shareUri);
                intent.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
                Intent chooser = Intent.createChooser(intent, isRu ? "Поделиться статистикой" : "Share Statistics");
                chooser.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
                context.startActivity(chooser);
            }
        } catch (Throwable t) {
            FileLog.e(t);
        }
    }

    public static String truncateText(String text, Paint paint, float maxWidth) {
        if (text == null) return "";
        if (paint.measureText(text) <= maxWidth) return text;
        String ellipsis = "…";
        float ellipsisWidth = paint.measureText(ellipsis);
        int len = text.length();
        while (len > 0 && paint.measureText(text.substring(0, len)) + ellipsisWidth > maxWidth) {
            len--;
        }
        return text.substring(0, len) + ellipsis;
    }
'''

# Insert save_helpers before MusicStatsActivity
music_stats_activity_anchor = '    // UI: MusicStatsActivity (BaseFragment)'
assert music_stats_activity_anchor in text
text = text.replace(music_stats_activity_anchor, save_helpers + '\n' + music_stats_activity_anchor, 1)

# 5. Update MusicStatsActivity.createView to add ActionBar Share item & card 8
target_action_bar = '''            if (actionBar == null) {
                actionBar = createActionBar(context);
            }
            actionBar.setBackButtonDrawable(new BackDrawable(false));
            actionBar.setTitle(isRussian() ? "Статистика музыки" : "Music Stats");
            actionBar.setActionBarMenuOnItemClick(new ActionBar.ActionBarMenuOnItemClick() { // from class: com.exteraplugins.music_stats.Main.MusicStatsActivity.2
                @Override
                public void onItemClick(int id) {
                    if (id == -1) {
                        finishFragment();
                    }
                }
            });'''

replacement_action_bar = '''            if (actionBar == null) {
                actionBar = createActionBar(context);
            }
            actionBar.setBackButtonDrawable(new BackDrawable(false));
            actionBar.setTitle(isRussian() ? "Статистика музыки" : "Music Stats");

            ActionBarMenu menu = actionBar.createMenu();
            int shareIconRes = getResDrawable("msg_share", "ic_share", "msg_share_outline", "share", "msg_forward");
            if (shareIconRes != 0) {
                menu.addItem(1, shareIconRes);
            }

            actionBar.setActionBarMenuOnItemClick(new ActionBar.ActionBarMenuOnItemClick() { // from class: com.exteraplugins.music_stats.Main.MusicStatsActivity.2
                @Override
                public void onItemClick(int id) {
                    if (id == -1) {
                        finishFragment();
                    } else if (id == 1) {
                        presentFragment(new ShareStatsActivity());
                    }
                }
            });'''

if target_action_bar.replace('\n', '\r\n') in text:
    text = text.replace(target_action_bar.replace('\n', '\r\n'), replacement_action_bar.replace('\n', '\r\n'))
elif target_action_bar in text:
    text = text.replace(target_action_bar, replacement_action_bar)
else:
    raise ValueError('target_action_bar not found')

# 6. Add Share button on Streak card and Card 8 at the bottom of MusicStatsActivity
target_cards_list = '''            // Card 7: All-time Stats
            buildAllTimeCard(context, content);

            refreshAllUI();'''

replacement_cards_list = '''            // Card 7: All-time Stats
            buildAllTimeCard(context, content);

            // Card 8: Share Stats Banner
            buildShareBannerCard(context, content);

            refreshAllUI();'''

if target_cards_list.replace('\n', '\r\n') in text:
    text = text.replace(target_cards_list.replace('\n', '\r\n'), replacement_cards_list.replace('\n', '\r\n'))
elif target_cards_list in text:
    text = text.replace(target_cards_list, replacement_cards_list)
else:
    raise ValueError('target_cards_list not found')

# Add share button to buildStreakCard
target_streak_header = '''        private void buildStreakCard(Context context, LinearLayout parent) {
            LinearLayout card = createCardLayout(context);
            parent.addView(card, LayoutHelper.createLinear(MP, WC, 0, 0, 0, 12));

            TextView header = createCardHeader(context, isRussian() ? "УДАРНЫЙ РЕЖИМ" : "STREAK");
            card.addView(header);'''

replacement_streak_header = '''        private void buildStreakCard(Context context, LinearLayout parent) {
            LinearLayout card = createCardLayout(context);
            parent.addView(card, LayoutHelper.createLinear(MP, WC, 0, 0, 0, 12));

            LinearLayout headerRow = new LinearLayout(context);
            headerRow.setOrientation(LinearLayout.HORIZONTAL);
            headerRow.setGravity(Gravity.CENTER_VERTICAL);

            TextView header = createCardHeader(context, isRussian() ? "УДАРНЫЙ РЕЖИМ" : "STREAK");
            headerRow.addView(header, new LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1.0f));

            TextView shareStreakBtn = new TextView(context);
            shareStreakBtn.setText(isRussian() ? "Поделиться →" : "Share →");
            shareStreakBtn.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 12);
            shareStreakBtn.setTextColor(Theme.getColor(Theme.key_featuredStickers_addButton));
            shareStreakBtn.setTypeface(Typeface.DEFAULT_BOLD);
            shareStreakBtn.setPadding(AndroidUtilities.dp(8), AndroidUtilities.dp(4), AndroidUtilities.dp(8), AndroidUtilities.dp(4));
            shareStreakBtn.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    presentFragment(new ShareStatsActivity(ShareStatsActivity.CARD_STREAK));
                }
            });
            headerRow.addView(shareStreakBtn);
            card.addView(headerRow);'''

if target_streak_header.replace('\n', '\r\n') in text:
    text = text.replace(target_streak_header.replace('\n', '\r\n'), replacement_streak_header.replace('\n', '\r\n'))
elif target_streak_header in text:
    text = text.replace(target_streak_header, replacement_streak_header)
else:
    raise ValueError('target_streak_header not found')

# Add buildShareBannerCard method inside MusicStatsActivity
target_after_all_time = '''            card.addView(row);
        }

        private LinearLayout createStatColumn(Context context, String label) {'''

replacement_after_all_time = '''            card.addView(row);
        }

        private void buildShareBannerCard(Context context, LinearLayout parent) {
            LinearLayout card = createCardLayout(context);
            parent.addView(card, LayoutHelper.createLinear(MP, WC, 0, 12, 0, 12));

            TextView header = createCardHeader(context, isRussian() ? "ПОДЕЛИТЬСЯ СТАТИСТИКОЙ" : "SHARE STATS");
            card.addView(header);

            TextView desc = new TextView(context);
            desc.setText(isRussian() ? "Создайте красивую картинку с вашим ударным режимом, топом песен или рекордами для друзей и историй." : "Create a stylish card with your streak, top tracks, or records to share with friends.");
            desc.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13);
            desc.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteGrayText));
            desc.setPadding(0, AndroidUtilities.dp(2), 0, AndroidUtilities.dp(12));
            card.addView(desc);

            TextView btn = new TextView(context);
            btn.setText(isRussian() ? "🖼️ Создать картинку статистики →" : "🖼️ Create Share Card →");
            btn.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 14);
            btn.setTypeface(Typeface.DEFAULT_BOLD);
            btn.setGravity(Gravity.CENTER);
            btn.setTextColor(Color.WHITE);
            btn.setBackground(createButtonDrawable(Theme.getColor(Theme.key_featuredStickers_addButton), AndroidUtilities.dp(12)));
            btn.setPadding(AndroidUtilities.dp(16), AndroidUtilities.dp(12), AndroidUtilities.dp(16), AndroidUtilities.dp(12));
            btn.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    presentFragment(new ShareStatsActivity());
                }
            });
            card.addView(btn);
        }

        private LinearLayout createStatColumn(Context context, String label) {'''

if target_after_all_time.replace('\n', '\r\n') in text:
    text = text.replace(target_after_all_time.replace('\n', '\r\n'), replacement_after_all_time.replace('\n', '\r\n'))
elif target_after_all_time in text:
    text = text.replace(target_after_all_time, replacement_after_all_time)
else:
    raise ValueError('target_after_all_time not found')

with open('code/java.java', 'w', encoding='utf-8') as f:
    f.write(text)

print('Updated base code in java.java successfully!')
