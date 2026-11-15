with open('code/java.java', 'r', encoding='utf-8') as f:
    text = f.read()

# 1. Add ActionBarMenu import
if 'import org.telegram.ui.ActionBar.ActionBarMenu;' not in text:
    target_imp = 'import org.telegram.ui.ActionBar.ActionBar;'
    assert target_imp in text
    text = text.replace(target_imp, target_imp + '\nimport org.telegram.ui.ActionBar.ActionBarMenu;')

# 2. Fix createButtonDrawable -> createPillDrawable
text = text.replace('createButtonDrawable(Theme.getColor(Theme.key_featuredStickers_addButton), AndroidUtilities.dp(12))', 'createPillDrawable(Theme.getColor(Theme.key_featuredStickers_addButton), AndroidUtilities.dp(12))')
text = text.replace('MusicStatsActivity.createButtonDrawable(0xFF475569, AndroidUtilities.dp(12))', 'createPillDrawable(0xFF475569, AndroidUtilities.dp(12))')
text = text.replace('MusicStatsActivity.createButtonDrawable(Theme.getColor(Theme.key_featuredStickers_addButton), AndroidUtilities.dp(12))', 'createPillDrawable(Theme.getColor(Theme.key_featuredStickers_addButton), AndroidUtilities.dp(12))')

# 3. Fix formatStreakDays call
text = text.replace('MusicStatsActivity.formatStreakDays(streak, isRu)', 'formatStreakDays(streak, isRu)')

with open('code/java.java', 'w', encoding='utf-8') as f:
    f.write(text)

print('Fixes applied successfully!')
