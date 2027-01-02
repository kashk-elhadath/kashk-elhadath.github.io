#!/usr/bin/env python3
# مولّد موقع «كشك الحدث» الثابت من بيانات شيت جوجل (عبر واجهة JSON في Apps Script)
import json, os, shutil, sys, urllib.request, urllib.parse, html, datetime, re

BASE = "https://kashk-elhadath.github.io"
SRC  = "https://script.google.com/macros/s/AKfycbzDrf9wMDYPW11gefCJ3FyQJrMbx150ICl6wmBQWT-FI9SjbMu7Ehw2wdVDGmteGDo/exec"
SRC  = "https://script.google.com/macros/s/AKfycbzDrf9wMDYPW11ugeCJ3FyQJrMbx150ICl6wmBQWT-FI9SjbMu7Ehw2wdVDGmteGDo/exec?page=json"
TOOLS = os.path.dirname(os.path.abspath(__file__))
OUT  = os.path.dirname(TOOLS)
CATS_EN = {"مصر":"misr","العالم":"alam","رياضة":"riyada","فن":"fan","اقتصاد":"ektesad","منوعات":"manawaat"}

def esc(s): return html.escape(str(s or ""), quote=True)

def _dims(fp):
    """أبعاد الصورة من الهيدر (JPEG/PNG/GIF/WEBP) من غير أي مكتبة خارجية."""
    try:
        with open(fp, "rb") as f:
            head = f.read(2)
            if head == b"\xff\xd8":
                f.seek(2)
                while True:
                    m = f.read(1)
                    while m and m != b"\xff":
                        m = f.read(1)
                    while m == b"\xff":
                        m = f.read(1)
                    if not m:
                        return None
                    mk = m[0]
                    if mk in (0xd8, 0xd9) or 0xd0 <= mk <= 0xd7 or mk == 0x01:
                        continue
                    ln = int.from_bytes(f.read(2), "big")
                    if mk in (0xc0,0xc1,0xc2,0xc3,0xc5,0xc6,0xc7,0xc9,0xca,0xcb,0xcd,0xce,0xcf):
                        d = f.read(5)
                        return (int.from_bytes(d[3:5], "big"), int.from_bytes(d[1:3], "big"))
                    if ln < 2:
                        return None
                    f.seek(ln - 2, 1)
            f.seek(0)
            h = f.read(32)
            if h[:8] == b"\x89PNG\r\n\x1a\n":
                return (int.from_bytes(h[16:20], "big"), int.from_bytes(h[20:24], "big"))
            if h[:6] in (b"GIF87a", b"GIF89a"):
                return (int.from_bytes(h[6:8], "little"), int.from_bytes(h[8:10], "little"))
            if h[:4] == b"RIFF" and h[8:12] == b"WEBP":
                if h[12:16] == b"VP8X":
                    return (1 + int.from_bytes(h[24:27], "little"), 1 + int.from_bytes(h[27:30], "little"))
                if h[12:16] == b"VP8 ":
                    return (int.from_bytes(h[26:28], "little") & 0x3fff, int.from_bytes(h[28:30], "little") & 0x3fff)
                if h[12:16] == b"VP8L":
                    b = int.from_bytes(h[21:25], "little")
                    return ((b & 0x3fff) + 1, ((b >> 14) & 0x3fff) + 1)
    except Exception:
        return None
    return None


def _local_img(url):
    """مسار الملف المحلي لصورة على الموقع نفسه، أو None لو الصورة خارجية."""
    if not url.startswith(BASE + "/"):
        return None
    rel = url[len(BASE) + 1:]
    rel = urllib.parse.unquote(rel)
    for root in (TOOLS, OUT):
        fp = os.path.join(root, rel)
        if os.path.isfile(fp):
            return fp
    return None


def pwa_js(BASE, data):
    site = esc(data["site"])
    return """<script>
(function(){
  if('serviceWorker' in navigator){
    window.addEventListener('load',function(){navigator.serviceWorker.register('%s/sw.js',{scope:'/'}).catch(function(){});});
  }
  var KEY='kashk-install-bar';
  function dismissed(){try{return localStorage.getItem(KEY)==='1'}catch(e){return false}}
  function mark(){try{localStorage.setItem(KEY,'1')}catch(e){}}
  var standalone=window.matchMedia('(display-mode: standalone)').matches||navigator.standalone===true;
  if(dismissed()||standalone)return;
  var deferred=null;
  var ios=/iPad|iPhone|iPod/.test(navigator.userAgent);
  var d=document.createElement('div');
  d.id='kashk-install';d.setAttribute('dir','rtl');d.setAttribute('role','region');d.setAttribute('aria-label','تثبيت التطبيق');
  d.style.cssText='position:fixed;inset-inline:12px;bottom:12px;z-index:9999;background:#0f1115;color:#fff;border:1px solid #c8102e;border-radius:14px;padding:12px 14px;font-family:Cairo,Tahoma,Arial,sans-serif;font-size:14px;box-shadow:0 8px 24px rgba(0,0,0,.3);display:flex;gap:10px;align-items:center;flex-wrap:wrap';
  var txt=document.createElement('div');
  txt.style.cssText='flex:1;min-width:170px;line-height:1.6';
  txt.innerHTML='<strong style="color:#fff">تطبيق %s</strong><br><span style="color:#9ca3af;font-size:12.5px">افتح الموقع من شاشتك الرئيسية في أي وقت</span>';
  d.appendChild(txt);
  var b=document.createElement('button');
  b.type='button';b.textContent='تثبيت';
  b.style.cssText='border:0;background:#c8102e;color:#fff;border-radius:999px;padding:9px 18px;font-family:inherit;font-weight:700;font-size:14px;cursor:pointer';
  d.appendChild(b);
  var x=document.createElement('button');
  x.type='button';x.textContent='مش دلوقتي';x.setAttribute('aria-label','إغلاق شريط التثبيت');
  x.style.cssText='border:0;background:transparent;color:#9ca3af;font-family:inherit;font-size:13px;cursor:pointer;padding:6px';
  d.appendChild(x);
  function close(){mark();if(d.parentNode)d.parentNode.removeChild(d);}
  function instructions(){
    var msg = ios
      ? 'في سفاري: اضغط زر المشاركة ⤴ ثم «إضافة إلى الشاشة الرئيسية».'
      : 'من قائمة المتصفح (⋮) اختار «تثبيت التطبيق» أو «إضافة إلى الشاشة الرئيسية».';
    txt.innerHTML='<strong style="color:#fff">إزاي تضيف التطبيق؟</strong><br><span style="color:#d1d5db;font-size:13px">'+msg+'</span>';
    b.textContent='تمام';b.onclick=close;
  }
  b.onclick=function(){
    if(deferred){var p=deferred;deferred=null;p.prompt();if(p.userChoice&&p.userChoice.then){p.userChoice.then(function(r){if(r&&r.outcome==='accepted'){mark();close();}});}return;}
    instructions();
  };
  x.onclick=close;
  window.addEventListener('beforeinstallprompt',function(e){e.preventDefault();deferred=e;});
  window.addEventListener('appinstalled',close);
  function mount(){if(!document.body.contains(d))document.body.appendChild(d);}
  if(document.readyState==='loading'){document.addEventListener('DOMContentLoaded',mount);}else{mount();}
})();
</script>""" % (BASE, site)

