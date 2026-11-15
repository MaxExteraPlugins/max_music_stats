path = r"C:\Users\max\Desktop\ETG\PluginSystem\projects\music_stats\code\java.java"
with open(path, "r", encoding="utf-8") as f:
    text = f.read()

# 1. Update version
text = text.replace('public static final String VERSION = "1.0.1";', 'public static final String VERSION = "1.0.2";')
text = text.replace('public static final int VERSION_CODE = 2;', 'public static final int VERSION_CODE = 3;')

# 2. Update pyOpenStats
old_open_stats = """    public static void pyOpenStats() {
        AndroidUtilities.runOnUIThread(new Runnable() { // from class: com.exteraplugins.music_stats.Main.5
            @Override
            public void run() {
                try {
                    BaseFragment last = LaunchActivity.getLastFragment();
                    if (last != null) {
                        last.presentFragment(new MusicStatsActivity());
                    }
                } catch (Throwable t) {
                    FileLog.e(t);
                }
            }
        });
    }"""

new_open_stats = """    public static void pyOpenStats() {
        pyOpenStats(null);
    }

    public static void pyOpenStats(final View view) {
        AndroidUtilities.runOnUIThread(new Runnable() { // from class: com.exteraplugins.music_stats.Main.5
            @Override
            public void run() {
                try {
                    LaunchActivity activity = null;
                    if (view != null && view.getContext() instanceof LaunchActivity) {
                        activity = (LaunchActivity) view.getContext();
                    } else if (LaunchActivity.instance != null) {
                        activity = LaunchActivity.instance;
                    }

                    MusicStatsActivity fragment = new MusicStatsActivity();
                    if (activity != null) {
                        activity.presentFragment(fragment);
                        return;
                    }

                    BaseFragment last = LaunchActivity.getLastFragment();
                    if (last != null) {
                        last.presentFragment(fragment);
                    } else {
                        Log.e(TAG, "pyOpenStats: could not find activity or fragment to present");
                    }
                } catch (Throwable t) {
                    FileLog.e(t);
                    Log.e(TAG, "Error in pyOpenStats", t);
                }
            }
        });
    }"""

text = text.replace(old_open_stats, new_open_stats)

# 3. Ensure createActionBar check in createView
old_cv = """        @Override
        public View createView(Context context) {
            actionBar.setBackButtonDrawable(new BackDrawable(false));"""

new_cv = """        @Override
        public View createView(Context context) {
            if (actionBar == null) {
                actionBar = createActionBar(context);
            }
            actionBar.setBackButtonDrawable(new BackDrawable(false));"""

text = text.replace(old_cv, new_cv)

# 4. isEnabled always true
old_enabled = """        public boolean isEnabled() {
            return enabled;
        }"""
new_enabled = """        public boolean isEnabled() {
            return true;
        }"""
text = text.replace(old_enabled, new_enabled)

with open(path, "w", encoding="utf-8") as f:
    f.write(text)

print("code/java.java updated successfully")
