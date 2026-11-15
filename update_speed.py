import sys

with open('code/java.java', 'r', encoding='utf-8') as f:
    text = f.read()

assert '1.0.11' in text, '1.0.11 not found in java.java'
text = text.replace('public static final String VERSION = "1.0.11";\r\n    public static final int VERSION_CODE = 12;', 'public static final String VERSION = "1.0.12";\r\n    public static final int VERSION_CODE = 13;')
if '1.0.12' not in text:
    text = text.replace('public static final String VERSION = "1.0.11";\n    public static final int VERSION_CODE = 12;', 'public static final String VERSION = "1.0.12";\n    public static final int VERSION_CODE = 13;')

target = '''        private void addTimeDelta(long deltaMs) {
            accumulatedListeningMs += deltaMs;'''

replacement = '''        private float getCurrentPlaybackSpeed() {
            try {
                float speed = MediaController.getInstance().getPlaybackSpeed(true);
                if (speed >= 0.1f && speed <= 5.0f && !Float.isNaN(speed)) {
                    return speed;
                }
            } catch (Throwable ignored) {
            }
            return 1.0f;
        }

        private void addTimeDelta(long deltaMs) {
            float speed = getCurrentPlaybackSpeed();
            long effectiveDelta = (long) (deltaMs * speed);
            if (effectiveDelta <= 0 && deltaMs > 0 && speed > 0.05f) {
                effectiveDelta = deltaMs;
            }
            accumulatedListeningMs += effectiveDelta;'''

if target.replace('\n', '\r\n') in text:
    text = text.replace(target.replace('\n', '\r\n'), replacement.replace('\n', '\r\n'))
elif target in text:
    text = text.replace(target, replacement)
else:
    raise ValueError('Target addTimeDelta not found in java.java')

target_elapsed = 'currentTrackElapsedMs += deltaMs;'
replacement_elapsed = 'currentTrackElapsedMs += effectiveDelta;'
assert target_elapsed in text, 'target_elapsed not found'
text = text.replace(target_elapsed, replacement_elapsed, 1)

with open('code/java.java', 'w', encoding='utf-8') as f:
    f.write(text)

with open('code/python.py', 'r', encoding='utf-8') as f:
    py_text = f.read()

assert '__version__ = "1.0.11"' in py_text
py_text = py_text.replace('__version__ = "1.0.11"', '__version__ = "1.0.12"')

with open('code/python.py', 'w', encoding='utf-8') as f:
    f.write(py_text)

print('Updated both java.java and python.py successfully!')
