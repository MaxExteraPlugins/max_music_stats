with open('code/java.java', 'r', encoding='utf-8') as f:
    c = f.read()

idx_c = c.find('TextView nameTv = new TextView(context);', c.find('favoriteArtistsContainer.removeAllViews();'))
actual = c[idx_c - 16 : idx_c - 16 + 2000]
print(actual[1250:1450])
