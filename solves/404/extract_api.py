import re, sys, os
p = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.environ.get('TEMP','.'), 'rctf_bundle.js')
s = open(p, 'r', encoding='utf-8', errors='replace').read()
found = set(re.findall(r'["\'`](/api[^"\'`]{0,100})', s))
for f in sorted(found):
    print(f)
print('--- token mentions ---')
for m in re.finditer(r'token', s, re.I):
    a = max(0, m.start()-60); b = min(len(s), m.end()+60)
    snippet = s[a:b].replace('\n',' ')
    if '/api' in snippet or 'team' in snippet.lower():
        print(snippet)
        break
