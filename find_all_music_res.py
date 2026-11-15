import glob, zipfile, re

found = set()
for jar in glob.glob(r"C:\Users\max\Desktop\ETG\PluginSystem\projects\music_stats\bin\classes\exteragram\12.10.6\*.jar"):
    with zipfile.ZipFile(jar, 'r') as z:
        for name in z.namelist():
            if name.endswith('.class'):
                data = z.read(name)
                # match any drawable name like ic_... or menu_... or ...
                strs = re.findall(rb'[a-zA-Z0-9_]+music[a-zA-Z0-9_]*', data, re.IGNORECASE)
                for s in strs:
                    found.add(s.decode('ascii', errors='ignore'))
                strs2 = re.findall(rb'[a-zA-Z0-9_]+audio[a-zA-Z0-9_]*', data, re.IGNORECASE)
                for s in strs2:
                    found.add(s.decode('ascii', errors='ignore'))

print(f"Total found: {len(found)}")
for s in sorted(found):
    if any(s.startswith(p) for p in ['msg_', 'ic_', 'menu_', 'attach_', 'player_']):
        print(" ->", s)
