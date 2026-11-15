import glob, os, re

for root, dirs, files in os.walk(r"C:\Users\max\Desktop\ETG\PluginSystem\projects"):
    for f in files:
        if f.endswith('.py') or f.endswith('.java'):
            p = os.path.join(root, f)
            try:
                with open(p, 'r', encoding='utf-8', errors='ignore') as fp:
                    content = fp.read()
                    matches = re.findall(r'"(?:msg_|menu_|ic_)[^"]+"', content)
                    music_matches = [m for m in matches if any(k in m for k in ['music', 'song', 'audio', 'listen', 'note', 'play', 'media'])]
                    if music_matches:
                        print(f, set(music_matches))
            except Exception:
                pass
