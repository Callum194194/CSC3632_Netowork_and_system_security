#!/usr/bin/env python3
"""
build_attacks_html.py

Generates index.html that groups all attacks (folders with README.md) by STRIDE category.
Place this in the repo root and run: python3 build_attacks_html.py index.html
"""
import sys, re
from pathlib import Path

try:
    import markdown
    MD_AVAILABLE = True
except Exception:
    MD_AVAILABLE = False

STRIDE_CATS = [
    "Spoofing","Tampering","Repudiation",
    "Information Disclosure","Denial of Service","Elevation of Privilege"
]

repo_root = Path('.')
out_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path('index.html')

def detect_categories(text):
    cats = set()
    m = re.search(r'^\s*STRIDE\s*[:\-]\s*(.+)$', text, flags=re.IGNORECASE | re.MULTILINE)
    if m:
        parts = re.split(r'[,\|/]+', m.group(1))
        for p in parts:
            p_clean = p.strip().lower()
            for c in STRIDE_CATS:
                if c.lower() in p_clean or p_clean in c.lower():
                    cats.add(c)
    for c in STRIDE_CATS:
        tokens = c.split()
        token_regex = r'(' + r'|'.join(re.escape(t) for t in tokens) + r')'
        if re.search(r'\b' + token_regex + r'\b', text, flags=re.IGNORECASE):
            cats.add(c)
    if not cats:
        cats.add("Uncategorized")
    return sorted(cats)

def make_anchor(name):
    a = re.sub(r'[^a-z0-9]+', '-', name.lower())
    a = re.sub(r'-+', '-', a).strip('-')
    return a if a else 'attack'

attacks = []
for readme in sorted(repo_root.glob('*/README.md')):
    name = readme.parent.name
    text = readme.read_text(encoding='utf-8', errors='ignore')
    cats = detect_categories(text)
    anchor = make_anchor(name)
    base_anchor = anchor
    i = 1
    while any(a['anchor'] == anchor for a in attacks):
        i += 1
        anchor = f"{base_anchor}-{i}"
    if MD_AVAILABLE:
        html_body = markdown.markdown(text, extensions=['fenced_code','tables'])
    else:
        esc = (text.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;'))
        html_body = '<pre style="white-space:pre-wrap;">' + esc + '</pre>'
    attacks.append({'name': name, 'anchor': anchor, 'cats': cats, 'html': html_body})

cat_map = {}
for a in attacks:
    for c in a['cats']:
        cat_map.setdefault(c, []).append(a)

parts = []
parts.append("<!doctype html><html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>")
parts.append("<title>Known Cyber Attacks — compiled</title>")
parts.append("""<style>
body{font-family:system-ui,Arial;margin:20px;color:#111} .container{max-width:1100px;margin:0 auto}
nav.top{background:#f5f5f7;padding:12px;border-radius:8px;margin-bottom:20px} .attack{padding:14px;border:1px solid #e0e0e3;border-radius:8px;background:#fff;margin-bottom:14px}
ul.cat-list{columns:2;padding-left:18px} a.internal{color:#0b63d6;text-decoration:none}
</style>""")
parts.append("</head><body><div class='container'><a id='top'></a><h1>Known Cyber Attacks — compiled</h1>")
parts.append("<nav class='top'><strong>Jump to category:</strong> ")
for c in sorted(cat_map.keys()):
    parts.append(f"<a href='#{c.replace(' ','-')}' class='internal'>{c} ({len(cat_map[c])})</a> ")
parts.append("</nav>")

for c in sorted(cat_map.keys()):
    parts.append(f"<div id='{c.replace(' ','-')}'><h2>{c} ({len(cat_map[c])})</h2><ul class='cat-list'>")
    for a in cat_map[c]:
        parts.append(f"<li><a class='internal' href='#{a['anchor']}'>{a['name']}</a></li>")
    parts.append("</ul><p><a href='#top'>Back to top</a></p></div>")

parts.append("<hr>")
for a in attacks:
    parts.append(f"<div class='attack' id='{a['anchor']}'><h3>{a['name']}</h3>{a['html']}<p><a href='#top'>Back to top</a></p></div>")

parts.append("</div></body></html>")
out_path.write_text('\\n'.join(parts), encoding='utf-8')
print(f'Wrote {out_path.resolve()} — categories: {", ".join(sorted(cat_map.keys()))}')
if not MD_AVAILABLE:
    print('Note: install python markdown for nicer rendering: pip3 install --user markdown')
