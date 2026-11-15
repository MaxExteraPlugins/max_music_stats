with open('apply_step4.py', 'r', encoding='utf-8') as f:
    p = f.read()

idx_s = p.find('old_dialog_section = """') + len('old_dialog_section = """')
idx_e = p.find('"""', idx_s)
target = p[idx_s:idx_e]

print('target contains literal backslash u:', r'\u' in target)
