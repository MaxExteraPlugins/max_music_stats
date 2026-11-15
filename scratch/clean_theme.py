with open(r'code/java.java', 'r', encoding='utf-8') as f:
    lines = f.readlines()

new_lines = []
skip = False
for line in lines:
    if '// Section 0:' in line:
        skip = True
    elif '// Section 1:' in line:
        skip = False
    elif 'pySetUiStyle(tempUiStyle[0]);' in line:
        continue
    
    if not skip:
        new_lines.append(line)

with open(r'code/java.java', 'w', encoding='utf-8', newline='') as f:
    f.writelines(new_lines)

print('Done, removed lines:', len(lines) - len(new_lines))
