import glob, zipfile, re

found = set()
for jar in glob.glob(r"C:\Users\max\Desktop\ETG\PluginSystem\projects\music_stats\bin\classes\exteragram\12.10.6\*.jar"):
    with zipfile.ZipFile(jar, 'r') as z:
        for name in z.namelist():
            if name.endswith('.class'):
                data = z.read(name)
                # Look for UTF-8 strings in class constant pool
                strs = re.findall(rb'msg_[a-zA-Z0-9_]+', data)
                for s in strs:
                    found.add(s.decode('ascii', errors='ignore'))

print(f"Found {len(found)} msg_ drawables:")
for s in sorted(found):
    if any(k in s for k in ['music', 'audio', 'song', 'listen', 'note', 'play', 'sound', 'file', 'media']):
        print(" ->", s)
