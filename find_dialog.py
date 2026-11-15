with open('code/java.java', 'r', encoding='utf-8') as f:
    c = f.read()

idx1 = c.find('LinearLayout row1 = new LinearLayout(context);', c.find('showTabSettingsDialog'))
idx2 = c.find('layout.addView(colorGrid2);', idx1) + len('layout.addView(colorGrid2);')
print('Found:', idx1, idx2)
with open('actual_dialog.txt', 'w', encoding='utf-8') as f:
    f.write(c[idx1:idx2])
print('Saved actual_dialog.txt, length:', idx2 - idx1)
