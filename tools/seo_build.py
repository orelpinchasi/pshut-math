#!/usr/bin/env python3
"""בונה דפים קבועים שגוגל יכול לקרוא (SEO):
  m/<כיתה>.html      – דף לכל כיתה / שאלון (ז, ח, ט, 371 ... 572)
  m/topic-<id>.html  – דף לכל נושא
  bagrut/<id>.html   – דף לכל שאלון בגרות: כל המועדים + סרטוני הנושאים
  bagrut/<k>.html    – דף לכל מועד שיש לו פתרון מלא (sol/<k>.json)
  sitemap.xml, robots.txt, וקישורים קבועים בתחתית index.html

מריצים מתיקיית האתר אחרי כל שינוי ב-videos.json / bagrut-data.json / sol:
  python3 tools/seo_build.py
"""
import json, re, os, html, datetime, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://orelpinchasi.github.io/pshut-math/"
SITE = "פשוט להצליח במתמטיקה"
os.chdir(ROOT)
E = lambda s: html.escape(str(s), quote=True)
TODAY = datetime.date.today().isoformat()

# תאריך העלאה קבוע לכל סרטון בגרות: נשמר פעם אחת בקובץ, כדי שהדפים לא ישתנו בשכפול חלקי (shallow) של המאגר
UPLOAD_DATES_F = "tools/seo/upload_dates.json"
UPLOAD_DATES = json.load(open(UPLOAD_DATES_F, encoding="utf-8")) if os.path.exists(UPLOAD_DATES_F) else {}
def upload_date(mp4):
    if mp4 not in UPLOAD_DATES:   # סרטון חדש: תאריך ה-commit שהוסיף אותו, ואם אין – היום
        UPLOAD_DATES[mp4] = subprocess.run(["git","log","--diff-filter=A","-1","--format=%cs","--",mp4],capture_output=True,text=True).stdout.strip() or TODAY
        json.dump(dict(sorted(UPLOAD_DATES.items())), open(UPLOAD_DATES_F, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    return UPLOAD_DATES[mp4]

# ---------- נתונים ----------
idx = open("index.html", encoding="utf-8").read()
def js_obj(name):
    m = re.search(r"const %s = (\{.*?\n\});" % name, idx, re.S)
    s = m.group(1)
    s = re.sub(r"/\*.*?\*/", "", s, flags=re.S)
    s = re.sub(r'([{,]\s*)([A-Za-z_][\w-]*)\s*:', r'\1"\2":', s)       # מפתחות בלי מרכאות
    s = re.sub(r",(\s*[}\]])", r"\1", s)
    return json.loads(s)
TOPICS = js_obj("TOPICS")
CURR = js_obj("CURRICULUM")
YTIDS = json.load(open("tools/video/youtube.json", encoding="utf-8")) if os.path.exists("tools/video/youtube.json") else {}   # סרטוני בגרות שעלו ליוטיוב
VIDEOS = json.load(open("videos.json", encoding="utf-8"))            # [id, topic, codes, title]
BAG = json.load(open("bagrut-data.json", encoding="utf-8"))

GROUPS = [  # code, slug, שם קצר, שם מלא, כיתות, level-key
    ("z",  "kita-z",  "כיתה ז׳", "מתמטיקה לכיתה ז׳", "ז׳", ("mid", "ז")),
    ("h",  "kita-h",  "כיתה ח׳", "מתמטיקה לכיתה ח׳", "ח׳", ("mid", "ח")),
    ("t",  "kita-t",  "כיתה ט׳", "מתמטיקה לכיתה ט׳", "ט׳", ("mid", "ט")),
    ("3a", "371", "שאלון 371", "3 יחידות – שאלון 371 (35371)", "י׳–י״א", ("u3", "371")),
    ("3b", "372", "שאלון 372", "3 יחידות – שאלון 372 (35372)", "י״ב", ("u3", "372")),
    ("4a", "471", "שאלון 471", "4 יחידות – שאלון 471 (35471)", "י׳–י״א", ("u4", "471")),
    ("4b", "472", "שאלון 472", "4 יחידות – שאלון 472 (35472)", "י״ב", ("u4", "472")),
    ("5a", "571", "שאלון 571", "5 יחידות – שאלון 571 (35571)", "י׳–י״א", ("u5", "571")),
    ("5b", "572", "שאלון 572", "5 יחידות – שאלון 572 (35572)", "י״ב", ("u5", "572")),
]
GNAME = {g[0]: g[2] for g in GROUPS}
GSLUG = {g[0]: g[1] for g in GROUPS}
BAG_FOR = {"3a": "35371", "3b": "35372", "4a": "35471", "4b": "35472", "5a": "35571", "5b": "35572"}
TITLE = {v[0]: v[3] for v in VIDEOS}
def codes(v): return v[2].split() if isinstance(v[2], str) else v[2]
def thumb(i): return f"t/{i}.webp" if os.path.exists(f"t/{i}.webp") else f"https://i.ytimg.com/vi/{i}/mqdefault.jpg"

# ---------- תבנית ----------
def page(path, title, desc, h1, body, crumbs, extra_ld=None):
    depth = path.count("/")
    up = "../" * depth
    canon = BASE + path
    bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": BASE + u} for i, (n, u) in enumerate(crumbs)]}
    lds = [bc] + (extra_ld or [])
    ld = "\n".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in lds)
    crumb_html = " › ".join(f'<a href="{up}{u}">{E(n)}</a>' for n, u in crumbs[:-1]) + f" › <span>{E(crumbs[-1][0])}</span>"
    out = f"""<!DOCTYPE html>
<html lang="he" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{canon}">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta name="theme-color" content="#141b3a">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{SITE}">
<meta property="og:locale" content="he_IL">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{BASE}og-image.jpg">
<link rel="icon" href="{up}icons/icon-192.png" type="image/png">
<link href="https://fonts.googleapis.com/css2?family=Rubik:wght@400;500;700&family=Secular+One&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{up}m/seo.css">
<link rel="stylesheet" href="{up}a11y.css">
{ld}
</head>
<body>
<header class="top"><div class="wrap"><a class="brand" href="{up}index.html">✦ {SITE}</a>
<nav><a href="{up}m/">כל הנושאים</a><a href="{up}bagrut/">בגרות</a><a class="cta" href="{up}join.html">הצטרפות בחינם</a></nav></div></header>
<main class="wrap">
<p class="crumbs">{crumb_html}</p>
<h1>{E(h1)}</h1>
{body}
</main>
<footer><div class="wrap">{SITE} · אוראל פנחסי · <a href="{up}index.html">לאתר</a> · <a href="{up}m/">כל הנושאים</a> · <a href="{up}bagrut/">בחינות בגרות</a> · <a href="{up}privacy.html">פרטיות</a> · <a href="{up}terms.html">תנאי שימוש</a> · <a href="{up}accessibility.html">הצהרת נגישות</a></div></footer>
</body>
</html>
"""
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    open(path, "w", encoding="utf-8").write(out)
    PAGES.append(path)

def vcard(i, up):
    t = TITLE.get(i, "")
    return (f'<a class="v" href="{up}index.html?v={i}"><img src="{up if not thumb(i).startswith("http") else ""}{thumb(i)}" alt="{E(t)}" loading="lazy" width="320" height="180">'
            f'<span>{E(t)}</span></a>')

def vlist(ids, up):
    return '<div class="grid">' + "".join(vcard(i, up) for i in ids) + "</div>"

def itemlist(ids):
    return {"@context": "https://schema.org", "@type": "ItemList", "itemListElement": [
        {"@type": "ListItem", "position": n + 1, "name": TITLE.get(i, ""), "url": f"https://www.youtube.com/watch?v={i}"}
        for n, i in enumerate(ids[:100])]}

CTA = lambda up: (f'<div class="cta-box"><div><b>רוצים לעקוב אחרי ההתקדמות?</b><span>נרשמים בחינם, וכל סרטון שראיתם מסומן ✓. ממשיכים מכל מכשיר.</span></div>'
                  f'<a class="btn" href="{up}join.html">הצטרפות בחינם ←</a></div>')

PAGES = []

# ---------- שיוך שאלות בגרות לנושאים ----------
# כל שאלה בדף מועד מקושרת לדף הנושא שלה (לפי מילים בכותרת השאלה; מעדיפים נושא מהשאלון עצמו)
Q_TOPIC_RULES = [
    (r"התפלגות נורמלית|סטטיסטיקה|ממוצע|מתאם|רגרסיה", ["stats"]),
    (r"הסתברות", ["prob"]),
    (r"פיתגורס", ["pythagoras"]),
    (r"דמיון", ["similarity"]),
    (r"פונקציה טריגונומטרית|פונקציית טריגו", ["trig-func"]),
    (r"(?<!פונקציה )טריגונומטרי", ["trig-plane", "trig-right"]),
    (r"גדילה|דעיכה", ["growth"]),
    (r"קו ישר|קווים ישרים|קוויות|תכנון ליניארי", ["linear"]),
    (r"מודל ריבועי|פרבולה", ["quadratic", "analytic"]),
    (r"אנליטית|מערכת צירים|משיק", ["analytic"]),
    (r"מעגל", ["circle"]),
    (r"משולש|דלתון|טרפז|מרובע|גאומטרי", ["geometry", "combo"]),
    (r"וקטור", ["vectors"]),
    (r"תיבה|גליל|חרוט|קוביות|מנסרה|פירמידה|מרחב", ["trig-space", "vectors"]),
    (r"סדר[הו]", ["sequences"]),
    (r"מרוכבים", ["complex"]),
    (r"\be\b|ln|מעריכית|לוגריתמ", ["calc-exp"]),
    (r"קיצון", ["extremum"]),
    (r"חקירת פונקציה|פונקציה טריגונומטרית|פונקציה רציונלית|פונקציית שורש|פונקציה עם", ["calc"]),
    (r"שטח מתחת|אינטגרל", ["integrals"]),
    # 2026-12-22: נושאי חטיבת ביניים ושאלות מעורבות, כדי ששאלות בגרות יקושרו גם לדפים האלה
    (r"אלגברה|בעיה מילולית|בעיית תנועה", ["word", "equations"]),
    (r"אחוז", ["percent"]),
    (r"שאלות קצרות|מעורבות", ["mixed"]),
]
HAS_V = {v[1] for v in VIDEOS}
def q_topics(title, qid, limit=2):
    g = next((c for c, q in BAG_FOR.items() if q == qid), None)
    mine = {t for v in VIDEOS if g in codes(v) for t in [v[1]]}
    out = []
    for rx, cands in Q_TOPIC_RULES:
        if not re.search(rx, title): continue
        c = [t for t in cands if t in HAS_V and t in TOPICS]
        pick = next((t for t in c if t in mine), c[0] if c else None)
        if pick and pick not in out: out.append(pick)
        if len(out) >= limit: break
    return out
# שאלות בגרות פתורות בווידאו לפי נושא (לדפי הנושא): נושא -> [(מועד, שאלה, כותרת, שם השאלון, שם המועד)]
SOLVED_BY_TOPIC = {}
for _q in BAG["q"]:
    for _s in _q["ss"]:
        _fp = f"sol/{_s['k']}.json"
        if not os.path.exists(_fp): continue
        for _x in json.load(open(_fp, encoding="utf-8"))["q"]:
            if not (_x.get("mp4") and os.path.exists(f"media/bagrut/{_s['k']}_{_x['n']}.mp4")): continue
            for _t in q_topics(_x.get("t", ""), _q["id"]):
                SOLVED_BY_TOPIC.setdefault(_t, []).append((_s["k"], _x["n"], _x.get("t", ""), _q["id"], _s["lbl"].replace(" · ", " ")))
def _sk(r):   # מהמועד החדש לישן: שנה, ואז חודש (8 > 6 > 1)
    _, y, m = r[0].split("_"); return (-int(y), -int(m), r[3], r[1])
for _t in SOLVED_BY_TOPIC: SOLVED_BY_TOPIC[_t].sort(key=_sk)

# ---------- דפי נושא ----------
topic_groups = {}
for v in VIDEOS:
    for c in codes(v):
        topic_groups.setdefault(v[1], set()).add(c)
ORDER = list(GNAME)
GLV = {g[0]: g[5] for g in GROUPS}
HAS_VID = {v[1] for v in VIDEOS}
for tid, t in TOPICS.items():
    ids = [v[0] for v in VIDEOS if v[1] == tid]
    if not ids: continue
    name = t["name"]
    gs = sorted(topic_groups.get(tid, []), key=lambda c: ORDER.index(c) if c in ORDER else 99)
    where = ", ".join(GNAME[g] for g in gs if g in GNAME)
    # גרסה קצרה וקריאה לתיאור ולפסקת הפתיחה: "כיתות ז׳–ט׳ ולשאלונים 471, 571"
    _k = [g for g in gs if g in ("z", "h", "t")]
    _q = [GNAME[g].split()[-1] for g in gs if g in GNAME and g not in ("z", "h", "t")]
    _kl = {"z": "ז׳", "h": "ח׳", "t": "ט׳"}
    _kp = ("" if not _k else f"כיתה {_kl[_k[0]]}" if len(_k) == 1
           else "כיתות ז׳ ו-ט׳" if _k == ["z", "t"] else f"כיתות {_kl[_k[0]]}–{_kl[_k[-1]]}")
    _qp = ("" if not _q else f"שאלון {_q[0]}" if len(_q) == 1 else "שאלונים " + ", ".join(_q))
    where_s = " ול".join(x for x in (_kp, _qp) if x)
    up = "../"
    sections = ""
    for g in gs:
        gid = [v[0] for v in VIDEOS if v[1] == tid and g in codes(v)]
        if gid:
            sections += f'<h2>{E(name)} – {E(GNAME.get(g, g))} <a class="more" href="{GSLUG[g]}.html">כל הנושאים של {E(GNAME[g])} ←</a></h2>' + vlist(gid, up)
    # נושאים קשורים: שכנים בתוכנית הלימודים של אותה כיתה/שאלון + דף השאלון בבגרות
    rel = []
    for g in gs:
        lst = CURR[GLV[g][0]][GLV[g][1]] if g in GLV else []
        if tid not in lst: continue
        i = lst.index(tid)
        for j in sorted(range(len(lst)), key=lambda j: (abs(j - i), j)):
            o = lst[j]
            if o != tid and o not in rel and o in HAS_VID: rel.append(o)
            if len(rel) >= 6: break
        if len(rel) >= 6: break
    rel_html = ""
    # דפי המרכז לפי רמה (3/4/5 יח״ל) של השאלונים שהנושא שייך אליהם
    _lvs = []
    for g in gs:
        _q0 = next((q for q in BAG["q"] if q["id"] == BAG_FOR.get(g)), None)
        if _q0 and _q0["lv"][0] in "345" and _q0["lv"] not in _lvs: _lvs.append(_q0["lv"])
    lv_li = "".join(f'<li><a href="../bagrut/{l[0]}-yehidot.html">🎓 בגרות במתמטיקה {E(l.replace(chr(34), "״"))} – כל השאלונים והמועדים</a></li>' for l in _lvs)
    if rel or lv_li:
        rel_html = '<h2>נושאים קשורים</h2><ul class="toc">' + "".join(f'<li><a href="topic-{o}.html">{E(TOPICS[o]["name"])}</a></li>' for o in rel)
        rel_html += "".join(f'<li><a href="../bagrut/{BAG_FOR[g]}.html">📝 בגרות – שאלון {BAG_FOR[g]}: כל המועדים</a></li>' for g in gs if g in BAG_FOR)
        rel_html += lv_li + "</ul>"
    # המועדים האחרונים של שאלון הבגרות שהנושא שייך אליו (ss ממוין מהחדש לישן)
    BQ = {q["id"]: q for q in BAG["q"]}
    recent = ""
    # נושא שמופיע בכמה שאלונים: פחות מועדים לכל שאלון, כדי שהרשימה תישאר קצרה (עד ~4 קישורים)
    bqs = [BQ[BAG_FOR[g]] for g in gs if BAG_FOR.get(g) in BQ]
    per = {1: 3, 2: 2}.get(len(bqs), 1)
    for q in bqs:
        for s in q["ss"][:per]:
            if os.path.exists(f"bagrut/{s['k']}.html") or not os.path.exists(f"sol/{s['k']}.json"):
                recent += f'<li><a href="../bagrut/{s["k"]}.html">בגרות {q["id"]} – {E(s["lbl"].replace(" · ", " "))}</a></li>'
    if recent:
        rel_html += '<h2>בחינות בגרות אחרונות בנושא</h2><ul class="toc">' + recent + "</ul>"
    # שאלות בגרות אמיתיות שפתורות בווידאו בנושא הזה (עד 8, מהחדשות)
    sq = SOLVED_BY_TOPIC.get(tid, [])
    if sq:
        rel_html += (f'<h2>שאלות בגרות פתורות בווידאו בנושא {E(name)}</h2><ul class="toc">'
                     + "".join(f'<li><a href="../bagrut/{k}.html#q{n}">בגרות {qd} {E(lb)} – שאלה {n}' + (f': {E(tt)}' if tt else "") + '</a></li>' for k, n, tt, qd, lb in sq[:8])
                     + "</ul>")
    intro =((f"<p class=\"lead\">{len(ids)} סרטוני הסבר ותרגול" if len(ids) > 1 else "<p class=\"lead\">סרטון הסבר ותרגול")
             + f" בנושא <b>{E(name)}</b>"
             + (f" – ל{E(where_s)}" if where_s else "")
             + ". כל נושא מוסבר מהקל אל הקשה: קודם הרעיון, אחר כך תרגילים, ובסוף שאלות בסגנון בגרות. הכול בחינם, בשיטת \"פשוט להצליח\".</p>")
    # כותרת לגוגל: מתחילה בשם הנושא + "סרטוני הסבר", עד 60 תווים (כמו בדפי הכיתה)
    n_v = len(ids)
    t_cands = [f"{name} – סרטוני הסבר ותרגול | {SITE}"] + ([f"{name} – {n_v} סרטוני הסבר ותרגול"] if n_v > 1 else []) + \
              [f"{name} – סרטוני הסבר ותרגול", f"{name} – סרטוני הסבר"]
    topic_title = next((t for t in t_cands if len(t) <= 60), t_cands[-1])
    page(f"m/topic-{tid}.html",
         topic_title,
         (f"{name}: {len(ids)} סרטוני הסבר, תרגול ושאלות בגרות פתורות" if len(ids) > 1 else f"{name}: סרטון הסבר, תרגול ושאלות בגרות פתורות") + (f" ל{where_s}" if where_s else "") + ". לומדים בחינם, צעד אחרי צעד.",
         f"{name} – סרטוני הסבר ותרגול",
         intro + CTA(up) + sections + rel_html,
         [(SITE, "index.html"), ("כל הנושאים", "m/"), (name, f"m/topic-{tid}.html")],
         [itemlist(ids)])

# ---------- דפי כיתה / שאלון ----------
# דפי עבודה להדפסה לכל קבוצה (מזהי הקבוצות ב-mishbetzet-data.json) – קישור מדף הכיתה/השאלון ל-m/worksheets.html
_WSG = {g["id"]: g for g in json.load(open("mishbetzet-data.json", encoding="utf-8"))["g"]} if os.path.exists("mishbetzet-data.json") else {}
WS_FOR = {"z": ["z"], "h": ["h"], "t": ["t"], "3a": ["yy3"], "3b": ["yb3"], "4a": ["y4", "yy4"]}
for code, slug, short, full, grades, (lv, gk) in GROUPS:
    tids = CURR[lv][gk]
    up = "../"
    allids, sections = [], ""
    for tid in tids:
        ids = [v[0] for v in VIDEOS if v[1] == tid and code in codes(v)]
        if not ids: continue
        allids += ids
        sections += f'<h2 id="{tid}">{E(TOPICS[tid]["name"])} <small>({len(ids)})</small> <a class="more" href="topic-{tid}.html">לכל הסרטונים בנושא ←</a></h2>' + vlist(ids, up)
    toc = '<ul class="toc">' + "".join(f'<li><a href="#{t}">{E(TOPICS[t]["name"])}</a></li>' for t in tids if any(v[1] == t and code in codes(v) for v in VIDEOS)) + "</ul>"
    bag = ""
    if code in BAG_FOR:
        bag = (f'<p class="note">📝 בחינות בגרות קודמות עם פתרונות: <a href="../bagrut/{BAG_FOR[code]}.html">שאלון {BAG_FOR[code]} – כל המועדים</a>'
               f' · <a href="../bagrut/{code[0]}-yehidot.html">כל הבגרות ב-{code[0]} יחידות</a></p>')
    wsl = [w for w in WS_FOR.get(code, []) if w in _WSG]
    if wsl:
        nw = lambda w: sum(len(x["it"]) for x in _WSG[w]["sec"])
        bag += ('<p class="note">🖨️ דפי עבודה להדפסה: ' + " · ".join(
            f'<a href="worksheets.html#w-{E(w)}">{E(_WSG[w]["t"])} ({"דף אחד" if nw(w) == 1 else f"{nw(w)} דפים"})</a>' for w in wsl) + "</p>")
    is_mid = lv == "mid"
    # 2026-12-28: "כך זה נראה בבגרות" – 2–3 שאלות 3 יח״ל (35371/35372) פתורות בווידאו מנושאי הכיתה, נושא אחד לכל שאלה
    if is_mid:
        _bq, _seen = [], set()
        for t in tids:
            r = next((r for r in SOLVED_BY_TOPIC.get(t, []) if r[3] in ("35371", "35372") and (r[0], r[1]) not in _seen), None)
            if r: _bq.append((t, r)); _seen.add((r[0], r[1]))
            if len(_bq) >= 3: break
        if _bq:
            bag += ('<p class="note">🎓 כך זה נראה בבגרות (3 יח״ל), שאלות פתורות בווידאו: ' + " · ".join(
                f'<a href="../bagrut/{k}.html#q{n}">{E(TOPICS[t]["name"])} – בגרות {qd} {E(lb)}, שאלה {n}</a>'
                for t, (k, n, tt, qd, lb) in _bq) + "</p>")
    lead =(f"<p class=\"lead\">כל סרטוני ההסבר במתמטיקה ל<b>{E(short)}</b> – {len(allids)} סרטונים לפי הנושאים בתוכנית הלימודים: "
            + ", ".join(E(TOPICS[t]["name"]) for t in tids[:8]) + (" ועוד" if len(tids) > 8 else "") + ". "
            + ("מתאים לתרגול לקראת מבחנים ולחזרה על החומר." if is_mid else f"מתאים לכיתות {E(grades)} ולהכנה לבגרות.") + "</p>")
    # כותרת לגוגל: מתחילה במילים שמחפשים ("מתמטיקה כיתה ט׳" / "מתמטיקה 4 יחידות שאלון 35471"), עד 60 תווים
    kw = f"מתמטיקה כיתה {grades}" if is_mid else f"מתמטיקה {full.split(' – ')[0]} שאלון {BAG_FOR.get(code, '')}".strip()
    seo_title = next(t for t in (f"{kw} – סרטוני הסבר ותרגול | {SITE}", f"{kw} – סרטוני הסבר ותרגול",
                                 f"{kw} – סרטוני הסבר") if len(t) <= 60 or t.endswith("הסבר"))
    page(f"m/{slug}.html",
         seo_title,
         f"{kw}: {len(allids)} סרטוני הסבר ותרגול לפי נושאים – " + ", ".join(TOPICS[t]["name"] for t in tids[:5]) + ". בחינם.",
         f"{full} – סרטוני הסבר לפי נושא",
         lead + toc + bag + CTA(up) + sections,
         [(SITE, "index.html"), ("כל הנושאים", "m/"), (short, f"m/{slug}.html")],
         [itemlist(allids)])

# ---------- יסודי א׳–ו׳ (מתוך yesodi-topics.js) ----------
YES = []   # [(gid, כיתה, תיאור, [(tid, שם, תת-כותרת, טיפ)])]
if os.path.exists("yesodi-topics.js"):
    for m in re.finditer(r"^ ?\{id:'(\w+)',t:'([^']*)',(?:lead:'([^']*)'|s:'([^']*)',hint:'([^']*)')",
                         open("yesodi-topics.js", encoding="utf-8").read(), re.M):
        clean = lambda x: (x or "").replace("⟦", "").replace("⟧", "")
        if m.group(3) is not None: YES.append((m.group(1), m.group(2), m.group(3), []))
        elif YES: YES[-1][3].append((m.group(1), m.group(2), clean(m.group(4)), clean(m.group(5))))
if YES:
    up = "../"
    ntop = sum(len(g[3]) for g in YES)
    ytoc = '<div class="boxes">' + "".join(f'<a class="box" href="#y-{g[0]}"><b>כיתה {E(g[1])}</b><span>{E(g[2])}</span></a>' for g in YES) + "</div>"
    ysec = ""
    for gid, gt, lead_, tps in YES:
        ysec += (f'<h2 id="y-{gid}">מתמטיקה לכיתה {E(gt)} <a class="more" href="{up}yesodi.html#{gid}">לתרגול של כיתה {E(gt)} ←</a></h2>'
                 f'<p>{E(lead_)}</p><ul class="cols">'
                 + "".join(f'<li><a href="{up}yesodi.html#{gid}-{tid}"><b>{E(tn)}</b></a> – {E(ts)}<br><small>💡 {E(th)}</small></li>' for tid, tn, ts, th in tps)
                 + "</ul>")
    page("m/yesodi.html",
         "מתמטיקה ליסודי א׳–ו׳ – הסברים ותרגול לכל נושא",
         f"מתמטיקה ליסודי, כיתות א׳–ו׳: {ntop} נושאים – " + ", ".join(t[1] for g in YES for t in g[3][:1]) + ". סרטוני הסבר, תרגול, משחקים ודפי עבודה לכל נושא – בחינם.",
         "מתמטיקה ליסודי א׳–ו׳",
         f'<p class="lead">כל הנושאים במתמטיקה ליסודי, מכיתה א׳ ועד ו׳ – {ntop} נושאים. בכל נושא: הסבר, תרגול עם פתרון מלא, משחקים ודפי עבודה. הכול בחינם, בשיטת "פשוט להצליח".</p>'
         + ytoc + f'<p class="note">▶ <a href="{up}yesodi.html">כניסה לאזור היסודי באתר</a> · אחרי ו׳ ממשיכים ל<a href="kita-z.html">מתמטיקה לכיתה ז׳</a></p>'
         + ysec + CTA(up),
         [(SITE, "index.html"), ("כל הנושאים", "m/"), ("יסודי א׳–ו׳", "m/yesodi.html")])

# ---------- דפי עבודה להדפסה (מתוך mishbetzet-data.json) ----------
WS = json.load(open("mishbetzet-data.json", encoding="utf-8"))["g"] if os.path.exists("mishbetzet-data.json") else []
if WS:
    up = "../"
    WS_LINK = {"z": ("kita-z.html", "מתמטיקה לכיתה ז׳"), "h": ("kita-h.html", "מתמטיקה לכיתה ח׳"),
               "t": ("kita-t.html", "מתמטיקה לכיתה ט׳"), "y4": ("../bagrut/4-yehidot.html", "בגרות 4 יחידות"),
               "yy4": ("../bagrut/4-yehidot.html", "בגרות 4 יחידות"), "yy3": ("../bagrut/3-yehidot.html", "בגרות 3 יחידות"),
               "yb3": ("../bagrut/3-yehidot.html", "בגרות 3 יחידות")}
    nws = sum(len(s["it"]) for g in WS for s in g["sec"])
    wtoc = '<div class="boxes">' + "".join(f'<a class="box" href="#w-{E(g["id"])}"><b>{E(g["t"])}</b><span>{(lambda n: "דף אחד" if n == 1 else f"{n} דפים")(sum(len(s["it"]) for s in g["sec"]))}</span></a>' for g in WS) + "</div>"
    wsec = ""
    for g in WS:
        lk = WS_LINK.get(g["id"])
        wsec += (f'<h2 id="w-{E(g["id"])}">דפי עבודה – {E(g["t"])} <a class="more" href="{up}worksheets.html#{E(g["id"])}">לדפים באתר ←</a></h2>'
                 + (f'<p>סרטוני הסבר לאותם נושאים: <a href="{lk[0]}">{E(lk[1])}</a></p>' if lk else ""))
        for s in g["sec"]:
            wsec += f'<h3>{E(s["t"])}</h3><ul class="cols">' + "".join(
                f'<li>{E(t)} – ' + " · ".join(f'<a href="{E(u)}" rel="noopener nofollow" target="_blank">{E(l)}</a>' for l, u in f) + "</li>"
                for t, f in s["it"]) + "</ul>"
    page("m/worksheets.html",
         "דפי עבודה במתמטיקה להדפסה – ז׳ עד י״ב | " + SITE,
         f"דפי עבודה במתמטיקה להדפסה לפי כיתה ונושא: {nws} דפים לכיתות ז׳, ח׳, ט׳ ולתיכון 3 ו-4 יחידות, באדיבות הוצאת משבצת – עם סרטוני הסבר לכל נושא.",
         "דפי עבודה במתמטיקה להדפסה",
         f'<p class="lead">{nws} דפי עבודה במתמטיקה לפי כיתה ונושא – לוחצים, מורידים, מדפיסים ומתרגלים. נתקעים? יש סרטון הסבר לכל נושא.</p>'
         + wtoc + f'<p class="note">▶ <a href="{up}worksheets.html">דפי העבודה באתר</a> · <a href="index.html">כל הסרטונים לפי כיתה ונושא</a></p>'
         + wsec
         + '<p class="note">הדפים באדיבות הוצאת "משבצת" ושייכים לה, כל הזכויות שמורות. הם מקושרים לאתר שלה ולא מאוחסנים כאן. מקושרים רק הדפים שמשבצת פרסמה לתלמידים ללא סיסמה.</p>'
         + CTA(up),
         [(SITE, "index.html"), ("כל הנושאים", "m/"), ("דפי עבודה", "m/worksheets.html")])

# ---------- אינדקס נושאים ----------
# יש דף "מה חדש באתר" (m/new.html) כשיש לפחות פתרון בגרות מלא בווידאו עם תאריך ב-upload_dates.json
HAS_NEW = any(os.path.exists(f"sol/{os.path.basename(_m)[:-4].rsplit('_', 1)[0]}.json") for _m in UPLOAD_DATES)
cards = ('<a class="box" href="yesodi.html"><b>יסודי א׳–ו׳</b><span>מתמטיקה ליסודי – כל הנושאים</span></a>' if YES else "") + "".join(f'<a class="box" href="{g[1]}.html"><b>{E(g[2])}</b><span>{E(g[3])}</span></a>' for g in GROUPS) + ('<a class="box" href="worksheets.html"><b>דפי עבודה</b><span>דפי עבודה להדפסה לפי כיתה</span></a>' if WS else "")
lv_top = "".join(f'<a class="box" href="../bagrut/{n}-yehidot.html"><b>בגרות {E(ql[0]["lv"].replace(chr(34), "״"))}</b><span>שאלונים {" ו-".join(q["id"] for q in ql)} – כל המועדים ופתרונות</span></a>'
                 for n in "345" for ql in [[q for q in BAG["q"] if q["lv"][0] == n]] if ql)   # קיצור לדפי 3/4/5 יחידות
tl = "".join(f'<li><a href="topic-{tid}.html">{E(t["name"])}</a> <small>({sum(1 for v in VIDEOS if v[1]==tid)})</small></li>'
             for tid, t in TOPICS.items() if any(v[1] == tid for v in VIDEOS))
page("m/index.html", f"סרטוני מתמטיקה לפי כיתה ונושא – ז׳ עד י״ב, 3/4/5 יח״ל | {SITE}",
     f"{len(VIDEOS)} סרטוני הסבר במתמטיקה: חטיבת ביניים (ז׳–ט׳) ותיכון 3, 4 ו-5 יחידות. בוחרים כיתה או נושא ולומדים בחינם.",
     "סרטוני מתמטיקה לפי כיתה ונושא",
     f'<p class="lead">{len(VIDEOS)} סרטוני הסבר, תרגול ושאלות בגרות פתורות – מכיתה ז׳ ועד 5 יחידות. בחרו כיתה או שאלון:</p><div class="boxes">{cards}</div>'
     + (f'<h2>בגרות במתמטיקה לפי רמה</h2><div class="boxes">{lv_top}</div>' if lv_top else "")
     + ('<p class="note">🆕 <a href="new.html">מה חדש באתר – פתרונות בגרות שנוספו לאחרונה בווידאו</a></p>' if HAS_NEW else "")
     + CTA("../") + f'<h2>כל הנושאים</h2><ul class="cols">{tl}</ul>',
     [(SITE, "index.html"), ("כל הנושאים", "m/")])

# ---------- בגרות ----------
SEASON = {"1": "חורף", "6": "קיץ מועד א", "8": "קיץ מועד ב"}
def sess_name(s): return s["lbl"].replace(" · ", " ")
def sess_nav(q, s):   # ניווט למועד הקודם (ישן יותר) ולמועד הבא (חדש יותר) של אותו שאלון; ב-ss המועדים מהחדש לישן
    ss = q["ss"]; i = next(j for j, o in enumerate(ss) if o["k"] == s["k"])
    prv = ss[i + 1] if i + 1 < len(ss) else None; nxt = ss[i - 1] if i > 0 else None
    parts = ([f'→ המועד הקודם: <a href="{prv["k"]}.html" rel="prev">{q["id"]} – {E(sess_name(prv))}</a>'] if prv else []) \
          + ([f'המועד הבא: <a href="{nxt["k"]}.html" rel="next">{q["id"]} – {E(sess_name(nxt))}</a> ←'] if nxt else [])
    # המועד המקביל בשאלון השני של אותה רמה (למשל 35471 ↔ 35472 באותו מועד), כי ניגשים לשניהם באותה עונה
    tw = next((o for o in BAG["q"] if o["lv"] == q["lv"] and o["id"] != q["id"]), None)
    pk = tw and f'{tw["id"]}{s["k"][len(q["id"]):]}'
    po = tw and next((o for o in tw["ss"] if o["k"] == pk), None)
    pair = (f'<p class="note sessnav">📄 באותו מועד, בשאלון השני של הרמה: <a href="{pk}.html">בגרות {tw["id"]} – {E(sess_name(po))}</a></p>') if po else ""
    return (f'<p class="note sessnav">{" · ".join(parts)}</p>' if parts else "") + pair
def sess_faq(q, s, lv, nm, solved=None, nsv=0, nq=0):
    """שאלות נפוצות לדף מועד – רק מתוך הנתונים. מחזיר (html, FAQPage)."""
    qid, nm_s = q["id"], sess_name(s); hy = s.get("hy", "").replace('"', "״")
    f = [(f"מתי התקיימה בחינת הבגרות {qid} {nm_s}?",
          f"בחינת הבגרות במתמטיקה {qid} ({lv}, {nm}) התקיימה ב{nm_s}" + (f", שנת הלימודים {hy}" if hy else "") + ".")]
    if s.get("pdf"):
        f.append((f"איפה אפשר למצוא את השאלון והפתרון הרשמי של {qid} {nm_s}?",
                  "בראש הדף יש קישור לשאלון המקורי" + (" ולפתרון הרשמי של משרד החינוך" if s.get("sol") else "") + ("." if solved else ", וגם לדף הנוסחאות.")))
    if solved is not None and solved:
        f.append((f"אילו שאלות פתורות בווידאו במועד הזה?",
                  (f"כל {len(solved)} השאלות" if len(solved) == nq else f"{len(solved)} שאלות") + " פתורות בווידאו: " + "; ".join(f"שאלה {n} – {t}" if t else f"שאלה {n}" for n, t in solved) + ". לכל שאלה יש גם פתרון כתוב לכל סעיף."))
    else:
        f.append((f"יש פתרון בווידאו ל-{qid} {nm_s}?",
                  (f"בדף יש {nsv} סרטונים לשאלות מהמועד הזה, ו" if nsv else "למועד הזה עדיין אין פתרון מלא בווידאו, אבל ")
                  + f"יש סרטוני הסבר לכל הנושאים בשאלון {qid}."))
    html = f'<h2>שאלות נפוצות על {qid} {E(nm_s)}</h2><div class="faq">' + "".join(f'<details><summary>{E(a)}</summary><p>{E(b)}</p></details>' for a, b in f) + "</div>"
    return html, {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": a, "acceptedAnswer": {"@type": "Answer", "text": b}} for a, b in f]}
bag_cards = ""
for q in BAG["q"]:
    qid = q["id"]; lv = q["lv"].replace('"', "״"); nm = q["nm"]; gr = q["gr"].replace('"', "״")
    up = "../"
    parts = ""
    pids = []
    for p in q["parts"]:
        ids = [x[0] for x in p["v"]]; pids += ids
        parts += f'<h3>{E(p["t"])} <small>{E(p.get("d",""))}</small></h3>' + vlist(ids, up)
    rows = ""
    # השאלון השני של אותה רמה – לעמודת "המועד המקביל" (רק כשהמועד קיים בנתונים שלו)
    twq = next((o for o in BAG["q"] if o["lv"] == q["lv"] and o["id"] != q["id"]), None)
    twk = {o["k"] for o in twq["ss"]} if twq else set()
    for s in q["ss"]:
        full = os.path.exists(f"sol/{s['k']}.json")
        pk = twq and f'{twq["id"]}{s["k"][len(qid):]}'
        pair_td = f'<td><a href="{pk}.html" title="בגרות {twq["id"]} – {E(sess_name(s))}">{twq["id"]}</a></td>' if pk in twk else '<td>–</td>'
        sol_link = f'<a class="go" href="{s["k"]}.html">▶ פתרון מלא בווידאו</a>' if full else f'<a href="{s["k"]}.html">דף המועד ←</a>'
        rows += (f'<tr><td><b>{E(sess_name(s))}</b> <small>{E(s.get("hy","").replace(chr(34),"״"))}</small></td>'
                 + (f'<td><a href="{E(s["pdf"])}" target="_blank" rel="noopener">השאלון</a></td>' if s.get("pdf") else '<td>–</td>')
                 + (f'<td><a href="{E(s["sol"])}" target="_blank" rel="noopener">פתרון רשמי</a></td>' if s.get("sol") else '<td>–</td>') + f'<td>{sol_link}</td>' + pair_td + '</tr>')
    years = sorted({s["k"].split("_")[1] for s in q["ss"]})
    title = f"בגרות {qid[2:]} ({qid}) במתמטיקה {lv} – כל המועדים {years[0]}–{years[-1]} עם פתרונות | {SITE}"
    desc = f"פתרון בגרות {qid[2:]} – שאלון {qid}, {lv}, {nm} (כיתה {gr}): כל בחינות הבגרות {years[0]}–{years[-1]}, חורף וקיץ, עם השאלון והפתרון, וסרטוני הסבר לכל נושא בשאלון."
    # שאלות נפוצות – רק מתוך הנתונים (FAQPage)
    nfull = sum(1 for s in q["ss"] if os.path.exists(f"sol/{s['k']}.json"))
    faq = [(f"לאיזו כיתה ורמה מיועד שאלון {qid}?",
            f"שאלון {qid} הוא {nm} של מתמטיקה ב-{lv}, ונבחנים בו בכיתה {gr}.")]
    if q.get("w"):
        faq.append((f"כמה שווה שאלון {qid} מציון הבגרות?", f"שאלון {qid} שווה {q['w']} מהציון במתמטיקה ב-{lv}."))
    faq.append((f"אילו נושאים יש בשאלון {qid}?", f"הנושאים בשאלון {qid}: " + "; ".join(p["t"].replace(" — ", ": ") for p in q["parts"]) + ". לכל נושא יש סרטוני הסבר בדף הזה."))
    faq.append((f"איפה יש פתרונות לבחינות קודמות ודף נוסחאות לשאלון {qid}?",
                f"בדף הזה יש {len(q['ss'])} מועדים מהשנים {years[0]}–{years[-1]}, ולכל מועד השאלון והפתרון הרשמי של משרד החינוך"
                + (f"; ל-{nfull} מהם יש גם פתרון מלא בווידאו" if nfull else "") + f". דף הנוסחאות ל-{lv} מקושר מתחת לטבלת המועדים."))
    faq_html = '<h2>שאלות נפוצות על שאלון ' + qid + '</h2><div class="faq">' + "".join(f'<details><summary>{E(a)}</summary><p>{E(b)}</p></details>' for a, b in faq) + "</div>"
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": a, "acceptedAnswer": {"@type": "Answer", "text": b}} for a, b in faq]}
    page(f"bagrut/{qid}.html", title, desc, f"שאלון {qid} – {lv}, {nm}",
         f'<p class="lead">שאלון <b>{qid}</b> הוא {E(nm)} של מתמטיקה ב<b>{E(lv)}</b> (כיתה {E(gr)}, {E(q.get("w",""))} מהציון). '
         f'כאן כל הבחינות מהשנים {years[0]}–{years[-1]} – השאלון והפתרון הרשמי של משרד החינוך לכל מועד – וסרטוני הסבר על כל נושא שמופיע בבחינה.</p>'
         + CTA(up)
         + f'<h2>בחינות קודמות ופתרונות</h2><div class="tw"><table><thead><tr><th>מועד</th><th>שאלון</th><th>פתרון</th><th></th><th>השאלון השני</th></tr></thead><tbody>{rows}</tbody></table></div>'
         + f'<p class="note">דף נוסחאות: <a href="{E(BAG["formula"].get(lv[0], ""))}" target="_blank" rel="noopener">דף הנוסחאות ל{E(lv)}</a></p>'
         + f'<p class="note">📚 <a href="{lv[0]}-yehidot.html">כל הבגרות במתמטיקה {E(lv)} – שני השאלונים וכל המועדים</a></p>'
         + f'<h2>סרטוני הסבר לפי הנושאים בשאלון</h2>{parts}' + faq_html,
         [(SITE, "index.html"), ("בחינות בגרות", "bagrut/"), (f"שאלון {qid}", f"bagrut/{qid}.html")],
         [itemlist(pids), faq_ld])
    bag_cards += f'<a class="box" href="{qid}.html"><b>{qid}</b><span>{E(lv)} · {E(nm)} · כיתה {E(gr)}</span></a>'

    # דפי מועד בלי פתרון מלא: שאלון, פתרון רשמי וסרטוני הנושאים
    for s in q["ss"]:
        if os.path.exists(f"sol/{s['k']}.json"): continue
        nm_s = sess_name(s)
        hy = s.get("hy", "").replace('"', "״")
        sv = [x[0] for x in s.get("v", []) if isinstance(x, (list, tuple)) and x and x[0] in TITLE]
        others = [o for o in q["ss"] if o["k"] != s["k"]][:6]
        sf_html, sf_ld = sess_faq(q, s, lv, nm, nsv=len(sv))
        page(f"bagrut/{s['k']}.html",
             # כותרת עד ~60 תווים: מתחילה במילים שמחפשים, "פתרון רשמי" רק כשיש קישור אליו, ושם האתר רק כשיש מקום
             (lambda t: t + f" | {SITE}" if len(t) + len(SITE) + 3 <= 60 else t)(
                 f"פתרון בגרות {qid} {nm_s} – שאלון ופתרון רשמי" if s.get("sol") else f"בגרות {qid} {nm_s} – השאלון המקורי"),
             # התיאור מתחיל במילים שמחפשים ("פתרון בגרות 35471 קיץ מועד א 2025"), ומזכיר פתרון רשמי רק כשיש קישור אליו
             ("פתרון בגרות" if s.get("sol") else "בגרות") + f" {qid} {nm_s}" + (f" ({hy})" if hy else "") + f" במתמטיקה, {lv}: "
             + ("השאלון המקורי והפתרון הרשמי של משרד החינוך" if s.get("sol") else "השאלון המקורי")
             + (", סרטונים לשאלות מהמועד" if sv else "") + " וסרטוני הסבר לכל נושא בשאלון.",
             f"בגרות {qid} – {nm_s}",
             f'<p class="lead">בחינת הבגרות במתמטיקה <b>{qid}</b> ({E(lv)}, {E(nm)}, כיתה {E(gr)}) – <b>{E(nm_s)}</b>' + (f" {E(hy)}" if hy else "") + '. '
             + ('כאן השאלון המקורי והפתרון הרשמי של משרד החינוך' if s.get("sol") else 'כאן השאלון המקורי') + ', וסרטוני הסבר על הנושאים שמופיעים בשאלון.</p>'
             + '<div class="boxes">' + (f'<a class="box" href="{E(s["pdf"])}" target="_blank" rel="noopener"><b>📄 השאלון</b><span>{qid} – {E(nm_s)}</span></a>' if s.get("pdf") else "")
             + (f'<a class="box" href="{E(s["sol"])}" target="_blank" rel="noopener"><b>✅ פתרון רשמי</b><span>משרד החינוך</span></a>' if s.get("sol") else "") +
             f'<a class="box" href="{E(BAG["formula"].get(lv[0], ""))}" target="_blank" rel="noopener"><b>📐 דף נוסחאות</b><span>{E(lv)}</span></a></div>'
             + sess_nav(q, s) + CTA(up)
             + (f'<h2>סרטונים לשאלות מהמועד הזה</h2>' + vlist(sv, up) if sv else "")
             + f'<h2>סרטוני הסבר לפי הנושאים בשאלון {qid}</h2>{parts}'
             + '<h2>מועדים נוספים</h2><ul class="toc">' + "".join(f'<li><a href="{o["k"]}.html">{qid} – {E(sess_name(o))}</a></li>' for o in others)
             + f'<li><a href="{qid}.html">כל המועדים של שאלון {qid} ←</a></li>'
             + f'<li><a href="{lv[0]}-yehidot.html">כל הבגרות במתמטיקה {E(lv)} – שני השאלונים ←</a></li></ul>' + sf_html,
             [(SITE, "index.html"), ("בחינות בגרות", "bagrut/"), (f"שאלון {qid}", f"bagrut/{qid}.html"), (nm_s, f"bagrut/{s['k']}.html")],
             [itemlist(pids), sf_ld])

    # דפי מועד עם פתרון מלא
    for s in q["ss"]:
        fp = f"sol/{s['k']}.json"
        if not os.path.exists(fp): continue
        d = json.load(open(fp, encoding="utf-8"))
        nm_s = sess_name(s)
        qs, vids = "", []
        for x in d["q"]:
            steps = "".join(
                f'<div class="part"><b>סעיף {E(st["l"])}</b>'
                + ("<ul>" + "".join(f"<li dir=\"auto\">{E(b)}</li>" for b in st.get("b", [])) + "</ul>" if st.get("b") else "")
                + f'<p class="ans">תשובה: ' + "<br>".join(E(a) for a in st.get("a", "").split("||")) + "</p></div>"
                for st in x.get("s", []))
            mp4 = f"media/bagrut/{s['k']}_{x['n']}.mp4"
            vid = ""
            if x.get("mp4") and os.path.exists(mp4):
                vid = f'<video controls preload="none" playsinline src="../{mp4}"></video>'
                vk = f"{s['k']}_{x['n']}"; th = f"media/thumbs/{vk}.jpg"; yid = YTIDS.get(vk)
                if os.path.exists(th): vid = vid.replace('<video ', f'<video poster="../{th}" ', 1)
                if yid: vid += f'<p class="note">▶️ <a href="https://www.youtube.com/watch?v={yid}" target="_blank" rel="noopener">לצפייה בסרטון ביוטיוב</a></p>'
                vo = {"@type": "VideoObject", "name": f"פתרון בגרות {qid[2:]} ({qid}) {nm_s} – שאלה {x['n']}: {x.get('t','')}",
                      "description": f"פתרון מלא בווידאו לשאלה {x['n']} ({x.get('t','')}) בבחינת הבגרות במתמטיקה {qid}, {nm_s}: כל סעיף צעד אחרי צעד.",
                      "thumbnailUrl": BASE + (th if os.path.exists(th) else "og-image.jpg"), "uploadDate": upload_date(mp4),
                      "contentUrl": BASE + mp4, "inLanguage": "he", "url": f"{BASE}bagrut/{s['k']}.html#q{x['n']}"}
                try:
                    sec = float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",mp4],capture_output=True,text=True).stdout)
                    vo["duration"] = f"PT{int(sec)//60}M{int(sec)%60}S"
                except Exception: pass
                if yid: vo["embedUrl"] = f"https://www.youtube.com/embed/{yid}"; vo["sameAs"] = f"https://www.youtube.com/watch?v={yid}"
                if x.get("ch"):   # רגעים מרכזיים בגוגל: כל סעיף הוא קטע בסרטון
                    vo["hasPart"] = [{"@type": "Clip", "name": f"סעיף {c['l']}", "startOffset": int(c["t0"]), "endOffset": int(c["t1"]),
                                      "url": f"{BASE}bagrut/{s['k']}.html?t={int(c['t0'])}#q{x['n']}"} for c in x["ch"]]
                vids.append(vo)
            qt = q_topics(x.get("t", ""), qid)
            tl_q = ('<p class="note">📚 סרטוני הסבר בנושא: ' + " · ".join(f'<a href="../m/topic-{t}.html">{E(TOPICS[t]["name"])}</a>' for t in qt) + "</p>") if qt else ""
            qs += f'<section class="q" id="q{x["n"]}"><h2>שאלה {x["n"]} – {E(x.get("t",""))}</h2>{tl_q}{vid}{steps}</section>'
        toc = '<ul class="toc">' + "".join(f'<li><a href="#q{x["n"]}">שאלה {x["n"]} – {E(x.get("t",""))}</a></li>' for x in d["q"]) + "</ul>"
        sf_html, sf_ld = sess_faq(q, s, lv, nm, nq=len(d["q"]), solved=[(x["n"], x.get("t", "")) for x in d["q"] if x.get("mp4") and os.path.exists(f"media/bagrut/{s['k']}_{x['n']}.mp4")])
        title = f"פתרון בגרות {qid[2:]} ({qid}) {nm_s} – פתרון מלא בווידאו לכל השאלות | {SITE}"
        desc = f"פתרון בגרות {qid[2:]} {nm_s}: פתרון מלא לבחינת הבגרות במתמטיקה {qid} ({lv}) – סרטון הסבר לכל שאלה, פתרון כתוב לכל סעיף ותשובות סופיות."
        page(f"bagrut/{s['k']}.html", title, desc, f"פתרון בגרות {qid} – {nm_s}",
             f'<p class="lead">פתרון מלא לבחינת הבגרות <b>{qid}</b> ({E(lv)}, {E(nm)}) – <b>{E(nm_s)}</b>. לכל שאלה: סרטון הסבר, הדרך בכל סעיף והתשובה הסופית.</p>'
             f'<p class="note"><a href="{E(s["pdf"])}" target="_blank" rel="noopener">השאלון המקורי</a> · ' + (f'<a href="{E(s["sol"])}" target="_blank" rel="noopener">הפתרון הרשמי של משרד החינוך</a> · ' if s.get("sol") else "") + f'<a href="{qid}.html">כל המועדים של שאלון {qid}</a> · <a href="{lv[0]}-yehidot.html">כל הבגרות ב{E(lv)}</a></p>'
             + sess_nav(q, s) + toc + CTA(up) + qs
             + sf_html
             + '<script>(function(){var t=+new URLSearchParams(location.search).get("t"),v=location.hash&&document.querySelector(location.hash+" video");if(t&&v){v.preload="metadata";v.addEventListener("loadedmetadata",function(){v.currentTime=t},{once:true});v.load()}})()</script>',
             [(SITE, "index.html"), ("בחינות בגרות", "bagrut/"), (f"שאלון {qid}", f"bagrut/{qid}.html"), (nm_s, f"bagrut/{s['k']}.html")],
             ([{"@context": "https://schema.org", "@graph": vids}] if vids else []) + [sf_ld])

# ---------- דפי מרכז לפי רמה: 3 / 4 / 5 יחידות ----------
LV_CODES = {"3": ("3a", "3b"), "4": ("4a", "4b"), "5": ("5a", "5b")}
lv_cards = ""; LV_LINKS = []
for n, gc in LV_CODES.items():
    qs_l = [q for q in BAG["q"] if q["lv"][0] == n]
    if not qs_l: continue
    lv = qs_l[0]["lv"].replace('"', "״"); up = "../"
    boxes = "".join(f'<a class="box" href="{q["id"]}.html"><b>שאלון {q["id"]}</b><span>{E(q["nm"])} · כיתה {E(q["gr"].replace(chr(34),"״"))} · {E(q.get("w",""))} מהציון</span></a>' for q in qs_l)
    sess, nfull, allyears = "", 0, set()
    for q in qs_l:
        li = []
        for s_ in q["ss"]:
            full = os.path.exists(f"sol/{s_['k']}.json"); nfull += full; allyears.add(s_["k"].split("_")[1])
            li.append(f'<li><a href="{s_["k"]}.html">{q["id"]} – {E(sess_name(s_))}</a>' + (' <small>▶ פתרון מלא בווידאו</small>' if full else "") + "</li>")
        sess += f'<h3>שאלון {q["id"]} – {E(q["nm"])}</h3><ul class="cols">' + "".join(li) + "</ul>"
    yrs = sorted(allyears)
    tl_l = "".join(f'<li><a href="../m/topic-{tid}.html">{E(t["name"])}</a></li>' for tid, t in TOPICS.items()
                   if tid in HAS_VID and topic_groups.get(tid, set()) & set(gc))
    grp = "".join(f'<li><a href="../m/{GSLUG[c]}.html">{E(GNAME[c])} – כל סרטוני ההסבר</a></li>' for c in gc)
    faq = [(f"כמה שאלונים יש בבגרות במתמטיקה {lv}?",
            f"בבגרות במתמטיקה {lv} יש {len(qs_l)} שאלונים: " + "; ".join(f'{q["id"]} ({q["nm"]}, כיתה {q["gr"].replace(chr(34),"״")}' + (f', {q["w"]} מהציון' if q.get("w") else "") + ")" for q in qs_l) + "."),
           (f"איפה יש בחינות בגרות קודמות עם פתרונות ל{lv}?",
            f"בדף הזה יש קישור ל-{sum(len(q['ss']) for q in qs_l)} מועדים מהשנים {yrs[0]}–{yrs[-1]}, ולכל מועד השאלון והפתרון הרשמי של משרד החינוך"
            + (f"; ל-{nfull} מהם יש גם פתרון מלא בווידאו." if nfull else ".")),
           (f"איפה דף הנוסחאות ל{lv}?", f"דף הנוסחאות הרשמי ל{lv} מקושר בדף הזה, מתחת לרשימת השאלונים.")]
    faq_html = f'<h2>שאלות נפוצות על בגרות {E(lv)}</h2><div class="faq">' + "".join(f'<details><summary>{E(a)}</summary><p>{E(b)}</p></details>' for a, b in faq) + "</div>"
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": a, "acceptedAnswer": {"@type": "Answer", "text": b}} for a, b in faq]}
    ids_l = [i for q in qs_l for p_ in q["parts"] for i in [x[0] for x in p_["v"]]]
    page(f"bagrut/{n}-yehidot.html",
         f"בגרות במתמטיקה {lv} – שאלונים {', '.join(q['id'] for q in qs_l)} ופתרונות | {SITE}",
         f"בגרות במתמטיקה {lv}: שאלונים " + " ו-".join(q["id"] for q in qs_l) + f" – כל המועדים {yrs[0]}–{yrs[-1]} עם השאלון והפתרון הרשמי, דף נוסחאות וסרטוני הסבר לכל נושא. בחינם.",
         f"בגרות במתמטיקה {lv}",
         f'<p class="lead">כל מה שצריך לבגרות במתמטיקה <b>{E(lv)}</b> במקום אחד: {len(qs_l)} השאלונים, כל המועדים מהשנים {yrs[0]}–{yrs[-1]} עם השאלון והפתרון הרשמי, וסרטוני הסבר לפי נושא.</p>'
         f'<div class="boxes">{boxes}</div>'
         f'<p class="note">📐 <a href="{E(BAG["formula"].get(n, ""))}" target="_blank" rel="noopener">דף הנוסחאות ל{E(lv)}</a></p>'
         + ('<p class="note">🆕 <a href="../m/new.html">מה חדש באתר – פתרונות בגרות שנוספו לאחרונה בווידאו</a></p>' if HAS_NEW else "")
         + CTA(up) + f'<h2>כל המועדים</h2>{sess}'
         + f'<h2>סרטוני הסבר לפי שאלון</h2><ul class="toc">{grp}</ul>'
         + (f'<h2>הנושאים ב{E(lv)}</h2><ul class="cols">{tl_l}</ul>' if tl_l else "") + faq_html,
         [(SITE, "index.html"), ("בחינות בגרות", "bagrut/"), (lv, f"bagrut/{n}-yehidot.html")],
         [itemlist(ids_l), faq_ld])
    lv_cards += f'<a class="box" href="{n}-yehidot.html"><b>{E(lv)}</b><span>שאלונים {" ו-".join(q["id"] for q in qs_l)}</span></a>'
    LV_LINKS.append(f'<a href="bagrut/{n}-yehidot.html">בגרות במתמטיקה {E(lv)}</a>')

page("bagrut/index.html", f"בחינות בגרות במתמטיקה עם פתרונות – 3, 4 ו-5 יחידות | {SITE}",
     "כל בחינות הבגרות במתמטיקה בתוכנית החדשה: שאלונים 35371, 35372, 35471, 35472, 35571, 35572 – כל המועדים עם שאלון, פתרון וסרטוני הסבר.",
     "בחינות בגרות במתמטיקה – שאלונים ופתרונות",
     f'<p class="lead">בחרו שאלון: כל המועדים משנת 2022 ועד היום, עם השאלון, הפתרון הרשמי וסרטוני הסבר לכל נושא. לחלק מהמועדים יש גם פתרון מלא בווידאו.</p><div class="boxes">{lv_cards}</div><h2>כל השאלונים</h2><div class="boxes">{bag_cards}</div>' + CTA("../")
     + f'<p class="note">🆕 <a href="../m/new.html">מה חדש באתר – פתרונות בגרות שנוספו לאחרונה</a> · רוצים לתרגל לפי נושא? <a href="../m/">כל הסרטונים לפי כיתה ונושא</a> · <a href="../bagrut.html">עמוד הבגרות באתר</a></p>',
     [(SITE, "index.html"), ("בחינות בגרות", "bagrut/")])

# ---------- מה חדש באתר: פתרונות הבגרות בווידאו שנוספו לאחרונה (לפי upload_dates.json) ----------
_last = {}
for _mp4, _d in UPLOAD_DATES.items():
    _k = os.path.basename(_mp4)[:-4].rsplit("_", 1)[0]
    if os.path.exists(f"bagrut/{_k}.html") and os.path.exists(f"sol/{_k}.json"): _last[_k] = max(_last.get(_k, ""), _d)
_recent = sorted(_last, key=lambda k: (_last[k], k), reverse=True)[:12]
NEW_OK = bool(_recent)
if NEW_OK:
    _li, _ld = "", []
    for _k in _recent:
        _q = next(o for o in BAG["q"] if _k.startswith(o["id"] + "_")); _s = next(o for o in _q["ss"] if o["k"] == _k)
        _d = json.load(open(f"sol/{_k}.json", encoding="utf-8"))
        _sv = [x for x in _d["q"] if x.get("mp4") and os.path.exists(f"media/bagrut/{_k}_{x['n']}.mp4")]
        _y, _m, _dd = _last[_k].split("-"); _nm = f"פתרון בגרות {_q['id']} {sess_name(_s)}"
        _li += (f'<li><a href="../bagrut/{_k}.html"><b>{E(_nm)}</b></a> <small>({E(_q["lv"].replace(chr(34), "״"))} · עודכן {int(_dd)}.{int(_m)}.{_y} · {len(_sv)} שאלות בווידאו)</small>'
                + ('<br><small>' + " · ".join(f'<a href="../bagrut/{_k}.html#q{x["n"]}">שאלה {x["n"]}' + (f" – {E(x['t'])}" if x.get("t") else "") + "</a>" for x in _sv) + "</small>" if _sv else "") + "</li>")
        _ld.append({"@type": "ListItem", "position": len(_ld) + 1, "name": _nm, "url": f"{BASE}bagrut/{_k}.html"})
    page("m/new.html", f"מה חדש באתר – פתרונות בגרות חדשים בווידאו | {SITE}",
         f"פתרונות הבגרות במתמטיקה שנוספו לאתר לאחרונה: {len(_recent)} מועדים עם סרטון הסבר לכל שאלה ופתרון כתוב לכל סעיף – 3, 4 ו-5 יחידות.",
         "מה חדש באתר",
         f'<p class="lead">פתרונות הבגרות המלאים בווידאו שנוספו לאתר לאחרונה, מהחדש לישן. לכל שאלה יש סרטון הסבר, הדרך בכל סעיף והתשובה הסופית.</p>'
         f'<ul class="newlist">{_li}</ul>' + CTA("../")
         + '<p class="note">עוד באתר: <a href="../bagrut/">כל בחינות הבגרות</a> · <a href="../bagrut/3-yehidot.html">3 יח״ל</a> · <a href="../bagrut/4-yehidot.html">4 יח״ל</a> · <a href="../bagrut/5-yehidot.html">5 יח״ל</a> · <a href="index.html">כל הסרטונים לפי כיתה ונושא</a></p>',
         [(SITE, "index.html"), ("מה חדש באתר", "m/new.html")],
         [{"@context": "https://schema.org", "@type": "ItemList", "itemListElement": _ld}])

# ---------- sitemap + robots ----------
MAIN = ["", "join.html", "bagrut.html", "solve.html", "worksheets.html", "yesodi.html", "learn.html", "lesson.html", "privacy.html", "accessibility.html", "terms.html"]
urls = [BASE + u for u in MAIN if u == "" or os.path.exists(u)] + [BASE + (p[:-10] if p.endswith("index.html") else p) for p in PAGES]
sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + \
     "".join(f"  <url><loc>{u}</loc><lastmod>{TODAY}</lastmod></url>\n" for u in urls) + "</urlset>\n"
open("sitemap.xml", "w", encoding="utf-8").write(sm)
open("robots.txt", "w", encoding="utf-8").write(f"User-agent: *\nAllow: /\n\nSitemap: {BASE}sitemap.xml\n")

# ---------- קישורים קבועים בתחתית עמוד הבית ----------
links = ('<nav class="seo-links" aria-label="מפת האתר"><div class="wrap">'
         '<div><b>לפי כיתה ושאלון</b>' + ('<a href="m/yesodi.html">מתמטיקה ליסודי א׳–ו׳</a>' if YES else "") + "".join(f'<a href="m/{g[1]}.html">{E(g[3])}</a>' for g in GROUPS) + ('<a href="m/worksheets.html">דפי עבודה במתמטיקה להדפסה</a>' if WS else "") + '</div>'
         '<div><b>בחינות בגרות</b>' + ('<a href="m/new.html">מה חדש באתר – פתרונות בגרות חדשים</a>' if NEW_OK else "") + "".join(LV_LINKS) + "".join(f'<a href="bagrut/{q["id"]}.html">שאלון {q["id"]} – {E(q["lv"].replace(chr(34),"״"))}</a>' for q in BAG["q"]) + '</div>'
         '<div><b>נושאים</b>' + "".join(f'<a href="m/topic-{tid}.html">{E(t["name"])}</a>' for tid, t in TOPICS.items() if any(v[1]==tid for v in VIDEOS)) + '</div>'
         '</div></nav>')
s = open("index.html", encoding="utf-8").read()
block = f"<!--seo-links-->{links}<!--/seo-links-->"
if "<!--seo-links-->" in s:
    s = re.sub(r"<!--seo-links-->.*?<!--/seo-links-->", lambda m: block, s, flags=re.S)
else:
    s = s.replace("</footer>", block + "\n</footer>", 1) if "</footer>" in s else s.replace("</body>", block + "\n</body>", 1)
open("index.html", "w", encoding="utf-8").write(s)

# ---------- שורת קישורים קצרה בתחתית solve.html ו-lesson.html (דפים דינמיים) ----------
mini = ('<nav class="seo-mini" aria-label="עוד באתר" style="margin-top:10px;line-height:2">עוד באתר: '
        + " · ".join(['<a href="m/index.html">כל הנושאים לפי כיתה</a>', '<a href="bagrut/index.html">בחינות בגרות עם פתרונות</a>']
                     + (['<a href="m/new.html">מה חדש באתר</a>'] if NEW_OK else [])
                     + (['<a href="m/yesodi.html">יסודי א׳–ו׳</a>'] if YES else [])
                     + [f'<a href="m/{g[1]}.html">{E(g[3])}</a>' for g in GROUPS if g[1].startswith("kita-")]
                     + [l.replace("בגרות במתמטיקה ", "בגרות ") for l in LV_LINKS])
        + '</nav>')
for _f in ("solve.html", "lesson.html"):
    if not os.path.exists(_f):
        continue
    _s = open(_f, encoding="utf-8").read()
    _b = f"<!--seo-mini-->{mini}<!--/seo-mini-->"
    if "<!--seo-mini-->" in _s:
        _s = re.sub(r"<!--seo-mini-->.*?<!--/seo-mini-->", lambda m: _b, _s, flags=re.S)
    elif "</footer>" in _s:
        _s = _s.replace("</footer>", _b + "</footer>", 1)
    open(_f, "w", encoding="utf-8").write(_s)
print(f"{len(PAGES)} pages, {len(urls)} sitemap urls")

# ---------- בדיקת קישורים פנימיים שבורים (אזהרה בלבד) ----------
try:
    import subprocess, sys as _sys
    _r = subprocess.run([_sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "seo", "check_links.py")],
                        capture_output=True, text=True)
    print(_r.stdout.strip().splitlines()[-1] if _r.returncode == 0 else "WARNING broken links:\n" + _r.stdout.strip())
except Exception as _e:
    print("link check skipped:", _e)
