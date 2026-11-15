path = r"C:\Users\max\Desktop\ETG\PluginSystem\projects\music_stats\code\java.java"
with open(path, "r", encoding="utf-8") as f:
    text = f.read()

text = text.replace('public static final String VERSION = "1.0.0";', 'public static final String VERSION = "1.0.1";')
text = text.replace('public static final int VERSION_CODE = 1;', 'public static final int VERSION_CODE = 2;')

with open(path, "w", encoding="utf-8") as f:
    f.write(text)

print("Bumped version to 1.0.1, code 2")
