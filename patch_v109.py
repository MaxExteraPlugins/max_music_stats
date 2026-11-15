import re

# 1. Patch code/java.java
with open('code/java.java', 'r', encoding='utf-8') as f:
    java_src = f.read()

# Update version constants
java_src = re.sub(r'public static final String VERSION = "[^"]+";', 'public static final String VERSION = "1.0.9";', java_src)
java_src = re.sub(r'public static final int VERSION_CODE = \d+;', 'public static final int VERSION_CODE = 10;', java_src)

# Update hookAudioPlayerMenu to use param.args[0]
old_menu_hook = '''                        final Object itemOptions = param.getResult();
                        final MessageObject mo = (MessageObject) param.args[1];
                        if (itemOptions == null || mo == null || !mo.isMusic()) return;'''

new_menu_hook = '''                        final Object itemOptions = (param.args != null && param.args.length > 0) ? param.args[0] : null;
                        final MessageObject mo = (param.args != null && param.args.length > 1) ? (MessageObject) param.args[1] : null;
                        if (itemOptions == null || mo == null || !mo.isMusic()) return;'''

if old_menu_hook in java_src:
    java_src = java_src.replace(old_menu_hook, new_menu_hook)
    print("Replaced old_menu_hook")
else:
    print("WARNING: old_menu_hook not found")

# Add pyExportStats and separateAccounts helpers before pyImportStats
target_import = '    public static boolean pyImportStats(String json) {'
new_methods = '''    public static boolean separateAccounts = true;

    public static boolean isSeparateAccounts() {
        return separateAccounts;
    }

    public static void pySetSeparateAccounts(boolean separate) {
        separateAccounts = separate;
        if (ApplicationLoader.applicationContext != null) {
            ApplicationLoader.applicationContext
                    .getSharedPreferences("music_stats_prefs", 0)
                    .edit()
                    .putBoolean("separate_accounts", separate)
                    .apply();
        }
    }

    public static long getAccountKeyFor(int accountIndex) {
        if (!separateAccounts) {
            return 0L;
        }
        try {
            long uid = UserConfig.getInstance(accountIndex).getClientUserId();
            return uid != 0 ? uid : (long) accountIndex;
        } catch (Throwable t) {
            return (long) accountIndex;
        }
    }

    public static long getCurrentAccountKey() {
        return getAccountKeyFor(UserConfig.selectedAccount);
    }

    public static String pyExportStats() {
        try {
            return StatsStore.getInstance().toJson();
        } catch (Throwable t) {
            FileLog.e(t);
            return null;
        }
    }

    public static boolean pyImportStats(String json) {'''

if target_import in java_src:
    java_src = java_src.replace(target_import, new_methods)
    print("Added pyExportStats and pySetSeparateAccounts")
else:
    print("WARNING: target_import not found")

# Update StatsStore to handle per-account instances
old_store_def = '''    public static class StatsStore {
        private static final StatsStore INSTANCE = new StatsStore();
        private static final String PREFS_NAME = "music_stats_prefs";
        private static final String KEY_ENABLED = "tracking_enabled";
        private static final String KEY_SHOW_IN_SETTINGS = "show_in_settings";
        private static final String FILE_NAME = "music_stats_data.json";

        private Context context;
        private boolean enabled = true;
        private boolean showInSettings = true;'''

new_store_def = '''    public static class StatsStore {
        private static final Map<Long, StatsStore> STORES = new HashMap<Long, StatsStore>();
        private static final String PREFS_NAME = "music_stats_prefs";
        private static final String KEY_ENABLED = "tracking_enabled";
        private static final String KEY_SHOW_IN_SETTINGS = "show_in_settings";

        public static StatsStore getInstance() {
            return getInstance(getCurrentAccountKey());
        }

        public static StatsStore getInstance(long accountKey) {
            synchronized (STORES) {
                StatsStore store = STORES.get(accountKey);
                if (store == null) {
                    store = new StatsStore(accountKey);
                    if (ApplicationLoader.applicationContext != null) {
                        store.init(ApplicationLoader.applicationContext);
                    }
                    STORES.put(accountKey, store);
                }
                return store;
            }
        }

        private final long accountKey;
        private final String fileName;
        private Context context;
        private boolean enabled = true;
        private boolean showInSettings = true;

        public StatsStore() {
            this(0L);
        }

        public StatsStore(long accountKey) {
            this.accountKey = accountKey;
            if (accountKey == 0L) {
                this.fileName = "music_stats_data.json";
            } else {
                this.fileName = "music_stats_data_acc_" + accountKey + ".json";
            }
        }'''

if old_store_def in java_src:
    java_src = java_src.replace(old_store_def, new_store_def)
    print("Replaced StatsStore definition")
else:
    print("WARNING: old_store_def not found")

# Update StatsStore.init to load separate_accounts pref
old_init = '''        public void init(Context ctx) {
            this.context = ctx.getApplicationContext();
            SharedPreferences prefs = ctx.getSharedPreferences(PREFS_NAME, 0);
            this.enabled = prefs.getBoolean(KEY_ENABLED, true);
            this.showInSettings = prefs.getBoolean(KEY_SHOW_IN_SETTINGS, true);
            loadFromFile();
        }'''

