# -*- coding: utf-8 -*-
"""يضيف قنوات تيليغرام إلى آخر قائمة telegram في sources.json دون إعادة كتابة الملفّ (يُبقي نهايات أسطره وتنسيقه).
قبل الإضافة يفتح معاينة كلّ قناة ويرفض ما ليس قناةً ذات منشورات.
  python tg_append.py add.json        add.json: [{"id":..,"name":..,"kind":..,"tier":..,"hama":..,"unverified":true?}]"""
import json, re, sys, urllib.request
from pathlib import Path

P = Path(__file__).resolve().parent.parent.parent / 'sources.json'     # tools/discovery/ → الجذر
add = json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))
raw = P.read_bytes().decode('utf-8')
E = '\r\n' if '\r\n' in raw else '\n'
cur = json.loads(raw)
have = {c['id'].lower() for c in cur['telegram']}
new = []
for c in add:
    if c['id'].lower() in have:
        print('already:', c['id']); continue
    page = urllib.request.urlopen(urllib.request.Request('https://t.me/s/' + c['id'], headers={'User-Agent': 'Mozilla/5.0'}), timeout=30).read().decode('utf-8', 'replace')
    dates = re.findall(r'<time datetime="([^"]+)"', page)
    if not dates:
        print('NOT a channel with posts, skipped:', c['id']); continue
    print('ok:', c['id'], 'last post', dates[-1][:10])
    new.append(c)
if not new:
    sys.exit(0)
anchor = E + ' ],' + E + ' "rss": ['
assert raw.count(anchor) == 1
head, tail = raw.split(anchor)
assert head.endswith('  }')


def block(c):
    lines = [f'   {json.dumps(k, ensure_ascii=False)}: {json.dumps(v, ensure_ascii=False)}' for k, v in c.items()]
    return '  {' + E + (',' + E).join(lines) + E + '  }'


out = head + ''.join(',' + E + block(c) for c in new) + anchor + tail
chk = json.loads(out)
assert chk['telegram'] == cur['telegram'] + new and {k: v for k, v in chk.items() if k != 'telegram'} == {k: v for k, v in cur.items() if k != 'telegram'}
P.write_bytes(out.encode('utf-8'))
print('added', len(new), '| telegram now', len(chk['telegram']))
