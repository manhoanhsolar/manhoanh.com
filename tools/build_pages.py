#!/usr/bin/env python3
"""Tạo trang tĩnh cho từng sản phẩm + danh mục + sitemap.xml + robots.txt (phục vụ Google).
Chạy: python3 tools/build_pages.py  -> xuất ra thư mục _site/ (gồm toàn bộ web + trang mới)."""
import json, os, re, shutil, html, unicodedata, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "_site")
SITE = "https://manhoanh.com"
PHONE, PHONE2 = "0987576188", "0968187531"
TODAY = datetime.date.today().isoformat()
BIZ = "https://bizweb.dktcdn.net/thumb/large/100/169/109/products/"

def load(f):
    p = os.path.join(ROOT, f)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None

def slug(t):
    t = unicodedata.normalize("NFD", t.lower()).replace("đ", "d")
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")[:80].strip("-")

def vnd(n): return f"{n:,}".replace(",", ".") + "₫"
E = lambda s: html.escape(str(s), quote=True)

# ---- gom sản phẩm từ các danh mục ----
items = []
def add(key, name, group, sec, img, specs, price=0, old=0, note="", variants=None):
    items.append(dict(key=key, name=name.strip(), group=group, sec=sec, img=img, specs=[s for s in specs if s],
                      price=price or 0, old=old or 0, note=note, variants=variants or []))

d = load("dss-products.json"); ds = load("dss-specs.json") or {}
if d:
    for p in d:
        k = re.sub(r"\D", "", p.get("i", ""))
        if not k: continue
        add("cam-" + k, p["n"], p["g"], "Camera giám sát", p.get("u") or f"{SITE}/dss/{p['i']}", ds.get(k, []), p.get("p", 0), p.get("c", 0))
a = load("amy-products.json"); asp = load("amy-specs.json") or {}
if a:
    for p in a:
        add(f"vp-{p['id']}", p["n"], p["g"], "Thiết bị văn phòng", (BIZ + p["i"]) if p.get("i") else "", asp.get(str(p["id"]), []),
            p.get("p", 0), p.get("c", 0), "Giá đã gồm VAT")
j = load("jasoz-products.json"); js = load("jasoz-specs.json") or {}
if j:
    for p in j:
        s = js.get(str(p["id"]), {})
        add(f"pk-{p['id']}", p["n"], p["g"], "Phụ kiện điện tử", f"{SITE}/jasoz/{p['i']}" if p.get("i") else "",
            s.get("d", []), p.get("p", 0), 0, "Giá chưa gồm VAT", s.get("v", []))
n = load("navicom-products.json"); ns = load("navicom-specs.json") or {}
if n:
    for p in n:
        s = ns.get(str(p["id"]), {})
        add(f"xe-{p['id']}", p["n"], p["g"], "Camera ô tô, định vị", f"{SITE}/navicom/{p['i']}" if p.get("i") else "",
            s.get("h", []) + s.get("d", []), p.get("p", 0), p.get("c", 0))
s_ = load("solar-products.json"); ss = load("solar-specs.json") or {}
if s_:
    for p in s_:
        add(f"sl-{p['id']}", p["n"], p["g"], "Điện năng lượng mặt trời", f"{SITE}/solar/{p['i']}" if p.get("i") else "",
            ss.get(str(p["id"]), {}).get("d", []), p.get("p", 0), p.get("c", 0))

seen = set()
for it in items:
    base = slug(it["name"]) or "san-pham"
    s = f"{base}-{it['key']}"
    while s in seen: s += "-1"
    seen.add(s); it["slug"] = s; it["url"] = f"{SITE}/sp/{s}/"
groups = {}
for it in items: groups.setdefault((it["sec"], it["group"]), []).append(it)
used = set()
for (sec, g), lst in groups.items():
    gs = slug(g)
    if gs in used: gs = slug(g + " " + sec)
    used.add(gs)
    for it in lst: it["cat_url"] = f"{SITE}/danh-muc/{gs}/"; it["cat_slug"] = gs