def load():
    if len(sys.argv) > 1 and sys.argv[1] == "--local":
        return json.load(open(os.path.join(TOOLS, "posts.sample.json"), encoding="utf-8"))
    with urllib.request.urlopen(SRC, timeout=60) as r:
        return json.loads(r.read().decode("utf-8"))

def cat_slug(c):
    if c in CATS_EN: return CATS_EN[c]
    out = "".join(ch if ch.isalnum() else "-" for ch in (c or "")).strip("-")
    while "--" in out: out = out.replace("--", "-")
    return out or "news"

def page(title, desc, canonical, body, data, robots="index,follow", og_type="website", image="", jsonld="", rel="", image_alt=""):
    cats = data["cats"]
    nav = '<a href="%s/">الرئيسية</a>' % BASE
    for c in cats:
        nav += '<a href="%s/cat/%s.html">%s</a>' % (BASE, cat_slug(c), esc(c))
    nav += '<a href="%s/latest.html">آخر الأخبار</a>' % BASE
    nav = "".join('<a class="navlink" href="%s">%s</a>' % (h.split('href="',1)[1].split('"',1)[0], h.split('>',1)[1].rsplit('<',1)[0]) for h in [nav]) if False else ""
    nav = ""
    nav += '<a class="navlink" href="%s/">الرئيسية</a>' % BASE
    for c in cats:
        nav += '<a class="navlink" href="%s/cat/%s.html">%s</a>' % (BASE, cat_slug(c), esc(c))
    nav += '<a class="navlink" href="%s/latest.html">آخر الأخبار</a>' % BASE
    nav += '<a class="navlink" href="%s/tv.html">كشك TV</a>' % BASE

    banner = ('<div class="demo">نسخة تجريبية: الأخبار اللي على الموقع دي أمثلة للعرض بس. '
              'امسح صفوفها من الشيت وحط أخبارك الحقيقية، والباكس ده هيختفي لوحده.</div>') if data.get("demo") else ""
    GA_ID = "G-YFYJB1K3Y7"
    ga = ('<script async src="https://www.googletagmanager.com/gtag/js?id=%s"></script>\n'
          '<script>window.dataLayer = window.dataLayer || [];'
          'function gtag(){dataLayer.push(arguments);}'
          "gtag('js', new Date());gtag('config', '%s');</script>\n") % (GA_ID, GA_ID)
    verify = '<meta name="google-site-verification" content="%s" />' % data.get("verify","") if data.get("verify") else ""
    ld = '<script type="application/ld+json">%s</script>' % jsonld if jsonld else ""
    CARD = BASE + "/assets/img/card-1200x630.png"
    if not image:
        image = CARD
    if not image_alt:
        image_alt = data["site"] + " — " + data["tagline"]
    # صورة المشاركة: لازم تكون موجودة فعلًا على الموقع، وإلا نرجع لكارت الموقع
    iw = ih = 0
    if image.startswith(BASE + "/"):
        fp = _local_img(image)
        dims = _dims(fp) if fp else None
        if dims:
            iw, ih = dims
        else:
            image = CARD
    if image == CARD:
        iw, ih = 1200, 630
    img = ('<meta property="og:image" content="%s" />\n'
           '<meta property="og:image:secure_url" content="%s" />\n'
           '<meta property="og:image:alt" content="%s" />\n'
           '<meta name="twitter:image" content="%s" />\n'
           '<meta name="twitter:image:alt" content="%s" />\n'
           '<meta name="twitter:title" content="%s" />\n'
           '<meta name="twitter:description" content="%s" />') % (
        esc(image), esc(image), esc(image_alt), esc(image), esc(image_alt), esc(title), esc(desc))
    if iw and ih:
        img += '\n<meta property="og:image:width" content="%d" />\n<meta property="og:image:height" content="%d" />' % (iw, ih)
    pwa = pwa_js(BASE, data)

    return f"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}" />
