# -*- coding: utf-8 -*-
"""يجمع نتائج بحث فيسبوك من كلّ الجولات ويرتّب المرشّحين: صفحات الجهات العامّة في حماة التي لا نتابعها بعد.

الجولة الأولى فاتتها صفحاتٌ واضحة (مشفى حماة الوطني) لأنّها أخذت أوّل 12 نتيجة لعبارةٍ واحدة ثمّ اختير منها باليد.
هنا الحكم على كلّ ما ظهر في أيّ عبارة، بقواعد ثابتة:
  - من حماة: اسم المحافظة أو أحد مدنها في الاسم أو العنوان، أو مسافةٌ يذكرها فيسبوك (كم) دون 70.
  - جهة عامّة: تصنيف فيسبوك (منظّمة حكوميّة، مستشفى، كلّيّة وجامعة...) أو اسمٌ يبدأ بمديريّة/هيئة/مشفى/نقابة/غرفة/مجلس...
  - ليست هيئةً طلّابيّة ولا صفحة مزاح ولا أخبار ولا بيع.
  - لا نتابعها (زرّ البطاقة «متابعة» لا «أتابع»).
  python fb_rank.py [أدنى عدد متابعين=500] [ملفّات النتائج...]   يكتب fb_ranked.json ويطبع الجدول
  rank(files, min_fol, national=True) يعيد القائمة (للبحث الشهريّ): ويقبل معها الجهات السوريّة العامّة على مستوى البلد"""
import json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
AR = str.maketrans('٠١٢٣٤٥٦٧٨٩٫', '0123456789.')
HAMA = re.compile(r'حما[ةه]|مصياف|سلمي[ةه]|محرد[ةه]|السقيلبي[ةه]|صوران|الغاب|كفرزيتا|طيب[ةه] الامام|مورك|حلفايا|قمحان[ةه]|سلحب|\bhamah?\b', re.I)
OTHER = re.compile(r'دمشق|حلب|حمص|اللاذقي[ةه]|طرطوس|ادلب|درعا|السويداء|القنيطر[ةه]|دير ?الزور|الرق[ةه]|الحسك[ةه]|القامشلي|جبل[ةه]|بانياس|العراق|اليمن|مصر|الاردن|لبنان|فلسطين|ليبيا')
GOVCAT = re.compile(r'منظم[ةه] حكومي[ةه]|خدمات عام[ةه] وحكومي[ةه]|مؤسس[ةه] حكومي[ةه]|المستشفى|مستشفى|كلي[ةه] وجامع[ةه]|مبنى حكومي|موقع ويب حكومي|مسؤول حكومي|قسم الشرط[ةه]|خدم[ةه] طوارئ|اطفاء')
BODY = re.compile(r'^(?:ال)?(?:صفح[ةه] |الصفح[ةه] الرسمي[ةه] (?:ل|ل\S+ )?)?(?:وزار[ةه]|مديري[ةه]|محافظ[ةه]|مجلس (?:مدين[ةه]|محافظ[ةه]|بلد[ةه]|بلدي[ةه])|بلدي[ةه]|الهيئ[ةه] العام[ةه]|هيئ[ةه]|المؤسس[ةه]|مؤسس[ةه]|'
                  r'الشرك[ةه] (?:العام[ةه]|السوري[ةه])|شرك[ةه] (?:كهرباء|مياه)|كهرباء|فرع|جامع[ةه]|كلي[ةه]|المعهد|معهد|المشفى|مشفى|مستشفى|مستوصف|المركز الصحي|مركز (?:خدم[ةه]|صحي)|الهلال الاحمر|الدفاع المدني|'
                  r'قياد[ةه]|الامن الداخلي|مصرف|المصرف|نقاب[ةه]|غرف[ةه]|اتحاد|الاتحاد|دائر[ةه]|منطق[ةه]|ناحي[ةه]|عدلي[ةه]|القصر العدلي|السجل المدني|الشؤون المدني[ةه]|شعب[ةه]|السوري[ةه] ل|المركز (?:الثقافي|الاذاعي)|'
                  r'الادار[ةه]|ادار[ةه]|المكتب (?:الاعلامي|الصحفي)|فوج|نادي)')