CSS = """*{box-sizing:border-box}body{margin:0;font-family:Inter,system-ui,-apple-system,Segoe UI,Roboto,sans-serif;color:#1d1d1f;background:#fafafa;line-height:1.55}
a{color:#c8102e}header{background:#fff;border-bottom:1px solid #eee;position:sticky;top:0;z-index:5}
.w{max-width:1100px;margin:0 auto;padding:0 18px}.hd{display:flex;align-items:center;justify-content:space-between;height:64px;gap:12px}
.brand{display:flex;align-items:center;gap:10px;text-decoration:none;color:#c8102e;font-weight:800;font-size:19px}.brand img{width:42px;height:42px;border-radius:50%}
.brand small{display:block;color:#777;font-weight:500;font-size:11px}.btn{display:inline-block;padding:11px 18px;border-radius:999px;font-weight:700;text-decoration:none;text-align:center}
.red{background:#c8102e;color:#fff}.zalo{background:#0068ff;color:#fff}.line{border:1.5px solid #c8102e;color:#c8102e;background:#fff}
.crumb{font-size:13.5px;color:#777;margin:16px 0}.crumb a{color:#777}.pd{display:grid;grid-template-columns:420px 1fr;gap:28px;background:#fff;border:1px solid #eee;border-radius:16px;padding:22px}
.pd img{width:100%;aspect-ratio:1;object-fit:contain;border:1px solid #eee;border-radius:12px;background:#fff}h1{font-size:24px;line-height:1.3;margin:0 0 8px}
.price{color:#c8102e;font-weight:800;font-size:22px;margin:10px 0}.old{color:#999;text-decoration:line-through;font-size:15px;font-weight:400;margin-left:8px}
.acts{display:flex;gap:10px;flex-wrap:wrap;margin:14px 0}ul.sp{padding-left:20px}ul.sp li{margin:4px 0}table.v{border-collapse:collapse;width:100%;font-size:14.5px}
table.v td{border-bottom:1px solid #eee;padding:7px 4px}table.v td:last-child{text-align:right;font-weight:700;color:#c8102e}
h2{font-size:19px;margin:26px 0 10px}.grid{display:grid;grid-template-columns:repeat(4,1fr);gap:14px}.card{background:#fff;border:1px solid #eee;border-radius:12px;padding:10px;text-decoration:none;color:#1d1d1f}
.card img{width:100%;aspect-ratio:1;object-fit:contain;background:#fff}.card b{display:block;font-size:14px;line-height:1.35;margin-top:6px}.card span{color:#c8102e;font-weight:700;font-size:13.5px}
.note{color:#777;font-size:13.5px}footer{margin-top:40px;background:#1d1d1f;color:#ccc;padding:26px 0;font-size:14px}footer a{color:#fff}
@media(max-width:760px){.pd{grid-template-columns:1fr}.grid{grid-template-columns:repeat(2,1fr)}h1{font-size:20px}.hd .btn{display:none}}"""

def page(title, desc, canon, body, img="", ld=None):
    ldj = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in (ld or []))
    return f"""<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title><meta name="description" content="{E(desc)}"><link rel="canonical" href="{canon}">
<meta property="og:type" content="product"><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{canon}"><meta property="og:image" content="{E(img or SITE + '/mat-tien-manh-oanh.jpg')}"><meta property="og:locale" content="vi_VN">
<link rel="icon" href="/logo-512.jpg"><style>{CSS}</style>{ldj}</head><body>
<header><div class="w hd"><a class="brand" href="/"><img src="/logo-512.jpg" alt="Logo Mạnh Oanh"><span>MẠNH OANH<small>Thiết bị công nghệ Tuyên Quang</small></span></a>
<a class="btn red" href="tel:{PHONE}">Gọi 0987 576 188</a></div></header><main class="w">{body}</main>
<footer><div class="w"><b>Công ty TNHH Thiết Bị Công Nghệ Mạnh Oanh</b><br>Số 38 đường Quang Trung, phường Minh Xuân, tỉnh Tuyên Quang · Mở cửa 7:30–22:00 hằng ngày<br>
Điện thoại / Zalo: <a href="tel:{PHONE}">0987 576 188</a> · <a href="tel:{PHONE2}">0968 187 531</a> · MST 5000827751<br><a href="/">Về trang chủ manhoanh.com</a> · <a href="/danh-muc/">Tất cả danh mục</a> · <a href="/tu-van/">Tư vấn</a></div></footer></body></html>"""

ORG = {"@type": "Organization", "name": "Công ty TNHH Thiết Bị Công Nghệ Mạnh Oanh", "url": SITE + "/", "telephone": "+84987576188"}

