# -*- coding: utf-8 -*-
with open('code/java.java', 'r', encoding='utf-8') as f:
    text = f.read()

# 1. Fix pyOpenAudioPlayer using reflection
old_open_player = '''                    AudioPlayerAlert alert = new AudioPlayerAlert(ctx, null);
                    alert.show();'''

new_open_player = '''                    Class<?> apaCls = Class.forName("org.telegram.ui.Components.AudioPlayerAlert");
                    Constructor<?> ctor = apaCls.getConstructor(Context.class, Theme.ResourcesProvider.class);
                    Object alert = ctor.newInstance(ctx, null);
                    Method mShow = apaCls.getMethod("show");
                    mShow.invoke(alert);'''

if old_open_player in text:
    text = text.replace(old_open_player, new_open_player)
    print("Replaced old_open_player")
else:
    print("WARNING: old_open_player not found")

# 2. Make createFilterPill and applyPillStyle public static in MusicStatsActivity
text = text.replace('private TextView createFilterPill(Context context, String text) {', 'public static TextView createFilterPill(Context context, String text) {')
text = text.replace('private void applyPillStyle(TextView tv, boolean selected) {', 'public static void applyPillStyle(TextView tv, boolean selected) {')

# 3. In FullTopSongsActivity call MusicStatsActivity.createFilterPill and MusicStatsActivity.applyPillStyle
text = text.replace('btnToday = createFilterPill(context,', 'btnToday = MusicStatsActivity.createFilterPill(context,')
text = text.replace('btnAllTime = createFilterPill(context,', 'btnAllTime = MusicStatsActivity.createFilterPill(context,')
text = text.replace('applyPillStyle(btnToday,', 'MusicStatsActivity.applyPillStyle(btnToday,')
text = text.replace('applyPillStyle(btnAllTime,', 'MusicStatsActivity.applyPillStyle(btnAllTime,')

# Ensure Constructor is imported
if 'import java.lang.reflect.Constructor;' not in text:
    text = text.replace('import java.lang.reflect.Method;', 'import java.lang.reflect.Constructor;\nimport java.lang.reflect.Method;')

with open('code/java.java', 'w', encoding='utf-8') as f:
    f.write(text)

print('Updated java fixes!')
