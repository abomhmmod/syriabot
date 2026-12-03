# -*- coding: utf-8 -*-
"""يضيف أسماء صفحات إلى قائمة «سوريا» في إعدادات SocialWatch دون إعادة كتابة الملفّ (يُبقي تنسيقه وأسطره كما هي).
  python sw_add_names.py names.json"""
import json, sys
from pathlib import Path

CFG = Path(r'D:\Work\Bots\SocialWatch\config.json')
names = json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))
raw = CFG.read_bytes().decode('utf-8')
cfg = json.loads(raw)
lst = cfg['facebook']['topics']['سوريا']
new = [n for n in names if n not in lst]
if not new:
    print('nothing to add')
    sys.exit(0)
last = json.dumps(lst[-1], ensure_ascii=False)
eol = '\r\n' if '\r\n' in raw else '\n'
at = raw.rindex(last)                       # آخر عنصرٍ في القائمة (آخر ظهورٍ له في الملفّ يجب أن يكون فيها)
tail = raw[at + len(last):]
assert tail.lstrip(' \t\r\n').startswith(']'), 'the last name is not the last element where I found it'
line_start = raw.rfind('\n', 0, at) + 1
indent = raw[line_start:at]
ins = ''.join(',' + eol + indent + json.dumps(n, ensure_ascii=False) for n in new)
out = raw[:at + len(last)] + ins + tail
check = json.loads(out)
assert check['facebook']['topics']['سوريا'] == lst + new
assert {k: v for k, v in check.items() if k != 'facebook'} == {k: v for k, v in cfg.items() if k != 'facebook'}
CFG.write_bytes(out.encode('utf-8'))
print('added', len(new), '| list now', len(check['facebook']['topics']['سوريا']))