# «حُماة» جمع حامٍ لا المدينة: حماة الديار، حماة الوطن، حماة الحق... (ومشفى حماة الوطنيّ يبقى)
PROTECT = re.compile(r'حما[ةه] (?:ال)?(?:ديار|وطن(?!ي)|حق|قانون|عدال|امن|ابطال|مستقبل|ارض|سلام|بيئ|طبيع|اطفال|انسان|عرين|ثغور|عقيد|دين|شرف|اسرى|مصر|اوطان|حري|كرام|تراث|لغ[ةه])')
SYRIAN = re.compile(r'سوري|سوريا|الجمهوري[ةه] العربي[ةه]|syria', re.I)      # جهةٌ على مستوى البلد
JUNK = re.compile(r'الهيئ[ةه] الطلابي[ةه]|الهيئ[ةه] الاداري[ةه]|طلاب|طلب[ةه]|دفع[ةه]|للمرح فقط|فضائح|اخبار|شبك[ةه]|عاجل|للبيع|سوق|عقارات|وظائف|فرص عمل|معجبين|محبي|ذكريات|الهيئ[ةه] السياسي[ةه]|حزب|تنسيقي[ةه]|المعارض[ةه]|الثور[ةه]|ثوار|فساد|المؤقت[ةه]|الدفاع الوطني|البعث|الاجهز[ةه] الامني[ةه]', re.I)


def norm(s):
    s = re.sub('[ً-ْٰـ‎‏]', '', s or '')
    return re.sub(r'\s+', ' ', re.sub('[إأآٱ]', 'ا', s)).strip()


def followers(t):
    m = re.search(r'المتابعون\s*([\d.,]+)\s*(الف|مليون)?', norm(t).translate(AR))
    if not m:
        return 0
    n = float(m.group(1).replace(',', ''))
    return int(n * {'الف': 1000, 'مليون': 1_000_000}.get(m.group(2), 1))


def rank(files, min_fol=500, national=False):
    seen = {}
    for f in files:
        p = HERE / f
        if not p.exists():
            continue
        data = json.loads(p.read_text(encoding='utf-8'))
        for q, cards in (data.get('search', {}) if isinstance(data, dict) else {}).items():
            for c in cards:
                name, text = norm(c['name']), norm(c['text'])
                rest = text[len(name):].strip(' |') if text.startswith(name) else text
                cat = norm(rest.split('·')[0]).strip(' |')
                km = re.search(r'([\d.]+) km', rest.translate(AR))
                e = seen.setdefault(c['href'], {'href': c['href'], 'name': c['name'].strip(), 'cat': cat, 'fol': followers(text), 'km': float(km.group(1)) if km else None,
                                                'followed': bool(re.search(r'\|\s*اتابع\s*$', text)), 'text': rest[:160], 'queries': []})
                e['queries'].append(q)
                e['followed'] = e['followed'] or bool(re.search(r'\|\s*اتابع\s*$', text))

    out = []
    for e in seen.values():
        name = norm(e['name'])
        hama = bool(HAMA.search(PROTECT.sub(' ', name)) or HAMA.search(PROTECT.sub(' ', norm(e['text']))) or (e['km'] is not None and e['km'] < 70))
        official = bool(GOVCAT.search(e['cat']) or BODY.search(name))
        e['national'] = not hama and national and bool(GOVCAT.search(e['cat']) and BODY.search(name) and SYRIAN.search(name))
        if e['followed'] or not (hama or e['national']) or not official or JUNK.search(name) or e['fol'] < min_fol:
            continue
        if OTHER.search(name) and not HAMA.search(name):
            continue
        e['score'] = (2 if GOVCAT.search(e['cat']) else 0) + (2 if BODY.search(name) else 0) + (1 if HAMA.search(name) else 0) + min(3, len(set(e['queries'])) - 1)
        out.append(e)
    out.sort(key=lambda e: (-e['score'], -e['fol']))
    return out


if __name__ == '__main__':
    MIN = int(sys.argv[1]) if len(sys.argv) > 1 else 500
    FILES = sys.argv[2:] or ['fb.json', 'fb2.json', 'fb3.json', 'fb3_hama.json', 'fb6.json']
    out = rank(FILES, MIN)
    (HERE / 'fb_ranked.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass
    print(len(out), 'مرشّحة')
    for e in out:
        print(f"{e['score']} | {e['fol']:>7} | {e['name'][:52]} | {e['cat'][:22]} | {e['href'].replace('https://www.facebook.com/', '')}")
