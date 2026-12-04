# -*- coding: utf-8 -*-
"""بصمات المعنى: لكلّ خبرٍ أو منشورٍ متّجهٌ قصير من نموذج التضمين في Gemini (مجّانيّ)، ليجد مستقبِل السؤال والجواب ما يتكلّم
عن موضوع السؤال ولو بغير كلماته (سؤالٌ عن «الشهداء في السعودية» يجد منشورًا عن «ارتقاء العميد محمد السعود»).

  - النموذج gemini-embedding-001 بطول DIM. والسؤال يُضمَّن في Code.gs بالنموذج والطول نفسيهما (RETRIEVAL_QUERY).
  - كلّ متّجهٍ يُحفظ مضغوطًا: يُقسم على أكبر قيمةٍ فيه ويُضرب في 127، فيصير DIM بايتًا بإشارة، ثمّ base64 (344 حرفًا).
    جيب التمام لا يتغيّر بضرب المتّجه في عدد، فالمقارنة على البايتات مباشرة.
  - أخبار المستودع: emb/YYYY-MM-DD.jsonl بجانب news/ (سطرٌ لكلّ خبر: {"id", "v"})، يُكمَّل في كلّ تشغيلٍ ساعيّ بما نقص،
    ويُحذف ما قبل KEEP_DAYS. منشورات فيسبوك الخاصّة تُضمَّن على الحاسوب في tools/push_private.py.
تعطّل النموذج لا يمسّ شيئًا: ما لم يُضمَّن يُكمَّل في التشغيل التالي، والبحث بالكلمات يبقى يعمل.
"""
import base64, json, os, re, time, urllib.error, urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

MODEL, DIM, BATCH, TEXT_CUT = 'gemini-embedding-001', 256, 100, 1500
KEEP_DAYS, FILL_DAYS, MAX_PER_RUN, PACE = 12, 10, 300, 61
# الحصّة المجّانيّة 1000 نصٍّ في اليوم لكلّ مشروع (رآها 2026-12-04: EmbedContentRequestsPerDay…FreeTier)، وتتجدّد في منتصف ليل
# المحيط الهادئ. الأخبار نحو 850 في اليوم، فلها DAY_CAP، ويبقى الباقي لأسئلة مستقبِل الأسئلة (بصمة كلّ سؤال من الحصّة نفسها).
DAY_CAP = 800
URL = 'https://generativelanguage.googleapis.com/v1beta/models/' + MODEL + ':batchEmbedContents'
TZ = timezone(timedelta(hours=3))


def pack(vec):
    """متّجهٌ عشريّ → base64 لبايتاتٍ بإشارة (‎-127..127)."""
    m = max(abs(x) for x in vec) or 1.0
    return base64.b64encode(bytes(round(x / m * 127) & 0xff for x in vec)).decode('ascii')


def unpack(s):
    return [b - 256 if b > 127 else b for b in base64.b64decode(s)]


def cosine(a, b):
    ab = sum(x * y for x, y in zip(a, b))
    na, nb = sum(x * x for x in a) ** 0.5, sum(y * y for y in b) ** 0.5
    return ab / (na * nb) if na and nb else 0.0


def doc_text(name, title, text):
    """ما يُضمَّن من الخبر: مصدره وعنوانه وأوّل نصّه (العنوان كثيرًا ما يكون أوّل النصّ نفسه، فلا يُكرَّر)."""
    text = ' '.join(str(text or '').split())
    title = ' '.join(str(title or '').split())
    body = text if title and text.startswith(title[:60]) else (title + ' — ' + text if title else text)
    return (str(name or '') + ': ' + body)[:TEXT_CUT]


def embed(texts, key, task='RETRIEVAL_DOCUMENT', timeout=60, post=None):
    """قائمة نصوص → قائمة بصماتٍ مضغوطة بالترتيب نفسه (BATCH في الطلب). يرفع الخطأ إن أخفق طلب."""
    post = post or _post
    out = []
    for i in range(0, len(texts), BATCH):
        part = texts[i:i + BATCH]
        body = {'requests': [{'model': 'models/' + MODEL, 'content': {'parts': [{'text': t or '-'}]},
                              'taskType': task, 'outputDimensionality': DIM} for t in part]}
        if i:
            time.sleep(PACE)                            # الحدّ المجّانيّ 100 نصٍّ في الدقيقة (كلّ نصٍّ في الدفعة طلب)
        r = post(URL, body, key, timeout)
        vecs = [e['values'] for e in r['embeddings']]
        if len(vecs) != len(part):
            raise ValueError(f'{len(vecs)} embeddings for {len(part)} texts')
        out += [pack(v) for v in vecs]
    return out


