#!/usr/bin/env python3
"""Kiểm thử bản dựng _site: JSON-LD hợp lệ, canonical, sitemap, robots, liên kết cấm. Thoát mã 1 nếu có lỗi nghiêm trọng."""
import json, os, re, sys, glob, collections
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); S = os.path.join(ROOT, "_site"); SITE = "https://manhoanh.com"
err, warn, c = [], [], collections.Counter()
pages = glob.glob(os.path.join(S, "**", "index.html"), recursive=True)
for f in pages:
    h = open(f, encoding="utf-8").read(); rel = os.path.relpath(f, S)
    if "manhoanhsolar.com" in h: err.append(f"{rel}: còn liên kết manhoanhsolar.com")
    if rel != "index.html" and 'rel="canonical"' not in h: err.append(f"{rel}: thiếu canonical")
    for m in re.findall(r'<script type="application/ld\+json">(.*?)</script>', h, re.S):
        try: d = json.loads(m)
        except Exception as e: err.append(f"{rel}: JSON-LD lỗi {e}"); continue
        if d.get("@type") == "Product":
            c["product"] += 1
            if not d.get("name"): err.append(f"{rel}: Product thiếu name")
            if not d.get("image"): warn.append(f"{rel}: Product thiếu ảnh")
            o = d.get("offers")
            if o:
                c["offers"] += 1
                if not (isinstance(o.get("price"), (int, float)) and o["price"] > 0): err.append(f"{rel}: giá không hợp lệ")
                if "availability" in o: warn.append(f"{rel}: có availability (cần dữ liệu kho thật)")
            if d.get("brand"): c["brand"] += 1
# Tiêu đề trùng giữa các trang, trang danh mục phải có BreadcrumbList
titles = collections.Counter()
for f in pages:
    h = open(f, encoding="utf-8").read(); m = re.search(r"<title>(.*?)</title>", h, re.S)
    if m: titles[m.group(1).strip()] += 1
    rel = os.path.relpath(f, S).replace(os.sep, "/")
    if rel.startswith("danh-muc/") and '"BreadcrumbList"' not in h: err.append(f"{rel}: trang danh mục thiếu BreadcrumbList")
dup = {t: n for t, n in titles.items() if n > 1}
if dup: err.append(f"{len(dup)} tiêu đề bị trùng giữa nhiều trang, ví dụ: {next(iter(dup))[:80]}")
# Báo cáo nội bộ không được xuất bản công khai.
for _f in ("feeds/openai-feed-report.txt",):
    if os.path.exists(os.path.join(S, _f)): err.append(f"tệp báo cáo nội bộ bị xuất bản: /{_f}")
for _d, _, _fs in os.walk(S):
    for _f in _fs:
        if _f.endswith(".md") and "seo-bao-cao" in _d: err.append(f"báo cáo SEO nội bộ bị xuất bản: {_f}")
sm = open(os.path.join(S, "sitemap.xml"), encoding="utf-8").read()
root_sm = open(os.path.join(ROOT, "sitemap.xml"), encoding="utf-8").read()
if sm != root_sm: err.append("sitemap.xml trong repository khác sitemap.xml trong _site")
locs = re.findall(r"<loc>(.*?)</loc>", sm)
if len(locs) != len(set(locs)): err.append("sitemap có URL trùng lặp")
locset = set(locs)
for u in locs:
    p = os.path.join(S, u.replace(SITE + "/", "").rstrip("/"), "index.html") if u != SITE + "/" else os.path.join(S, "index.html")
    if not os.path.exists(p): err.append(f"sitemap trỏ tới trang không tồn tại: {u}")
# Mọi trang HTML được xuất bản có canonical trên tên miền chính đều phải có trong sitemap.
for f in pages:
    h = open(f, encoding="utf-8").read()
    if re.search(r"""<meta\s+name=["']robots["']\s+content=["'][^"']*noindex""", h, re.I): continue
    m = re.search(r"""<link\s+rel=["']canonical["']\s+href=["']([^"']+)["']""", h, re.I)
    if m and m.group(1).startswith(SITE + "/") and m.group(1) not in locset:
        err.append(f"trang có canonical nhưng thiếu trong sitemap: {m.group(1)}")
rb = open(os.path.join(S, "robots.txt"), encoding="utf-8").read()
if re.search(r"User-agent:\s*OAI-SearchBot\s*\n\s*Disallow:\s*/\s*$", rb, re.M): err.append("robots.txt chặn OAI-SearchBot")
if "Sitemap:" not in rb: err.append("robots.txt thiếu Sitemap")
print(f"Trang: {len(pages)} · Product: {c['product']} (có giá {c['offers']}, có thương hiệu {c['brand']}) · URL sitemap: {len(locs)}")
print(f"Lỗi: {len(err)} · Cảnh báo: {len(warn)}")
for e in err[:30]: print("  LỖI", e)
for w in warn[:10]: print("  CẢNH BÁO", w)
print("BUILD PASS" if not err else "BUILD FAIL"); sys.exit(1 if err else 0)