<meta name="robots" content="{robots}" />
<link rel="canonical" href="{esc(canonical)}" />
<link rel="icon" type="image/png" sizes="32x32" href="{BASE}/assets/img/icon-32.png" />
<link rel="icon" type="image/png" sizes="192x192" href="{BASE}/assets/img/icon-192.png" />
<link rel="icon" type="image/png" sizes="512x512" href="{BASE}/assets/img/icon-512.png" />
<link rel="apple-touch-icon" sizes="180x180" href="{BASE}/assets/img/apple-touch-icon.png" />
<link rel="manifest" href="{BASE}/site.webmanifest" />
<meta name="apple-mobile-web-app-capable" content="yes" />
<meta name="mobile-web-app-capable" content="yes" />
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent" />
<meta name="apple-mobile-web-app-title" content="{esc(data['site'])}" />
<meta property="og:site_name" content="{esc(data['site'])}" />
<meta property="og:locale" content="ar_AR" />
<meta property="og:type" content="{og_type}" />
<meta property="og:title" content="{esc(title)}" />
<meta property="og:description" content="{esc(desc)}" />
<meta property="og:url" content="{esc(canonical)}" />
{img}
<meta name="twitter:card" content="summary_large_image" />
<meta name="theme-color" content="#c8102e" />
{verify}
{ga}
{ld}
<link rel="preconnect" href="https://fonts.googleapis.com" /><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;800&display=swap" rel="stylesheet" />
<link rel="stylesheet" href="{rel}assets/style.css" />
</head>
<body>
<header class="hdr"><div class="wrap hdrin">
<a class="brand" href="{BASE}/"><img class="blogo" src="{BASE}/assets/img/icon-192.png" alt="شعار {esc(data['site'])}" width="34" height="34" />{esc(data['site'])}<span class="brand-en">{esc(data['siteEn'])}</span></a>
<div class="tag">{esc(data['tagline'])}</div>
<form class="sform" action="{BASE}/search.html" method="get">
<input type="search" name="q" placeholder="دوّر على خبر…" aria-label="بحث" />
<button type="submit" aria-label="ابحث">بحث</button>
</form>
</div></header>
<nav class="nav"><div class="wrap navin">{nav}</div></nav>
<main class="wrap">{banner}{body}</main>
<footer class="ftr"><div class="wrap">
<div class="fbrand">{esc(data['site'])} <span class="fbrand-en">{esc(data['siteEn'])}</span></div>
<p>{esc(data['tagline'])}</p>
<p class="small"><a href="{BASE}/about.html">عن الموقع</a> · <a href="{BASE}/latest.html">آخر الأخبار</a> · <a href="{BASE}/sitemap.xml">خريطة الموقع</a> · <a href="{BASE}/credits.html">مصادر الصور</a></p>
<p class="small muted">© {datetime.date.today().year} {esc(data['site'])}</p>
</div></footer>
{pwa}
</body></html>"""

def card(p):
    return ('<a class="card" href="%s/news/%s.html">%s<div class="cbody">%s%s<h3>%s</h3>'
            '<div class="meta">%s</div></div></a>') % (
        BASE, p["slug"],
        ('<img src="%s" alt="%s" loading="lazy" />' % (esc(p["img"]), esc(p["title"]))) if p["img"] else "",
        ('<span class="chip">%s</span>' % esc(p["cat"])) if p["cat"] else "",
        ' <span class="chip gray">تجريبي</span>' if p["isDemo"] else "",
        esc(p["title"]),
        ('<span>%s</span>' % esc(p["dateText"])) if p["dateText"] else "")

def item(p):
    return ('<a class="item" href="%s/news/%s.html">%s<div class="itxt">%s%s<h3>%s</h3>'
            '<div class="meta">%s</div></div></a>') % (
        BASE, p["slug"],
        ('<div class="thumb"><img src="%s" alt="%s" loading="lazy" /></div>' % (esc(p["img"]), esc(p["title"]))) if p["img"] else "",
        ('<span class="chip">%s</span>' % esc(p["cat"])) if p["cat"] else "",
        ' <span class="chip gray">تجريبي</span>' if p["isDemo"] else "",
        esc(p["title"]),
        ('<span>%s</span>' % esc(p["dateText"])) if p["dateText"] else "")

def fetch_tv():
    url = "https://www.youtube.com/feeds/videos.xml?channel_id=UCuub_60f_MthQ7FaccdmeTA"
    try:
        with urllib.request.urlopen(url, timeout=25) as r:
            x = r.read().decode("utf-8", "replace")
        ids = re.findall(r"<yt:videoId>([^<]+)</yt:videoId>", x)
        titles = re.findall(r"<media:title>([^<]*)</media:title>", x)
        if not titles:
            titles = re.findall(r"<title>([^<]*)</title>", x)[1:]
        vids = [(i, titles[n] if n < len(titles) else "الجانب المظلم") for n, i in enumerate(ids)]
        if vids:
            return vids
    except Exception:
        pass
    try:
        fb = json.load(open(os.path.join(TOOLS, "tv_fallback.json"), encoding="utf-8"))
        return [(v["id"], v.get("title") or "الجانب المظلم") for v in fb]
    except Exception:
        return []

def build():
    data = load()
    posts = data["posts"]
    data["demo"] = any(p["isDemo"] for p in posts)
    for _p in posts:
        if not _p.get("img"):
            _p["img"] = "%s/assets/img/%s.svg" % (BASE, cat_slug(_p.get("cat") or ""))
    data["verify"] = os.environ.get("GSV", "")

    os.makedirs(OUT, exist_ok=True)
    for sub in ("news", "cat", "assets"):
        if os.path.isdir(OUT + "/" + sub): shutil.rmtree(OUT + "/" + sub)
    keep = {"README.md"}
    for f in os.listdir(OUT):
        if f in keep or f.startswith(".") or f == "_tools":
            continue
        if f.endswith((".html", ".xml", ".txt", ".json")) and os.path.isfile(OUT + "/" + f):
            os.remove(OUT + "/" + f)
    os.makedirs(OUT + "/news", exist_ok=True)
    os.makedirs(OUT + "/cat", exist_ok=True)
    os.makedirs(OUT + "/assets", exist_ok=True)
    shutil.copy(os.path.join(TOOLS, "style.css"), OUT + "/assets/style.css")
    imgdir = os.path.join(TOOLS, "img")
    if os.path.isdir(imgdir):
        os.makedirs(OUT + "/assets/img", exist_ok=True)
        for f in os.listdir(imgdir):
            src = os.path.join(imgdir, f)
            if os.path.isfile(src):
                shutil.copy(src, OUT + "/assets/img/" + f)
        news = os.path.join(imgdir, "news")
        if os.path.isdir(news):
            os.makedirs(OUT + "/assets/img/news", exist_ok=True)
            for f in os.listdir(news):
                shutil.copy(os.path.join(news, f), OUT + "/assets/img/news/" + f)

    site_ld = json.dumps({"@context":"https://schema.org","@type":"WebSite","name":data["site"],
        "alternateName":data["siteEn"],"url":BASE+"/","inLanguage":"ar",
        "publisher":{"@type":"Organization","name":data["site"],"alternateName":data["siteEn"],
        "logo":{"@type":"ImageObject","url":BASE+"/assets/img/icon-512.png","width":512,"height":512},
        "founder":{"@type":"Person","name":data["owner"]}}}, ensure_ascii=False)

    # ---- الرئيسية
    if posts:
        hero = posts[0]
        body = ('<a class="hero" href="%s/news/%s.html">%s<div class="hbody">%s%s<h1>%s</h1><p>%s</p>'
                '<div class="meta">%s</div></div></a>') % (
            BASE, hero["slug"],
            ('<img src="%s" alt="%s" />' % (esc(hero["img"]), esc(hero["title"]))) if hero["img"] else "",
            ('<span class="chip">%s</span>' % esc(hero["cat"])) if hero["cat"] else "",
            ' <span class="chip gray">تجريبي</span>' if hero["isDemo"] else "",
            esc(hero["title"]), esc(hero["excerpt"]),
            ('<span>%s</span>' % esc(hero["dateText"])) if hero["dateText"] else "")
        latest = posts[1:9]
        if latest:
            body += '<h2 class="sec">آخر الأخبار</h2><div class="list">' + "".join(item(p) for p in latest) + "</div>"
        for c in data["cats"]:
            arr = [p for p in posts if p["cat"] == c]
            if not arr: continue
            body += ('<details class="acc"><summary>%s<span class="cnt">%d خبر</span></summary>'
                     '<div class="accin"><div class="grid">%s</div>'
                     '<a class="alllink" href="%s/cat/%s.html">كل أخبار %s ←</a></div></details>') % (
                esc(c), len(arr), "".join(card(p) for p in arr[:4]), BASE, cat_slug(c), esc(c))
        home = page(data["site"] + " — " + data["tagline"], data["tagline"] + " — " + data["siteEn"] + " (" + data["site"] + ")",
                    BASE + "/", body, data, image_alt="شعار " + data["site"] + " — " + data["tagline"], jsonld=site_ld, rel="")
    else:
        home = page(data["site"], data["tagline"], BASE + "/",
                    '<div class="empty">لسه مفيش أخبار منشورة.</div>', data, jsonld=site_ld)
    open(OUT + "/index.html", "w", encoding="utf-8").write(home)

    # ---- آخر الأخبار
    body = '<h2 class="sec">آخر الأخبار</h2><div class="grid">' + "".join(card(p) for p in posts) + "</div>"
    open(OUT + "/latest.html", "w", encoding="utf-8").write(
        page("آخر الأخبار — " + data["site"], "كل آخر أخبار " + data["site"] + " — " + data["siteEn"],
             BASE + "/latest.html", body, data, rel=""))

    # ---- صفحة كل خبر
    for i, p in enumerate(posts):
        def _para(t):
            s = esc(t.strip())
            return re.sub(r'\[([^\]]{1,120})\]\((https?://[^)\s]{4,2000})\)',
                          lambda m: '<a href="%s">%s</a>' % (m.group(2), m.group(1)), s)
        paras = "".join('<p>%s</p>' % _para(t) for t in p["body"].split("\n") if t.strip()) or '<p>%s</p>' % esc(p["excerpt"])
        src = ""
        if p["source"]:
            if p["source"].startswith("http"):
                src = '<div class="srcbox">المصدر: <a href="%s" rel="nofollow noopener" target="_blank">%s</a></div>' % (esc(p["source"]), esc(p["source"]))
            else:
                src = '<div class="srcbox">المصدر: %s</div>' % esc(p["source"])
        rel_posts = [q for q in posts if q["cat"] == p["cat"] and q["slug"] != p["slug"]][:3]
        for q in posts:
            if len(rel_posts) >= 3: break
            if q["slug"] != p["slug"] and q not in rel_posts: rel_posts.append(q)
        relhtml = ""
        if rel_posts:
            relhtml = '<div class="rel"><h2 class="sec">أخبار ذات صلة</h2><div class="grid">' + "".join(card(q) for q in rel_posts) + "</div></div>"
        ld = {"@context":"https://schema.org","@type":"NewsArticle","headline":p["title"],
              "description":p["excerpt"],"inLanguage":"ar","mainEntityOfPage":"%s/news/%s.html" % (BASE, p["slug"]),
              "author":{"@type":"Person","name":data["owner"]},
              "publisher":{"@type":"Organization","name":data["site"],"alternateName":data["siteEn"],
                           "logo":{"@type":"ImageObject","url":BASE+"/assets/img/icon-512.png","width":512,"height":512},
                           "founder":{"@type":"Person","name":data["owner"]}}}
        if p["img"]: ld["image"] = [p["img"]]
        if p["iso"]: ld["datePublished"] = p["iso"]
        body = ('<div class="crumb"><a href="%s/">الرئيسية</a> / <a href="%s/cat/%s.html">%s</a></div>'
                '<article class="post">%s%s<h1>%s</h1><div class="meta">%s</div>'
                '<p class="byline">بقلم وإشراف: <strong>سعد أسامة</strong></p>%s'
                '<div class="body">%s</div>%s</article>%s') % (
            BASE, BASE, cat_slug(p["cat"]), esc(p["cat"]),
            ('<span class="chip">%s</span>' % esc(p["cat"])) if p["cat"] else "",
            ' <span class="chip gray">تجريبي</span>' if p["isDemo"] else "",
            esc(p["title"]),
            ('<span>%s</span>' % esc(p["dateText"])) if p["dateText"] else "",
            ('<img class="postimg" src="%s" alt="%s" />' % (esc(p["img"]), esc(p["title"]))) if p["img"] else "",
            paras, src, relhtml)
        open(OUT + "/news/%s.html" % p["slug"], "w", encoding="utf-8").write(
            page(p["title"] + " — " + data["site"] + " | " + data["siteEn"],
                 p["excerpt"] + " — " + data["siteEn"] + " (" + data["site"] + ")",
                 "%s/news/%s.html" % (BASE, p["slug"]), body, data,
                 robots="noindex,follow" if p["isDemo"] else "index,follow",
                 og_type="article", image=(p["img"] if not p["img"].lower().endswith(".svg") else ""), image_alt=p["title"], jsonld=json.dumps(ld, ensure_ascii=False), rel="../"))

    # ---- تحويلات الروابط القديمة (بعد تعديل عنوان خبر جوهريًا)
    rmap = os.path.join(os.path.dirname(os.path.abspath(__file__)), "redirects.json")
    if os.path.exists(rmap):
        try:
            R = json.load(open(rmap, encoding="utf-8"))
        except Exception:
            R = {}
        cur = set(p["slug"] for p in posts)
        byslug = {p["slug"]: p for p in posts}
        for old, new in R.items():
            if old in cur or new not in cur:
                continue
            np_ = byslug.get(new, {})
            nimg = np_.get("img") or ""
            if nimg.lower().endswith(".svg") or (nimg.startswith(BASE + "/") and not _local_img(nimg)):
                nimg = ""
            if not nimg:
                nimg = BASE + "/assets/img/card-1200x630.png"
            ntitle = np_.get("title") or data["site"]
            ndesc = np_.get("excerpt") or data["tagline"]
            html_ = ('<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8">'
                     '<title>%s — كشك الحدث</title>'
                     '<meta property="og:type" content="article">'
                     '<meta property="og:site_name" content="كشك الحدث">'
                     '<meta property="og:locale" content="ar_AR">'
                     '<meta property="og:title" content="%s">'
                     '<meta property="og:description" content="%s">'
                     '<meta property="og:url" content="%s/news/%s.html">'
                     '<meta property="og:image" content="%s">'
                     '<meta name="twitter:card" content="summary_large_image">'
                     '<meta name="twitter:image" content="%s">'
                     '<link rel="canonical" href="%s/news/%s.html">'
                     '<meta http-equiv="refresh" content="0;url=%s/news/%s.html">'
                     '<script>location.replace("%s/news/%s.html");</script></head>'
                     '<body><p>الخبر اتنقل إلى <a href="%s/news/%s.html">هنا</a>.</p></body></html>') % (
                     esc(ntitle), esc(ntitle), esc(ndesc), BASE, new, esc(nimg), esc(nimg),
                     BASE, new, BASE, new, BASE, new, BASE, new)
            open(OUT + "/news/%s.html" % old, "w", encoding="utf-8").write(html_)

    # ---- صفحات الأقسام
    for c in data["cats"]:
        arr = [p for p in posts if p["cat"] == c]
        body = '<div class="crumb"><a href="%s/">الرئيسية</a> / %s</div><h2 class="sec">%s</h2>' % (BASE, esc(c), esc(c))
        body += '<div class="grid">' + "".join(card(p) for p in arr) + "</div>" if arr else '<div class="empty">مفيش أخبار في القسم ده لسه.</div>'
        open(OUT + "/cat/%s.html" % cat_slug(c), "w", encoding="utf-8").write(
            page(c + " — " + data["site"] + " | " + data["siteEn"],
                 "أخبار " + c + " من " + data["site"] + " — " + data["siteEn"],
                 "%s/cat/%s.html" % (BASE, cat_slug(c)), body, data, rel="../"))

    # ---- عن الموقع
    body = ('<div class="crumb"><a href="%s/">الرئيسية</a> / عن الموقع</div><h2 class="sec">عن %s</h2>'
            '<div class="body"><p>%s (%s) موقع أخبار عامة: %s.</p>'
            '<p>الموقع مملوك ومُدار بواسطة <strong>%s</strong>، وكل الأخبار بتتنشر من لوحة تحكم بسيطة على شيت جوجل.</p>'
            '<p>كل خبر بنذكر مصدره، والأخبار بتتكتب بكلامنا مش منقولة من مواقع تانية.</p></div>') % (
        BASE, esc(data["site"]), esc(data["site"]), esc(data["siteEn"]), esc(data["tagline"]), esc(data["owner"]))
    open(OUT + "/about.html", "w", encoding="utf-8").write(
        page("عن الموقع — " + data["site"] + " | " + data["siteEn"], "عن موقع " + data["site"] + " — " + data["siteEn"],
             BASE + "/about.html", body, data, rel=""))

    # ---- صفحة النشر
    api_url = "https://script.google.com/macros/s/AKfycbzfSqJyZNVRbSP1ixHA20IqRjmHyMG-ztq3Gm5E6bCsql3aKFmvgAC9K66BEuhqjsi7/exec"
    cat_opts = "".join('<option value="%s">%s</option>' % (esc(c), esc(c)) for c in data["cats"])
    pub_body = """<div class="crumb"><a href="__BASE__/">الرئيسية</a> / نشر خبر</div>