def _post(url, body, key, timeout):
    for attempt in range(3):
        req = urllib.request.Request(url, json.dumps(body).encode('utf-8'),
                                     {'Content-Type': 'application/json', 'x-goog-api-key': key})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.loads(r.read().decode('utf-8'))
        except urllib.error.HTTPError as e:
            msg = e.read().decode('utf-8', 'replace')
            if e.code not in (429, 500, 502, 503, 504) or attempt == 2 or (e.code == 429 and 'PerDay' in msg):
                raise RuntimeError(f'HTTP {e.code}: ' + (re.search(r'"quotaId": "([^"]+)"', msg) or [None, msg[:200]])[1])
            if e.code == 429:
                time.sleep(PACE)                        # حدّ الدقيقة: دقيقةٌ ثمّ محاولة
                continue
        except (urllib.error.URLError, TimeoutError) as e:
            if attempt == 2:
                raise RuntimeError(f'{type(e).__name__}: {e}')
        time.sleep(8 * (attempt + 1))


def pacific_day(ts):
    """يوم الحصّة: تتجدّد حصص Gemini في منتصف ليل المحيط الهادئ (UTC-8، ويُهمل التوقيت الصيفيّ: ساعةٌ لا تضرّ)."""
    return datetime.fromtimestamp(ts, timezone(timedelta(hours=-8))).strftime('%Y-%m-%d')


def fill_news(base, key, now=None, days=FILL_DAYS, limit=MAX_PER_RUN, post=None):
    """يكمّل emb/ لأخبار آخر days يومًا (الأحدث أوّلًا، limit خبرًا في التشغيل على الأكثر) ويحذف القديم. يعيد سطر سجلّ."""
    base, now = Path(base), now or time.time()
    nd, ed = base / 'news', base / 'emb'
    ed.mkdir(parents=True, exist_ok=True)
    done, err = 0, None
    uf, pday = ed / 'usage.json', pacific_day(now)        # ما صُرف اليوم من الحصّة (يومها يومُ المحيط الهادئ)
    try:
        use = json.loads(uf.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        use = {}
    used = use.get('n', 0) if use.get('day') == pday else 0
    limit = max(0, min(limit, DAY_CAP - used))
    for k in range(days):
        if done >= limit or err:
            break
        day = datetime.fromtimestamp(now - k * 86400, TZ).strftime('%Y-%m-%d')
        nf, ef = nd / f'{day}.jsonl', ed / f'{day}.jsonl'
        if not nf.exists():
            continue
        have = set()
        if ef.exists():
            for l in ef.read_text(encoding='utf-8').splitlines():
                try:
                    have.add(json.loads(l)['id'])
                except (ValueError, KeyError):
                    pass
        todo = []
        for l in nf.read_text(encoding='utf-8').splitlines():
            try:
                r = json.loads(l)
            except ValueError:
                continue
            if r.get('id') and r['id'] not in have:
                todo.append(r)
        todo = todo[:limit - done]
        for i in range(0, len(todo), BATCH):           # يُحفظ بعد كلّ دفعة: انقطاعٌ في الوسط لا يضيّع ما سبقه
            part = todo[i:i + BATCH]
            if done:
                time.sleep(PACE if post is None else 0)
            try:
                vs = embed([doc_text(r.get('name'), r.get('title'), r.get('text')) for r in part], key, post=post)
            except Exception as ex:
                err = f'{type(ex).__name__}: {str(ex)[:160]}'
                break
            with ef.open('a', encoding='utf-8', newline='\n') as fh:
                fh.write(''.join(json.dumps({'id': r['id'], 'v': v}) + '\n' for r, v in zip(part, vs)))
            done += len(part)
    if done or use.get('day') != pday:
        uf.write_text(json.dumps({'day': pday, 'n': used + done}), encoding='utf-8')
    limit_day = datetime.fromtimestamp(now - KEEP_DAYS * 86400, TZ).strftime('%Y-%m-%d')
    for f in ed.glob('*.jsonl'):
        if f.stem < limit_day:
            f.unlink()
    return f'{done} new' + (f', stopped: {err}' if err else '') + (f' (daily cap {DAY_CAP} reached)' if used + done >= DAY_CAP else '')


if __name__ == '__main__':
    import sys
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass
    k = os.environ.get('GEMINI_API_KEY')
    if not k:
        sys.exit('GEMINI_API_KEY missing')
    a = sys.argv[1:]
    print('emb:', fill_news(Path(__file__).resolve().parent, k, days=int(a[0]) if a else FILL_DAYS,
                            limit=int(a[1]) if len(a) > 1 else MAX_PER_RUN))