def card(it):
    pr = vnd(it["price"]) if it["price"] else "Liên hệ"
    im = f'<img src="{E(it["img"])}" alt="{E(it["name"])}" loading="lazy">' if it["img"] else ""
    return f'<a class="card" href="/sp/{it["slug"]}/">{im}<b>{E(it["name"])}</b><span>{pr}</span></a>'

def write(rel, txt):
    p = os.path.join(OUT, rel); os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8").write(txt)

# ---- chép toàn bộ web gốc sang _site ----
if os.path.exists(OUT): shutil.rmtree(OUT)
shutil.copytree(ROOT, OUT, ignore=shutil.ignore_patterns(".git", ".github", "_site", "tools", "*.py"))

for it in items:
    lst = groups[(it["sec"], it["group"])]
    idx = lst.index(it); rel = (lst[idx + 1:] + lst[:idx])[:8]
    pr_txt = vnd(it["price"]) if it["price"] else "Liên hệ"
    first = next((s for s in it["specs"] if len(s) > 20), "")
    desc = f"{it['name']} – {('giá ' + pr_txt) if it['price'] else 'giá tốt'} tại Mạnh Oanh Tuyên Quang. {first}"[:300]
    title = f"{it['name']} – Giá tốt tại Tuyên Quang | Mạnh Oanh"
    if len(title) > 95: title = f"{it['name'][:70]}… | Mạnh Oanh Tuyên Quang"
    specs = "".join(f"<li>{E(s)}</li>" for s in it["specs"][:80]) or "<li>Gọi hoặc Zalo để được tư vấn thông số chi tiết.</li>"
    var = ""
    if it["variants"]:
        var = '<h2>Giá theo loại</h2><table class="v">' + "".join(
            f'<tr><td>{E(v.get("l") or "Tiêu chuẩn")} {("(" + E(v["c"]) + ")") if v.get("c") else ""}</td><td>{vnd(v["p"])}</td></tr>' for v in it["variants"] if v.get("p")) + "</table>"
    old = f'<span class="old">{vnd(it["old"])}</span>' if it["old"] else ""
    note = f'<div class="note">{E(it["note"])}</div>' if it["note"] and it["price"] else ""
    msg = f"Chào Mạnh Oanh, tôi muốn mua sản phẩm: {it['name']}\n{it['url']}"
    img = f'<img src="{E(it["img"])}" alt="{E(it["name"])} – Mạnh Oanh Tuyên Quang">' if it["img"] else ""
    body = f"""<div class="crumb"><a href="/">Trang chủ</a> › <a href="/danh-muc/{it['cat_slug']}/">{E(it['group'])}</a> › {E(it['name'])}</div>
<div class="pd"><div>{img}</div><div><h1>{E(it['name'])}</h1><div class="note">{E(it['sec'])} · {E(it['group'])}</div>
<div class="price">Giá: {pr_txt}{old}</div>{note}
<div class="acts"><a class="btn red" href="tel:{PHONE}">Gọi 0987 576 188</a><a class="btn zalo" href="https://zalo.me/{PHONE}" target="_blank" rel="noopener">Nhắn Zalo</a>
<a class="btn line" href="/?sp={it['key']}">Xem trên trang chủ</a></div>
<p class="note">Bán và lắp đặt tận nơi tại Tuyên Quang. Cửa hàng: Số 38 Quang Trung, P. Minh Xuân. Gửi link trang này qua Zalo {PHONE} để được báo giá nhanh.</p>
{var}<h2>Thông số kỹ thuật, tính năng</h2><ul class="sp">{specs}</ul></div></div>
<h2>Sản phẩm cùng loại</h2><div class="grid">{''.join(card(x) for x in rel)}</div>"""
    prod = {"@context": "https://schema.org", "@type": "Product", "name": it["name"], "description": (first or it["name"])[:500],
            "sku": it["key"], "category": it["group"], "url": it["url"]}
    if it["img"]: prod["image"] = [it["img"]]
    if it["price"]:
        prod["offers"] = {"@type": "Offer", "price": it["price"], "priceCurrency": "VND", "availability": "https://schema.org/InStock",
                          "url": it["url"], "seller": ORG}
    crumb = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Trang chủ", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": it["group"], "item": it["cat_url"]},
        {"@type": "ListItem", "position": 3, "name": it["name"], "item": it["url"]}]}
    write(f"sp/{it['slug']}/index.html", page(title, desc, it["url"], body, it["img"], [prod, crumb]))