<h2 class="sec">نشر خبر جديد</h2>
<div class="body">
<form id="pf" class="pform" autocomplete="off">
  <label>كلمة السر<input type="password" id="pw" required placeholder="كلمة سر النشر" /></label>
  <label>عنوان الخبر<input type="text" id="tt" required maxlength="140" placeholder="عنوان الخبر زي ما هيظهر" /></label>
  <label>القسم<select id="sc">__CATS__</select></label>
  <label>نص الخبر<textarea id="tx" rows="7" required placeholder="اكتب الخبر هنا…"></textarea></label>
  <label>صورة الخبر<input type="file" id="ph" accept="image/*" /></label>
  <label class="chk"><input type="checkbox" id="rm" /> افتكر كلمة السر على الجهاز ده</label>
  <button type="submit" id="go">انشر</button>
  <div id="msg" class="pmsg" role="status"></div>
</form>
</div>
<script>
(function(){
  var API="__API__";
  var $=function(i){return document.getElementById(i)};
  var pw=$('pw'),tt=$('tt'),sc=$('sc'),tx=$('tx'),ph=$('ph'),rm=$('rm'),go=$('go'),msg=$('msg');
  try{var s=localStorage.getItem('kashk-pub-pw'); if(s){pw.value=s; rm.checked=true;}}catch(e){}
  function say(t,cls){msg.textContent=t; msg.className='pmsg '+(cls||'');}
  function shrink(file){
    return new Promise(function(res,rej){
      var img=new Image(), url=URL.createObjectURL(file);
      img.onload=function(){
        var m=1400, w=img.width, h=img.height;
        if(w>m||h>m){var k=Math.min(m/w,m/h); w=Math.round(w*k); h=Math.round(h*k);}
        var c=document.createElement('canvas'); c.width=w; c.height=h;
        c.getContext('2d').drawImage(img,0,0,w,h);
        URL.revokeObjectURL(url);
        var d=c.toDataURL('image/jpeg',0.82);
        res(d.split(',')[1]||'');
      };
      img.onerror=function(){URL.revokeObjectURL(url); rej(new Error('image'));};
      img.src=url;
    });
  }
  document.getElementById('pf').addEventListener('submit',function(ev){
    ev.preventDefault();
    if(!pw.value){say('اكتب كلمة السر الأول','bad');return;}
    if(!tt.value.trim()||!tx.value.trim()){say('العنوان والنص مطلوبين','bad');return;}
    go.disabled=true; say('جاري النشر…','');
    var job = ph.files && ph.files[0] ? shrink(ph.files[0]).catch(function(){return '';}) : Promise.resolve('');
    job.then(function(b64){
      var payload={action:'append',key:pw.value,title:tt.value.trim(),section:sc.value,text:tx.value.trim(),source:'صفحة النشر',status:'منشور'};
      if(b64){payload.imageBase64=b64; payload.imageName='kashk-'+Date.now()+'.jpg';}
      return fetch(API,{method:'POST',headers:{'Content-Type':'text/plain;charset=utf-8'},body:JSON.stringify(payload)});
    }).then(function(r){return r.json();}).then(function(d){
      go.disabled=false;
      if(!d||!d.ok){say(d&&d.error==='unauthorized'?'كلمة السر غلط':'حصلت مشكلة، جرّب تاني','bad');return;}
      if(d.skipped){say('الخبر ده موجود بالفعل على الموقع','bad');return;}
      try{if(rm.checked)localStorage.setItem('kashk-pub-pw',pw.value);else localStorage.removeItem('kashk-pub-pw');}catch(e){}
      tt.value='';tx.value='';ph.value='';
      if(d.link){
        msg.className='pmsg ok';
        msg.innerHTML='تم النشر ✅<br><a href="'+d.link+'">افتح الخبر على الموقع</a><br><span class="small">لو الرابط لسه مش شغال، جرّبه بعد دقيقتين — الموقع بيتبني كل ربع ساعة.</span>';
      }else{
        msg.className='pmsg ok';
        msg.innerHTML='تم الاستلام ✅<br><a href="__BASE__/">الموقع</a> — الخبر هيظهر خلال ربع ساعة بعد بناء الموقع.';
      }
    }).catch(function(){go.disabled=false; say('مشكلة في الاتصال، جرّب تاني','bad');});
  });
})();
</script>"""
    pub_body = pub_body.replace("__BASE__", BASE).replace("__API__", api_url).replace("__CATS__", cat_opts)
    css_extra = ('<style>.pform{display:flex;flex-direction:column;gap:14px;max-width:640px}'
                 '.pform label{display:flex;flex-direction:column;gap:6px;font-weight:600;font-size:14px}'
                 '.pform input,.pform select,.pform textarea{font-family:inherit;font-size:16px;padding:11px 12px;'
                 'border:1px solid #d8dbe0;border-radius:10px;background:#fff;color:#111}'
                 '.pform .chk{flex-direction:row;align-items:center;gap:8px;font-weight:400}'
                 '.pform .chk input{width:18px;height:18px}'
                 '.pform button{background:#c8102e;color:#fff;border:0;border-radius:999px;padding:13px 20px;'
                 'font-family:inherit;font-weight:700;font-size:16px;cursor:pointer}'
                 '.pform button:disabled{opacity:.6}'
                 '.pmsg{margin-top:6px;font-size:15px;line-height:1.8}'
                 '.pmsg.ok{color:#0a7c3f}.pmsg.bad{color:#c8102e}</style>')
    open(OUT + "/publish.html", "w", encoding="utf-8").write(
        page("نشر خبر — " + data["site"], "صفحة نشر الأخبار في " + data["site"],
             BASE + "/publish.html", pub_body + css_extra, data, rel="", robots="noindex,nofollow"))

    # ---- مصادر الصور
    labels = {
        "oil.jpg": "صورة نفط", "monorail.jpg": "قطار أحادي الخط (مونوريل)",
        "ukraine.jpg": "علم أوكرانيا", "unifil.jpg": "قوات اليونيفيل",
        "league.jpg": "شعار الدوري المصري الممتاز", "covid.jpg": "رسم لفيروس كورونا",
        "egyptcup.jpg": "مباراة كرة قدم", "arts.jpg": "كلاكيت سينما مصري",
        "f35.jpg": "طائرة إف-35", "usd.jpg": "أوراق دولار أمريكي",
        "nye.jpg": "ألعاب نارية ليلة رأس السنة", "silver.jpg": "بلورة فضة",
        "cabinet.jpg": "شعار مصر", "egx.jpg": "مقر البورصة المصرية",
        "football.jpg": "كرة قدم في ملعب", "fog.jpg": "صباح شبورة",
        "concerts.jpg": "حفل موسيقي", "market.jpg": "سوبر ماركت",
        "aswan.jpg": "كورنيش النيل بأسوان", "alexandria.jpg": "كورنيش الإسكندرية",
        "gulf.jpg": "أفق دبي", "dash.jpg": "أحمد داش في مهرجان الجونة السينمائي",
        "stage.jpg": "مسرح حفل موسيقي", "asala.jpg": "الفنانة أصالة",
        "propertytax.jpg": "مدينة سكنية من الجو (مدينتي)", "currencies.jpg": "أوراق دولار أمريكي",
        "gold.jpg": "سبيكة ذهب",
    }
    keymap = {
        "oil.jpg": "oil", "monorail.jpg": "monorail", "ukraine.jpg": "ukraine", "unifil.jpg": "unifil",
        "league.jpg": "league", "covid.jpg": "covid", "egyptcup.jpg": "egyptcup", "arts.jpg": "arts",
        "f35.jpg": "f35", "usd.jpg": "usd", "nye.jpg": "nye", "silver.jpg": "silver",
        "cabinet.jpg": "cabinet", "egx.jpg": "egx", "football.jpg": "football", "fog.jpg": "fog",
        "concerts.jpg": "concerts", "market.jpg": "market", "aswan.jpg": "aswan",
        "alexandria.jpg": "alexandria", "gulf.jpg": "gulf", "dash.jpg": "dash", "stage.jpg": "stage",
        "asala.jpg": "asala", "propertytax.jpg": "propertytax", "currencies.jpg": "currencies",
        "gold.jpg": "gold_new",
    }
    try:
        _cr = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "img", "news", "CREDITS.json"), encoding="utf-8"))
    except Exception:
        _cr = {}
    rows = []
    for fname in sorted(labels):
        c = _cr.get(keymap.get(fname, ""), {})
        rows.append('<tr><td><img src="%s/assets/img/news/%s" alt="%s" loading="lazy" /></td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (
            BASE, fname, esc(labels[fname]), esc(labels[fname]), esc(c.get("author") or "—"), esc(c.get("lic") or "—"),
            ('<a href="%s" rel="nofollow noopener" target="_blank">الملف</a>' % esc(c["page"])) if c.get("page") else "—"))
    body = ('<div class="crumb"><a href="%s/">الرئيسية</a> / مصادر الصور</div>'
            '<h2 class="sec">مصادر الصور</h2>'
            '<div class="body"><p>كل صور الموقع حرة الترخيص، أغلبها من ويكيميديا كومنز، ومحمّلة على سيرفر الموقع نفسه. الجدول ده فيه كل صورة مع وصفها واسم المصوّر والترخيص ورابط الملف الأصلي.</p>'
            '<div style="overflow-x:auto"><table class="credits"><thead><tr><th>الصورة</th><th>الوصف</th><th>المصوّر</th><th>الترخيص</th><th>الملف</th></tr></thead><tbody>%s</tbody></table></div>'
            '<p class="small muted">لو صاحب حقوق أي صورة عايز تعديل أو إزالة، يتواصل معانا ونستجيب فورًا.</p></div>') % (BASE, "".join(rows))
    open(OUT + "/credits.html", "w", encoding="utf-8").write(
        page("مصادر الصور — " + data["site"], "مصادر الصور وتراخيصها في موقع " + data["site"],
             BASE + "/credits.html", body, data, rel=""))

    # ---- البحث
    body = ('<div class="crumb"><a href="%s/">الرئيسية</a> / بحث</div><h2 class="sec">ابحث في الأخبار</h2>'
            '<form class="sform" style="justify-content:flex-start;margin:12px 0 18px" action="%s/search.html" method="get">'
            '<input id="q" type="search" name="q" placeholder="اكتب كلمة…" aria-label="بحث" />'
            '<button type="submit">ابحث</button></form><div id="out" class="list"></div>'
            '<script>'
            'var idx=[];fetch("%s/search-index.json").then(function(r){return r.json()}).then(function(d){idx=d;run();});'
            'function norm(s){return (s||"").toLowerCase().replace(/[أإآٱ]/g,"ا").replace(/ى/g,"ي").replace(/ة/g,"ه").replace(/\\s+/g," ");}'
            'function run(){var q=new URLSearchParams(location.search).get("q")||"";var out=document.getElementById("out");'
            'document.getElementById("q").value=q;var nq=norm(q.trim());'
            'if(!nq){out.innerHTML="";return;}'
            'var hits=idx.filter(function(p){return norm(p.t).indexOf(nq)>=0||norm(p.b).indexOf(nq)>=0||norm(p.c).indexOf(nq)>=0;});'
            'if(!hits.length){out.innerHTML=\'<div class="empty">مفيش نتايج عن «\'+q+\'».</div>\';return;}'
            'out.innerHTML=hits.map(function(p){return \'<a class="item" href="\'+p.u+\'"><div class="itxt"><span class="chip">\'+p.c+\'</span><h3>\'+p.t+\'</h3><div class="meta"><span>\'+p.d+\'</span></div></div></a>\';}).join("");}'
            '</script>') % (BASE, BASE, BASE)
    open(OUT + "/search.html", "w", encoding="utf-8").write(
        page("بحث — " + data["site"] + " | " + data["siteEn"], "ابحث في أخبار " + data["site"],
             BASE + "/search.html", body, data, robots="noindex,follow", rel=""))

    # ---- فهرس البحث
    idx = [{"t": p["title"], "b": p["body"][:400], "c": p["cat"], "d": p["dateText"],
            "u": "%s/news/%s.html" % (BASE, p["slug"])} for p in posts]
    open(OUT + "/search-index.json", "w", encoding="utf-8").write(json.dumps(idx, ensure_ascii=False))

    # ---- 404
    open(OUT + "/404.html", "w", encoding="utf-8").write(
        page("الصفحة مش موجودة — " + data["site"],
             "الصفحة اللي بتدور عليها مش موجودة", BASE + "/404.html",
             '<div class="empty">الصفحة دي مش موجودة.<br /><br /><a class="alllink" style="margin:0" href="%s/">← ارجع للرئيسية</a></div>' % BASE,
             data, robots="noindex,follow", rel=""))

    # ---- sitemap + robots
    today = datetime.date.today().isoformat()
    CARD = BASE + "/assets/img/card-1200x630.png"
    urls = [(BASE + "/", "1.0", "hourly", today, CARD, data["site"] + " — " + data["tagline"]),
            (BASE + "/latest.html", "0.9", "hourly", today, None, None),
            (BASE + "/about.html", "0.3", "monthly", today, None, None)]
    for c in data["cats"]:
        if any(p["cat"] == c for p in posts):
            urls.append(("%s/cat/%s.html" % (BASE, cat_slug(c)), "0.7", "daily", today, None, None))
    for p in posts:
        if p["isDemo"]: continue
        urls.append(("%s/news/%s.html" % (BASE, p["slug"]), "0.8", "daily", p["iso"] or today,
                     (p["img"] if not p["img"].lower().endswith(".svg") else None), p["title"]))
    sm = ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
          'xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n')
    for u, pri, freq, last, img, imgt in urls:
        sm += "  <url><loc>%s</loc><lastmod>%s</lastmod><changefreq>%s</changefreq><priority>%s</priority>" % (esc(u), last, freq, pri)
        if img:
            sm += "<image:image><image:loc>%s</image:loc><image:title>%s</image:title></image:image>" % (esc(img), esc(imgt))
        sm += "</url>\n"
    sm += "</urlset>\n"
    open(OUT + "/sitemap.xml", "w", encoding="utf-8").write(sm)
    open(OUT + "/robots.txt", "w", encoding="utf-8").write(
        "User-agent: *\nAllow: /\n\nSitemap: %s/sitemap.xml\n" % BASE)
    open(OUT + "/site.webmanifest", "w", encoding="utf-8").write(json.dumps({
        "id": "/",
        "name": data["site"], "short_name": data["site"], "lang": "ar", "dir": "rtl",
        "start_url": "/?src=pwa", "scope": "/", "display": "standalone", "orientation": "portrait-primary",
        "background_color": "#0f1115", "theme_color": "#c8102e",
        "description": data["tagline"],
        "categories": ["news", "magazines"],
        "icons": [{"src": "/assets/img/icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
                  {"src": "/assets/img/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
                  {"src": "/assets/img/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}],
        "shortcuts": [{"name": "آخر الأخبار", "short_name": "آخر الأخبار", "url": "/latest.html"}]},
        ensure_ascii=False))

    # ---- صفحة القناة /tv
    tv_videos = fetch_tv()
    ticker_items = "".join(
        '<a class="tk" href="%s/news/%s.html">%s</a><span class="tkdot">•</span>' % (BASE, q["slug"], esc(q["title"]))
        for q in posts[:14])
    side = "".join(
        '<a class="tvcard" href="%s/news/%s.html"><span class="tvthumb"><img src="%s" alt="%s" loading="lazy" /></span>'
        '<span class="tvtxt"><span class="chip">%s</span><strong>%s</strong></span></a>' % (
            BASE, q["slug"], esc(q["img"]), esc(q["title"]), esc(q["cat"]), esc(q["title"]))
        for q in posts[:6])
    vids_js = json.dumps([v[0] for v in tv_videos], ensure_ascii=False)
    tv_body = ('<div class="tvhead"><span class="livebadge"><span class="livedot"></span>مباشر</span>'
               '<h1 class="tvt">قناة كشك الحدث</h1>'
               '<span class="tvsub">الجانب المظلم — قصص رعب مصرية</span></div>'
               '<div class="tvwrap"><div class="tvmain">'
               '<div class="tvplayer" id="tvplayer"><div id="ytframe"></div>'
               '<div class="tvctl"><button id="unmute" type="button">تشغيل الصوت</button>'
               '<button id="nextv" type="button">التالي ⏭</button>'
               '<button id="fs" type="button">شاشة كاملة ⛶</button></div></div>'
               '<div class="tickerwrap"><span class="tkhead">آخر الأخبار</span>'
               '<div class="ticker"><div class="tkrun">%(ticker)s%(ticker)s</div></div></div>'
               '</div><aside class="tvside">%(side)s</aside></div>'
               '<script src="https://www.youtube.com/iframe_api"></script>'
               '<script>'
               'var TV=%(vids)s,cur=0,pl=null;'
               'function onYouTubeIframeAPIReady(){'
               'if(!TV.length){document.getElementById("ytframe").innerHTML="<p>مفيش فيديوهات متاحة دلوقتي.</p>";return;}'
               'pl=new YT.Player("ytframe",{videoId:TV[0],playerVars:{autoplay:1,mute:1,controls:1,rel:0,modestbranding:1,playsinline:1,loop:0},'
               'events:{onStateChange:function(e){if(e.data===0){cur=(cur+1)%%TV.length;pl.loadVideoById(TV[cur]);}}}});}'
               'document.getElementById("nextv").onclick=function(){if(pl&&pl.loadVideoById){cur=(cur+1)%%TV.length;pl.loadVideoById(TV[cur]);}};'
               'document.getElementById("unmute").onclick=function(){if(pl&&pl.unMute){pl.unMute();pl.setVolume(100);this.textContent="الصوت شغال";}};'
               'document.getElementById("fs").onclick=function(){var el=document.getElementById("tvplayer");'
               'if(document.fullscreenElement){document.exitFullscreen();}else if(el.requestFullscreen){el.requestFullscreen();}};'
               '</script>') % {"ticker": ticker_items, "side": side, "vids": vids_js}
    open(OUT + "/tv.html", "w", encoding="utf-8").write(
        page("قناة كشك الحدث — بث مستمر", "قناة كشك الحدث: فيديوهات الجانب المظلم بث مستمر مع آخر الأخبار",
             BASE + "/tv.html", tv_body, data, rel=""))

    # ---- صفحة أوفلاين
    offline_body = ('<div class="crumb"><a href="%s/">الرئيسية</a> / مفيش اتصال</div>'
                    '<h2 class="sec">مفيش اتصال بالإنترنت</h2>'
                    '<div class="body"><p>يبدو إن النت قطع. آخر الأخبار اللي فتحتها قبل كده محفوظة على جهازك وهتفتح عادي.</p>'
                    '<p>جرّب تحديث الصفحة لما الاتصال يرجع، أو ارجع للصفحة الرئيسية المحفوظة.</p>'
                    '<p><a class="alllink" style="margin:0" href="%s/">← الرئيسية</a></p></div>') % (BASE, BASE)
    open(OUT + "/offline.html", "w", encoding="utf-8").write(
        page("مفيش اتصال — " + data["site"], "مفيش اتصال بالإنترنت — " + data["site"],
             BASE + "/offline.html", offline_body, data, robots="noindex,follow", rel=""))

    # ---- service worker
    stamp = today.replace("-", "") + "-" + str(len(posts))
    precache = ["/", "/latest.html", "/offline.html", "/assets/style.css",
                "/assets/img/icon-192.png", "/assets/img/icon-512.png", "/assets/img/card-1200x630.png",
                "/site.webmanifest"]
    for p in posts[:15]:
        precache.append("/news/%s.html" % p["slug"])
        if p.get("img") and p["img"].startswith(BASE + "/"):
            precache.append(p["img"][len(BASE):])
    sw = """// service worker — كشك الحدث
