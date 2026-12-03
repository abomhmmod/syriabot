# -*- coding: utf-8 -*-
"""يقرأ ما جمعه fb_search.py pages عن كلّ صفحة ويستخرج: اسمها كما يظهر، متابعيها، آخر منشور، وما نشره أصحابها من
هواتف وقنوات تيليغرام ومواقع. يكتب fb_pages_report.json ويطبع جدولًا.
  python fb_pages_report.py fb7_pages.json [أقصى عمر لآخر منشور بالأيّام=45]"""
import json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
AR = str.maketrans('٠١٢٣٤٥٦٧٨٩٫', '0123456789.')
SKIP = {'مؤشر حالة النشاط', 'Facebook', ''}


def name_of(intro):
    parts = [x.strip() for x in intro.split('|')]
    for i, x in enumerate(parts):
        if 'الإشعارات غير المقروءة' in x:
            for y in parts[i + 1:]:
                if y not in SKIP and not re.fullmatch(r'[\d٠-٩+]+', y):
                    return y
    return ''


def followers(t):
    m = re.search(r'المتابعون[\s‎‏]*([\d.,]+)[\s‎‏]*(ألف|مليون)?', re.sub('[‎‏]', '', t).translate(AR))
    if not m:
        return 0
    return int(float(m.group(1).replace(',', '')) * {'ألف': 1000, 'مليون': 1_000_000}.get(m.group(2), 1))


def phones(t):
    out = []
    for m in re.finditer(r'(?<![\d+])(?:\+?963[\s-]?\d[\d\s-]{7,11}\d|0\d{2}[\s-]?\d{6,7}|09\d{2}[\s-]?\d{3}[\s-]?\d{3})(?!\d)', re.sub('[‎‏]', '', t).translate(AR)):
        d = re.sub(r'\D', '', m.group(0))
        if d.startswith('963'):
            d = '0' + d[3:]
        if 9 <= len(d) <= 10 and d not in out:
            out.append(d)
    return out


MONTHS = {m: i + 1 for i, m in enumerate('يناير فبراير مارس أبريل مايو يونيو يوليو أغسطس سبتمبر أكتوبر نوفمبر ديسمبر'.split())}


def text_days(t):
    """عمر آخر منشور بالأيّام من التواريخ المكتوبة في الصفحة نفسها. الطوابع الزمنيّة في ردود فيسبوك تشمل إشعارات
    الحساب ورسائله، فإشعارٌ جديد جعل كلّ صفحةٍ تبدو نشطةً اليوم (جولة 2026-11-23 مساءً)."""
    import datetime
    t = re.sub('[‎‏]', '', t).translate(AR)
    ages = []
    if re.search(r'\| *منذ \d* ?(?:ساع|دقيق|ثاني)', t) or re.search(r'\| *(?:الآن|منذ ساعة|منذ ساعتين|منذ دقيقة|منذ دقيقتين) *\|', t):
        ages.append(0.5)
    for d, m, y in re.findall(r'(\d{1,2}) (%s) (\d{4}) الساعة' % '|'.join(MONTHS), t):
        ages.append((datetime.datetime.now() - datetime.datetime(int(y), MONTHS[m], int(d))).total_seconds() / 86400)
    return (round(min(ages), 1), sum(1 for a in ages if a <= 30)) if ages else (None, 0)


def report(src, maxage=45):
    rows = []
    for url, p in json.loads(Path(src).read_text(encoding='utf-8'))['pages'].items():
        intro, sample = p.get('intro', ''), p.get('sample', '')
        head = intro + ' | ' + sample[:1500]                       # رأس الصفحة وتعريفها، قبل المنشورات
        td, tn = text_days(intro + ' | ' + sample)
        rows.append({'url': url, 'name': name_of(intro), 'fol': followers(intro), 'last_days': td, 'in30': tn, 'api_days': p.get('last_days'),
                     'gone': 'غير متوفر حاليًا' in intro, 'phones': phones(head),
                     'tg': sorted(set(m.rstrip('.') for m in re.findall(r't\.me/[\w+]+', head + sample))),
                     'web': sorted(set(re.findall(r'\b[\w-]+(?:\.[\w-]+)*\.(?:gov\.sy|edu\.sy|org\.sy|sy|com|org|net)\b', head)) - {'instagram.com', 'facebook.com', 'youtube.com', 'scs-net.org', 'gmail.com', 'hotmail.com', 'yahoo.com', 'wa.me'})})
    for r in rows:
        r['active'] = (not r['gone']) and r['last_days'] is not None and r['last_days'] <= maxage
    rows.sort(key=lambda r: (not r['active'], -(r['fol'] or 0)))
    return rows


if __name__ == '__main__':
    rows = report(HERE / sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 45)
    (HERE / 'fb_pages_report.json').write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding='utf-8')
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass
    print(len(rows), 'صفحة ·', sum(r['active'] for r in rows), 'نشطة ·', sum(r['gone'] for r in rows), 'محذوفة')
    for r in rows:
        print(f"{'✓' if r['active'] else ('✗' if r['gone'] else '·')} | {r['fol']:>7} | {str(r['last_days']):>6} | {r['in30']:>2} | {r['name'][:50]} | {r['url'].split('facebook.com/')[1][:34]} | {' '.join(r['phones'])} | {' '.join(r['tg'])} | {' '.join(r['web'][:2])}")
