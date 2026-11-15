import sys

# Read code/java.java
with open('code/java.java', 'r', encoding='utf-8') as f:
    text = f.read()

# 1. Update version
text = text.replace('public static final String VERSION = "1.0.13";', 'public static final String VERSION = "1.0.14";')
text = text.replace('public static final int VERSION_CODE = 14;', 'public static final int VERSION_CODE = 15;')

# 2. Imports
import_target = 'import android.content.SharedPreferences;'
import_replacement = '''import android.content.ContentValues;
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
if import_replacement not in text:
    assert import_target in text
    text = text.replace(import_target, import_replacement, 1)

# 3. getResDrawable helper
old_get_music_icon = '''    public static int getMusicStatsIconRes() {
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
        Context ctx = ApplicationLoader.applicationContext;
        if (ctx != null) {
            String[] pkgs = new String[]{ctx.getPackageName(), "org.telegram.messenger", "com.exteragram.messenger", "com.radolyn.ayugram"};
            for (String name : candNames) {
                for (String pkg : pkgs) {
                    if (pkg == null) continue;
                    try {
                        int res = ctx.getResources().getIdentifier(name, "drawable", pkg);
                        if (res != 0) return res;
                    } catch (Throwable ignored) {}
                }
            }
        }
        return 0;
    }'''

new_get_music_icon = '''    public static int getResDrawable(String... candNames) {
        if (candNames == null) return 0;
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
        Context ctx = ApplicationLoader.applicationContext;
        if (ctx != null) {
            String[] pkgs = new String[]{ctx.getPackageName(), "org.telegram.messenger", "com.exteragram.messenger", "com.radolyn.ayugram"};
            for (String name : candNames) {
                for (String pkg : pkgs) {
                    if (pkg == null) continue;
                    try {
                        int res = ctx.getResources().getIdentifier(name, "drawable", pkg);
                        if (res != 0) return res;
                    } catch (Throwable ignored) {}
                }
            }
        }
        return 0;
    }

    public static int getMusicStatsIconRes() {
        return getResDrawable("msg_filled_data_music", "filter_note", "files_music", "search_music_filled", "msg_round_play_m");
    }'''

if old_get_music_icon.replace('\n', '\r\n') in text:
    text = text.replace(old_get_music_icon.replace('\n', '\r\n'), new_get_music_icon.replace('\n', '\r\n'))
elif old_get_music_icon in text:
    text = text.replace(old_get_music_icon, new_get_music_icon)
else:
    raise ValueError('old_get_music_icon not found')

# 4. Helpers for gallery and sharing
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

music_stats_anchor = '    // UI: MusicStatsActivity (BaseFragment)'
assert music_stats_anchor in text
if 'public static boolean saveBitmapToGallery' not in text:
    text = text.replace(music_stats_anchor, save_helpers + '\n' + music_stats_anchor, 1)

# 5. Add Share action to ActionBar in MusicStatsActivity
action_bar_old = '''            if (actionBar == null) {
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

action_bar_new = '''            if (actionBar == null) {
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

if action_bar_old.replace('\n', '\r\n') in text:
    text = text.replace(action_bar_old.replace('\n', '\r\n'), action_bar_new.replace('\n', '\r\n'))
elif action_bar_old in text:
    text = text.replace(action_bar_old, action_bar_new)

# 6. Streak header with Share button
streak_old = '''        private void buildStreakCard(Context context, LinearLayout parent) {
            LinearLayout card = createCardLayout(context);
            parent.addView(card, LayoutHelper.createLinear(MP, WC, 0, 0, 0, 12));

            TextView header = createCardHeader(context, isRussian() ? "УДАРНЫЙ РЕЖИМ" : "STREAK");
            card.addView(header);'''

streak_new = '''        private void buildStreakCard(Context context, LinearLayout parent) {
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

if streak_old.replace('\n', '\r\n') in text:
    text = text.replace(streak_old.replace('\n', '\r\n'), streak_new.replace('\n', '\r\n'))
elif streak_old in text:
    text = text.replace(streak_old, streak_new)

# 7. Card 8 Share banner in MusicStatsActivity
cards_old = '''            // Card 7: All-time Stats
            buildAllTimeCard(context, content);

            refreshAllUI();'''

cards_new = '''            // Card 7: All-time Stats
            buildAllTimeCard(context, content);

            // Card 8: Share Stats Banner
            buildShareBannerCard(context, content);

            refreshAllUI();'''

if cards_old.replace('\n', '\r\n') in text:
    text = text.replace(cards_old.replace('\n', '\r\n'), cards_new.replace('\n', '\r\n'))
elif cards_old in text:
    text = text.replace(cards_old, cards_new)

share_banner_method = '''        private void buildShareBannerCard(Context context, LinearLayout parent) {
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
'''

after_all_time_old = '''            card.addView(row);
        }

        private LinearLayout createStatColumn(Context context, String label) {'''

after_all_time_new = '''            card.addView(row);
        }

''' + share_banner_method + '''
        private LinearLayout createStatColumn(Context context, String label) {'''

if after_all_time_old.replace('\n', '\r\n') in text:
    text = text.replace(after_all_time_old.replace('\n', '\r\n'), after_all_time_new.replace('\n', '\r\n'))
elif after_all_time_old in text:
    text = text.replace(after_all_time_old, after_all_time_new)

with open('code/java.java', 'w', encoding='utf-8') as f:
    f.write(text)

print('Part 1 applied successfully!')