# ---- trang danh mục ----
cats_html = []
for (sec, g), lst in groups.items():
    gs = lst[0]["cat_slug"]; url = f"{SITE}/danh-muc/{gs}/"
    title = f"{g} tại Tuyên Quang – {len(lst)} sản phẩm | Mạnh Oanh"
    desc = f"{g}: {len(lst)} sản phẩm chính hãng, giá tốt, lắp đặt tận nơi tại Tuyên Quang. Gọi/Zalo 0987 576 188."
    body = f"""<div class="crumb"><a href="/">Trang chủ</a> › <a href="/danh-muc/">Danh mục</a> › {E(g)}</div>
<h1>{E(g)} tại Tuyên Quang</h1><p class="note">{E(sec)} · {len(lst)} sản phẩm. Bấm vào sản phẩm để xem thông số và giá. Gọi/Zalo <a href="tel:{PHONE}">0987 576 188</a> để được tư vấn.</p>
<div class="grid">{''.join(card(x) for x in lst)}</div>"""
    write(f"danh-muc/{gs}/index.html", page(title, desc, url, body))
    cats_html.append((sec, g, gs, len(lst)))
body = '<h1>Danh mục sản phẩm Mạnh Oanh Tuyên Quang</h1>'
for sec in dict.fromkeys(c[0] for c in cats_html):
    body += f"<h2>{E(sec)}</h2><ul>" + "".join(f'<li><a href="/danh-muc/{c[2]}/">{E(c[1])}</a> ({c[3]})</li>' for c in cats_html if c[0] == sec) + "</ul>"
write("danh-muc/index.html", page("Danh mục sản phẩm | Mạnh Oanh Tuyên Quang", "Toàn bộ danh mục sản phẩm của Mạnh Oanh Tuyên Quang: camera, máy in, phụ kiện, camera ô tô, điện mặt trời.", SITE + "/danh-muc/", body))


# ---- bài viết tư vấn (tools/bai-viet/*.md) ----
def inline(t):
    t = E(t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    return re.sub(r"\[(.+?)\]\((.+?)\)", r'<a href="\2">\1</a>', t)

def md(src):
    out, lines, i = [], src.strip().split("\n"), 0
    while i < len(lines):
        l = lines[i].rstrip()
        if not l: i += 1; continue
        if l.startswith("## "): out.append(f"<h2>{inline(l[3:])}</h2>"); i += 1; continue
        if l.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                c = [x.strip() for x in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r"-+", x) for x in c): rows.append(c)
                i += 1
            out.append('<table class="t"><tr>' + "".join(f"<th>{inline(x)}</th>" for x in rows[0]) + "</tr>" +
                       "".join("<tr>" + "".join(f"<td>{inline(x)}</td>" for x in r) + "</tr>" for r in rows[1:]) + "</table>")
            continue
        m = re.match(r"(- |\d+\. )", l)
        if m:
            tag = "ul" if l.startswith("- ") else "ol"; items_ = []
            while i < len(lines) and re.match(r"(- |\d+\. )", lines[i]):
                items_.append(re.sub(r"^(- |\d+\. )", "", lines[i].rstrip())); i += 1
            out.append(f"<{tag}>" + "".join(f"<li>{inline(x)}</li>" for x in items_) + f"</{tag}>"); continue
        para = []
        while i < len(lines) and lines[i].strip() and not re.match(r"(## |\||- |\d+\. )", lines[i]):
            para.append(lines[i].strip()); i += 1
        out.append(f"<p>{inline(' '.join(para))}</p>")
    return "\n".join(out)

arts = []
AD = os.path.join(ROOT, "tools", "bai-viet")
if os.path.isdir(AD):
    for f in sorted(os.listdir(AD)):
        if not f.endswith(".md"): continue
        head, body_md = open(os.path.join(AD, f), encoding="utf-8").read().split("\n---\n", 1)
        meta = dict(x.split(": ", 1) for x in head.strip().split("\n"))
        arts.append(dict(slug=re.sub(r"^\d+-", "", f[:-3]), title=meta["title"], desc=meta["desc"],
                         cats=[c.strip() for c in meta.get("cats", "").split(",") if c.strip()], body=md(body_md)))