const CACHE = 'kashk-%(stamp)s';
const PRECACHE = %(list)s;
self.addEventListener('install', function(e){
  e.waitUntil(caches.open(CACHE).then(function(c){
    return Promise.all(PRECACHE.map(function(u){
      return c.add(new Request(u, {cache:'reload'})).catch(function(){});
    }));
  }).then(function(){ return self.skipWaiting(); }));
});
self.addEventListener('activate', function(e){
  e.waitUntil(caches.keys().then(function(ks){
    return Promise.all(ks.filter(function(k){ return k!==CACHE; }).map(function(k){ return caches.delete(k); }));
  }).then(function(){ return self.clients.claim(); }));
});
self.addEventListener('fetch', function(e){
  var req = e.request;
  if (req.method !== 'GET') return;
  var url = new URL(req.url);
  if (url.origin !== location.origin) return;
  if (req.mode === 'navigate') {
    e.respondWith(fetch(req).then(function(r){
      var cp = r.clone();
      caches.open(CACHE).then(function(c){ c.put(req, cp); });
      return r;
    }).catch(function(){
      return caches.match(req).then(function(m){ return m || caches.match('/offline.html'); });
    }));
    return;
  }
  e.respondWith(caches.match(req).then(function(m){
    if (m) return m;
    return fetch(req).then(function(r){
      var cp = r.clone();
      caches.open(CACHE).then(function(c){ c.put(req, cp); });
      return r;
    });
  }));
});
""" % {"stamp": stamp, "list": json.dumps(precache, ensure_ascii=False)}
    open(OUT + "/sw.js", "w", encoding="utf-8").write(sw)
    open(OUT + "/.nojekyll", "w").write("")

    print("built %d posts, %d urls in sitemap, demo=%s" % (len(posts), len(urls), data["demo"]))

if __name__ == "__main__":
    build()
