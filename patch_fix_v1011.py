# -*- coding: utf-8 -*-
with open('code/java.java', 'r', encoding='utf-8') as f:
    j = f.read()

# 1. Bump version
j = j.replace('public static final String VERSION = "1.0.10";', 'public static final String VERSION = "1.0.11";')
j = j.replace('public static final int VERSION_CODE = 11;', 'public static final int VERSION_CODE = 12;')

# 2. Fix subList in DayData.getTopSongs and StatsStore.getTopArtists
# In StatsStore.getTopArtists
old_sub_art = '''            if (list.size() > limit) {
                return new ArrayList<ArtistItem>(list.subList(0, limit));
            }'''

new_sub_art = '''            if (limit > 0 && list.size() > limit) {
                return new ArrayList<ArtistItem>(list.subList(0, limit));
            }'''

if old_sub_art in j:
    j = j.replace(old_sub_art, new_sub_art)
    print("Fixed subList in getTopArtists")
else:
    print("WARNING: old_sub_art not found")

# In DayData.getTopSongs
old_sub_songs = '''            if (list.size() > limit) {
                return new ArrayList<SongItem>(list.subList(0, limit));
            }'''

new_sub_songs = '''            if (limit > 0 && list.size() > limit) {
                return new ArrayList<SongItem>(list.subList(0, limit));
            }'''

if old_sub_songs in j:
    j = j.replace(old_sub_songs, new_sub_songs)
    print("Fixed subList in DayData.getTopSongs")
else:
    print("WARNING: old_sub_songs not found")

# 3. Fix StatsChartView setData and onTouchEvent to eliminate tooltip flicker
old_chart_touch = '''        public void setData(List<ChartBarItem> newItems, boolean isTime) {
            this.items.clear();
            this.items.addAll(newItems);
            this.isTimeMetric = isTime;
            this.selectedIndex = -1;
            invalidate();
        }

        @Override
        public boolean onTouchEvent(MotionEvent event) {
            if (items.isEmpty()) return super.onTouchEvent(event);
            int action = event.getAction();
            if (action == MotionEvent.ACTION_DOWN || action == MotionEvent.ACTION_MOVE) {
                float x = event.getX();
                int w = getWidth() - getPaddingLeft() - getPaddingRight();
                float barSlot = (float) w / items.size();
                int idx = (int) ((x - getPaddingLeft()) / barSlot);
                if (idx >= 0 && idx < items.size()) {
                    if (selectedIndex != idx) {
                        selectedIndex = idx;
                        invalidate();
                    }
                }
                return true;
            } else if (action == MotionEvent.ACTION_UP || action == MotionEvent.ACTION_CANCEL) {
                selectedIndex = -1;
                invalidate();
                return true;
            }
            return super.onTouchEvent(event);
        }'''

new_chart_touch = '''        private float touchDownX = 0;
        private float touchDownY = 0;

        public void setData(List<ChartBarItem> newItems, boolean isTime) {
            this.items.clear();
            this.items.addAll(newItems);
            this.isTimeMetric = isTime;
            if (this.selectedIndex >= this.items.size()) {
                this.selectedIndex = -1;
            }
            invalidate();
        }

        @Override
        public boolean onTouchEvent(MotionEvent event) {
            if (items.isEmpty()) return super.onTouchEvent(event);
            int action = event.getAction();
            float x = event.getX();
            float y = event.getY();

            if (action == MotionEvent.ACTION_DOWN) {
                touchDownX = x;
                touchDownY = y;
                int w = getWidth() - getPaddingLeft() - getPaddingRight();
                float barSlot = (float) w / items.size();
                int idx = (int) ((x - getPaddingLeft()) / barSlot);
                if (idx >= 0 && idx < items.size()) {
                    selectedIndex = idx;
                    invalidate();
                }
                getParent().requestDisallowInterceptTouchEvent(true);
                return true;
            } else if (action == MotionEvent.ACTION_MOVE) {
                float dx = Math.abs(x - touchDownX);
                float dy = Math.abs(y - touchDownY);
                if (dx > AndroidUtilities.dp(6) || dy > AndroidUtilities.dp(6)) {
                    int w = getWidth() - getPaddingLeft() - getPaddingRight();
                    float barSlot = (float) w / items.size();
                    int idx = (int) ((x - getPaddingLeft()) / barSlot);
                    if (idx >= 0 && idx < items.size()) {
                        if (selectedIndex != idx) {
                            selectedIndex = idx;
                            invalidate();
                        }
                    }
                }
                return true;
            } else if (action == MotionEvent.ACTION_UP) {
                float dx = Math.abs(x - touchDownX);
                float dy = Math.abs(y - touchDownY);
                int w = getWidth() - getPaddingLeft() - getPaddingRight();
                float barSlot = (float) w / items.size();
                int idx = (int) ((x - getPaddingLeft()) / barSlot);

                // If tapped the same bar again, toggle it off; otherwise keep selected
                if (dx < AndroidUtilities.dp(8) && dy < AndroidUtilities.dp(8)) {
                    if (idx < 0 || idx >= items.size()) {
                        selectedIndex = -1;
                    }
                }
                getParent().requestDisallowInterceptTouchEvent(false);
                invalidate();
                return true;
            } else if (action == MotionEvent.ACTION_CANCEL) {
                getParent().requestDisallowInterceptTouchEvent(false);
                return true;
            }
            return super.onTouchEvent(event);
        }'''

if old_chart_touch in j:
    j = j.replace(old_chart_touch, new_chart_touch)
    print("Replaced StatsChartView touch handling")
else:
    print("WARNING: old_chart_touch not found")

with open('code/java.java', 'w', encoding='utf-8') as f:
    f.write(j)

# Update python version
with open('code/python.py', 'r', encoding='utf-8') as f:
    p = f.read()

p = p.replace('__version__ = "1.0.10"', '__version__ = "1.0.11"')

with open('code/python.py', 'w', encoding='utf-8') as f:
    f.write(p)

print("Updated java and python to v1.0.11!")