ART_CSS = "<style>.art{background:#fff;border:1px solid #eee;border-radius:16px;padding:24px 28px;max-width:820px}.art p,.art li{font-size:16.5px}.art h2{margin-top:28px}table.t{border-collapse:collapse;width:100%;margin:10px 0;font-size:15px}table.t th,table.t td{border:1px solid #e5e5e5;padding:8px;text-align:left}table.t th{background:#f6f6f6}.cta{background:#fff5f6;border:1px solid #f3c4cb;border-radius:12px;padding:16px;margin:22px 0}</style>"
bycat = {}
for it in items: bycat.setdefault(it["cat_slug"], []).append(it)
for a in arts:
    url = f"{SITE}/tu-van/{a['slug']}/"
    rel = []
    for c in a["cats"]:
        pool = sorted(bycat.get(c, []), key=lambda x: (not x["img"], not x["price"]))
        rel += pool[:3]
    rel = rel[:8]
    others = "".join(f'<li><a href="/tu-van/{o["slug"]}/">{E(o["title"])}</a></li>' for o in arts if o is not a)
    catl = " · ".join(f'<a href="/danh-muc/{c}/">{E(bycat[c][0]["group"])}</a>' for c in a["cats"] if c in bycat)
    body = f"""{ART_CSS}<div class="crumb"><a href="/">Trang chủ</a> › <a href="/tu-van/">Tư vấn</a> › {E(a['title'])}</div>
<article class="art"><h1>{E(a['title'])}</h1><div class="note">Mạnh Oanh Tuyên Quang · Cập nhật {datetime.date.today().strftime('%d/%m/%Y')}</div>
{a['body']}
<div class="cta"><b>Cần tư vấn hoặc báo giá?</b><br>Gọi <a href="tel:{PHONE}">0987 576 188</a> hoặc <a href="https://zalo.me/{PHONE}" target="_blank" rel="noopener">nhắn Zalo</a>. Cửa hàng Số 38 Quang Trung, P. Minh Xuân, Tuyên Quang, mở cửa 7:30–22:00.</div>
<p class="note">Xem danh mục: {catl}</p></article>
<h2>Sản phẩm liên quan</h2><div class="grid">{''.join(card(x) for x in rel)}</div>
<h2>Bài tư vấn khác</h2><ul>{others}</ul>"""
    ld = [{"@context": "https://schema.org", "@type": "Article", "headline": a["title"], "description": a["desc"],
           "datePublished": TODAY, "dateModified": TODAY, "author": ORG, "publisher": ORG, "mainEntityOfPage": url,
           "image": SITE + "/mat-tien-manh-oanh.jpg", "inLanguage": "vi"},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": "Trang chủ", "item": SITE + "/"},
              {"@type": "ListItem", "position": 2, "name": "Tư vấn", "item": SITE + "/tu-van/"},
              {"@type": "ListItem", "position": 3, "name": a["title"], "item": url}]}]
    write(f"tu-van/{a['slug']}/index.html", page(a["title"] + " | Mạnh Oanh", a["desc"], url, body, "", ld).replace('content="product"', 'content="article"'))
if arts:
    lst = "".join(f'<li><a href="/tu-van/{a["slug"]}/"><b>{E(a["title"])}</b></a><br><span class="note">{E(a["desc"])}</span></li>' for a in arts)
    write("tu-van/index.html", page("Tư vấn, kinh nghiệm chọn thiết bị | Mạnh Oanh Tuyên Quang",
          "Bài tư vấn của Mạnh Oanh Tuyên Quang: điện mặt trời, camera giám sát, máy in, máy chiếu, định vị GPS.", SITE + "/tu-van/",
          f'<div class="crumb"><a href="/">Trang chủ</a> › Tư vấn</div><h1>Tư vấn, kinh nghiệm chọn thiết bị</h1><ul class="sp" style="font-size:16px">{lst}</ul>'))
    cards = "".join(f'<a class="tv-card" href="/tu-van/{a["slug"]}/"><b>{E(a["title"])}</b><span>{E(a["desc"][:120])}…</span></a>' for a in arts)
    ip = os.path.join(OUT, "index.html"); h = open(ip, encoding="utf-8").read()
    sec = f"""<section id="tu-van"><div class="wrap"><div class="sec-head"><h2>Tư vấn, kinh nghiệm</h2><p>Kinh nghiệm chọn thiết bị từ kỹ thuật Mạnh Oanh. <a href="/tu-van/">Xem tất cả bài viết</a></p></div>
<style>.tv-grid{{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}}.tv-card{{display:block;background:#fff;border:1px solid #eee;border-radius:14px;padding:16px;text-decoration:none;color:inherit}}.tv-card b{{display:block;color:#c8102e;margin-bottom:6px;line-height:1.35}}.tv-card span{{font-size:14px;color:#666}}@media(max-width:860px){{.tv-grid{{grid-template-columns:1fr}}}}</style>
<div class="tv-grid">{cards}</div></div></section>"""
    open(ip, "w", encoding="utf-8").write(h.replace("<!--TU-VAN-->", sec))