new_init = '''        public void init(Context ctx) {
            this.context = ctx.getApplicationContext();
            SharedPreferences prefs = ctx.getSharedPreferences(PREFS_NAME, 0);
            this.enabled = prefs.getBoolean(KEY_ENABLED, true);
            this.showInSettings = prefs.getBoolean(KEY_SHOW_IN_SETTINGS, true);
            separateAccounts = prefs.getBoolean("separate_accounts", true);
            loadFromFile();
        }'''

if old_init in java_src:
    java_src = java_src.replace(old_init, new_init)
    print("Replaced StatsStore.init")
else:
    print("WARNING: old_init not found")

# Update StatsStore.reset to delete this.fileName instead of FILE_NAME
old_reset = '''            if (context != null) {
                try {
                    File file = new File(context.getFilesDir(), FILE_NAME);
                    if (file.exists()) {
                        file.delete();
                    }
                } catch (Throwable ignored) {}
            }'''

new_reset = '''            if (context != null) {
                try {
                    File file = new File(context.getFilesDir(), fileName);
                    if (file.exists()) {
                        file.delete();
                    }
                } catch (Throwable ignored) {}
            }'''

if old_reset in java_src:
    java_src = java_src.replace(old_reset, new_reset)
    print("Replaced StatsStore.reset")
else:
    print("WARNING: old_reset not found")

# Update StatsStore.saveToFileSync to use this.fileName
old_save = '''            try {
                File file = new File(context.getFilesDir(), FILE_NAME);
                FileOutputStream fos = new FileOutputStream(file);'''

new_save = '''            try {
                File file = new File(context.getFilesDir(), fileName);
                FileOutputStream fos = new FileOutputStream(file);'''

if old_save in java_src:
    java_src = java_src.replace(old_save, new_save)
    print("Replaced StatsStore.saveToFileSync")
else:
    print("WARNING: old_save not found")

# Update StatsStore.loadFromFile to use this.fileName with fallback to music_stats_data.json
old_load = '''        private void loadFromFile() {
            if (context == null) return;
            try {
                File file = new File(context.getFilesDir(), FILE_NAME);
                if (!file.exists()) return;'''

new_load = '''        private void loadFromFile() {
            if (context == null) return;
            try {
                File file = new File(context.getFilesDir(), fileName);
                if (!file.exists()) {
                    if (accountKey != 0L) {
                        File legacy = new File(context.getFilesDir(), "music_stats_data.json");
                        if (legacy.exists()) {
                            file = legacy;
                        } else {
                            return;
                        }
                    } else {
                        return;
                    }
                }'''

if old_load in java_src:
    java_src = java_src.replace(old_load, new_load)
    print("Replaced StatsStore.loadFromFile")
else:
    print("WARNING: old_load not found")

# Update StatsTracker to store and use currentAccountKey
old_tracker_fields = '''        private boolean isPlaying = false;
        private long lastCommitRealtime = 0;
        private long accumulatedListeningMs = 0;
        private long currentTrackElapsedMs = 0;
        private boolean currentTrackCounted = false;
        private String currentKey = "";
        private String currentTitle = "";
        private String currentArtist = "";
        private long currentDurationSec = 0;'''

new_tracker_fields = '''        private boolean isPlaying = false;
        private long lastCommitRealtime = 0;
        private long accumulatedListeningMs = 0;
        private long currentTrackElapsedMs = 0;
        private boolean currentTrackCounted = false;
        private String currentKey = "";
        private String currentTitle = "";
        private String currentArtist = "";
        private long currentDurationSec = 0;
        private long currentAccountKey = 0L;'''

if old_tracker_fields in java_src:
    java_src = java_src.replace(old_tracker_fields, new_tracker_fields)
    print("Replaced StatsTracker fields")
else:
    print("WARNING: old_tracker_fields not found")

# Update onStartProgressTimer in StatsTracker
old_start_timer = '''            currentDurationSec = (long) mo.getDuration();

            handler.removeCallbacks(tickRunnable);'''

new_start_timer = '''            currentDurationSec = (long) mo.getDuration();
            currentAccountKey = getAccountKeyFor(mo.currentAccount);

            handler.removeCallbacks(tickRunnable);'''

if old_start_timer in java_src:
    java_src = java_src.replace(old_start_timer, new_start_timer)
    print("Replaced onStartProgressTimer in StatsTracker")
else:
    print("WARNING: old_start_timer not found")

# Update StatsTracker flush methods to use currentAccountKey
java_src = java_src.replace('StatsStore.getInstance().addListeningTime(', 'StatsStore.getInstance(currentAccountKey).addListeningTime(')
java_src = java_src.replace('StatsStore.getInstance().recordTrackPlayed(', 'StatsStore.getInstance(currentAccountKey).recordTrackPlayed(')
java_src = java_src.replace('StatsStore.getInstance().saveToFileAsync();', 'StatsStore.getInstance(currentAccountKey).saveToFileAsync();')

with open('code/java.java', 'w', encoding='utf-8') as f:
    f.write(java_src)

print("Saved code/java.java successfully!")
