#!/usr/bin/env python3
"""Check internal links (href/src) in the static SEO pages and sitemap.

Usage: python3 tools/seo/check_links.py   (from the repo root)
Prints every internal link whose target file does not exist; exit code 1 if any.
"""
import os, re, sys, glob
from urllib.parse import urlparse, unquote

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BASE = "https://orelpinchasi.github.io/pshut-math/"
ATTR = re.compile(r'(?:href|src)\s*=\s*"([^"]+)"', re.I)

def target(page, link):
    if link.startswith(BASE):
        link = link[len(BASE):]
        rel_to = ROOT
    else:
        u = urlparse(link)
        if u.scheme or link.startswith(("//", "#", "mailto:", "tel:", "javascript:", "data:")):
            return None
        rel_to = os.path.dirname(page)
    path = unquote(urlparse(link).path)
    if not path:
        return None
    full = os.path.normpath(os.path.join(ROOT if path.startswith("/") else rel_to, path.lstrip("/")))
    if os.path.isdir(full):
        full = os.path.join(full, "index.html")
    return full

def main():
    pages = sorted(glob.glob(os.path.join(ROOT, "m", "**", "*.html"), recursive=True)
                   + glob.glob(os.path.join(ROOT, "bagrut", "*.html")))
    bad = []
    for p in pages:
        html = open(p, encoding="utf-8").read()
        for link in set(ATTR.findall(html)):
            t = target(p, link)
            if t and not os.path.exists(t):
                bad.append((os.path.relpath(p, ROOT), link))
    sm = open(os.path.join(ROOT, "sitemap.xml"), encoding="utf-8").read()
    for loc in re.findall(r"<loc>([^<]+)</loc>", sm):
        t = target(ROOT, loc)
        if t and not os.path.exists(t):
            bad.append(("sitemap.xml", loc))
    for page, link in bad:
        print(f"{page}: {link}")
    print(f"{len(pages)} pages checked, {len(bad)} broken internal links")
    # אזהרה בלבד: סרטון בלי תמונה מקומית t/<id>.webp נטען מיוטיוב (404 מקומי + בקשה נוספת)
    try:
        import json
        vids = json.load(open(os.path.join(ROOT, "videos.json"), encoding="utf-8"))
        no_th = [v[0] for v in vids if v and not os.path.exists(os.path.join(ROOT, "t", f"{v[0]}.webp"))]
        if no_th:
            print(f"WARNING: {len(no_th)} videos without t/<id>.webp thumbnail: {' '.join(no_th[:20])}")
    except Exception as e:
        print(f"WARNING: thumbnail check skipped ({e})")
    # אזהרה בלבד: סרטון בגרות בלי media/thumbs/<מועד>_<n>.jpg מקבל og-image.jpg כללי בנתוני VideoObject
    no_bt = [os.path.basename(f)[:-4] for f in sorted(glob.glob(os.path.join(ROOT, "media", "bagrut", "*.mp4")))
             if not os.path.exists(os.path.join(ROOT, "media", "thumbs", os.path.basename(f)[:-4] + ".jpg"))]
    if no_bt:
        print(f"WARNING: {len(no_bt)} bagrut videos without media/thumbs/<key>.jpg (run tools/video/thumb.py): {' '.join(no_bt[:20])}")
    return 1 if bad else 0

if __name__ == "__main__":
    sys.exit(main())