# ---- sitemap + robots ----
urls = [SITE + "/", SITE + "/danh-muc/", SITE + "/tu-van/"] + [f"{SITE}/tu-van/{a['slug']}/" for a in arts] + [f"{SITE}/danh-muc/{c[2]}/" for c in cats_html] + [it["url"] for it in items]
write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
      "".join(f"<url><loc>{u}</loc><lastmod>{TODAY}</lastmod></url>\n" for u in urls) + "</urlset>\n")
INDEXNOW_KEY = "f14e740b4632dbf9741376f7c607a0ef"
write("robots.txt", "".join(f"User-agent: {b}\nAllow: /\n\n" for b in ["OAI-SearchBot", "ChatGPT-User", "GPTBot", "PerplexityBot", "ClaudeBot", "Claude-SearchBot", "Google-Extended", "Bingbot", "Googlebot"])
      + f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
write(f"{INDEXNOW_KEY}.txt", INDEXNOW_KEY)
# danh sách URL quan trọng để báo IndexNow (Bing, ChatGPT dùng chỉ mục Bing)
write("indexnow-urls.txt", "\n".join(urls[:3 + len(arts) + len(cats_html)]) + "\n")
# llms.txt: tóm tắt cho các trợ lý AI
cat_lines = "\n".join(f"- [{c[1]}]({SITE}/danh-muc/{c[2]}/): {c[3]} sản phẩm ({c[0]})" for c in cats_html)
art_lines = "\n".join(f"- [{a['title']}]({SITE}/tu-van/{a['slug']}/): {a['desc']}" for a in arts)
write("llms.txt", f"""# Mạnh Oanh – Thiết bị công nghệ Tuyên Quang

> Công ty TNHH Thiết Bị Công Nghệ Mạnh Oanh (MST 5000827751), cửa hàng tại Số 38 đường Quang Trung, phường Minh Xuân, tỉnh Tuyên Quang. Bán và lắp đặt tận nơi camera giám sát (Dahua, Imou), điện năng lượng mặt trời (tấm pin, inverter hòa lưới, hybrid, pin lưu trữ lithium), máy in, mực in, máy chiếu, máy scan, máy chấm công, máy tính, linh kiện, thiết bị mạng, phụ kiện cáp, camera hành trình và định vị GPS ô tô. Mở cửa 7:30–22:00 hằng ngày. Điện thoại/Zalo: 0987 576 188, 0968 187 531.

Khu vực phục vụ: lắp đặt tận nơi tại tỉnh Tuyên Quang; khách ngoài tỉnh liên hệ để được báo giá giao hàng. Có xuất hóa đơn VAT cho cơ quan, doanh nghiệp. Tổng cộng {len(items)} sản phẩm, mỗi sản phẩm có trang riêng kèm thông số và giá (nếu có).

## Trang chính
- [Trang chủ]({SITE}/)
- [Tất cả danh mục]({SITE}/danh-muc/)
- [Bài tư vấn]({SITE}/tu-van/)
- [Sơ đồ trang web]({SITE}/sitemap.xml)

## Danh mục sản phẩm
{cat_lines}

## Bài tư vấn
{art_lines}
""")
open(os.path.join(OUT, ".nojekyll"), "w").close()
print(f"Đã tạo {len(items)} trang sản phẩm, {len(cats_html)} trang danh mục, {len(arts)} bài tư vấn, sitemap {len(urls)} địa chỉ.")
