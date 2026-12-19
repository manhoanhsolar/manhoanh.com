#!/usr/bin/env python3
"""Tạo trang tĩnh cho từng sản phẩm + danh mục + sitemap.xml + robots.txt (phục vụ Google).
Chạy: python3 tools/build_pages.py  -> xuất ra thư mục _site/ (gồm toàn bộ web + trang mới)."""
import collections, json, os, re, shutil, html, unicodedata, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "_site")
SITE = "https://manhoanh.com"
PHONE, PHONE2 = "0987576188", "0968187531"
TODAY = os.environ.get("MO_TODAY") or datetime.date.today().isoformat()  # MO_TODAY chỉ dùng khi kiểm thử
BIZ = "https://bizweb.dktcdn.net/thumb/large/100/169/109/products/"

def load(f):
    p = os.path.join(ROOT, f)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None

SEO_OVERRIDES = load("product-seo-overrides.json") or {}

def slug(t):
    t = unicodedata.normalize("NFD", t.lower()).replace("đ", "d")
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")[:80].strip("-")

def vnd(n): return f"{n:,}".replace(",", ".") + "₫"
E = lambda s: html.escape(str(s), quote=True)

# ---- gom sản phẩm từ các danh mục ----
items = []
def add(key, name, group, sec, img, specs, price=0, old=0, note="", variants=None, model="", source_url=""):
    items.append(dict(key=key, name=name.strip(), group=group, sec=sec, img=img, specs=[s for s in specs if s], model=(model or "").strip(),
                      price=price or 0, old=old or 0, note=note, variants=variants or [], source_url=(source_url or "").strip()))

d = load("dss-products.json"); ds = load("dss-specs.json") or {}
if d:
    for p in d:
        k = re.sub(r"\D", "", p.get("i", ""))
        if not k: continue
        add("cam-" + k, p["n"], p["g"], "Camera giám sát", ((p["u"] if p["u"].startswith("http") else f"{SITE}/{p['u']}") if p.get("u") else f"{SITE}/dss/{p['i']}"), ds.get(k, []), p.get("p", 0), p.get("c", 0))
a = load("amy-products.json"); asp = load("amy-specs.json") or {}
if a:
    for p in a:
        add(f"vp-{p['id']}", p["n"], p["g"], "Thiết bị văn phòng", (BIZ + p["i"]) if p.get("i") else "", asp.get(str(p["id"]), []),
            p.get("p", 0), p.get("c", 0), "Giá đã gồm VAT", model=p.get("s", ""))
j = load("jasoz-products.json"); js = load("jasoz-specs.json") or {}
if j:
    for p in j:
        s = js.get(str(p["id"]), {})
        add(f"pk-{p['id']}", p["n"], p["g"], "Phụ kiện điện tử", f"{SITE}/jasoz/{p['i']}" if p.get("i") else "",
            s.get("d", []), p.get("p", 0), 0, "Giá chưa gồm VAT", s.get("v", []), model=p.get("s", ""))
n = load("navicom-products.json"); ns = load("navicom-specs.json") or {}
if n:
    for p in n:
        s = ns.get(str(p["id"]), {})
        add(f"xe-{p['id']}", p["n"], p["g"], "Camera ô tô, định vị", f"{SITE}/navicom/{p['i']}" if p.get("i") else "",
            s.get("h", []) + s.get("d", []), p.get("p", 0), p.get("c", 0), model=p.get("s", ""))
s_ = load("solar-products.json"); ss = load("solar-specs.json") or {}
if s_:
    for p in s_:
        add(f"sl-{p['id']}", p["n"], p["g"], "Điện năng lượng mặt trời", f"{SITE}/solar/{p['i']}" if p.get("i") else "",
            ss.get(str(p["id"]), {}).get("d", []), p.get("p", 0), p.get("c", 0))

pcd = load("pc-products.json"); pcs = load("pc-specs.json") or {}
if pcd:
    for p in pcd:
        s = pcs.get(str(p["id"]), {})
        add(f"mt-{p['id']}", p["n"], p["g"], "Máy tính, linh kiện", (p["i"] if p["i"].startswith("http") else f"{SITE}/pc/{p['i']}") if p.get("i") else "",
            s.get("h", []) + s.get("d", []), p.get("p", 0), p.get("c", 0), model=p.get("s", ""))

vh = load("viethan-products.json"); vhs = load("viethan-specs.json") or {}
if vh:
    for p in vh:
        sp = vhs.get(str(p["id"]), {})
        add("vh-" + str(p["id"]), p["n"], p["g"], "Cáp mạng", p.get("i", ""),
            sp.get("d", []), p.get("p", 0), 0, "Giá và tồn kho liên hệ Mạnh Oanh", model=p.get("s", ""), source_url=p.get("u", ""))

tn = load("the-nho-products.json")
if tn:
    for p in tn:
        add("tn-" + p["id"], p["n"], p["g"], "Phụ kiện điện tử", f"{SITE}/the-nho/{p['i']}", p.get("d", []), 0, 0,
            "Giá và tình trạng hàng liên hệ Mạnh Oanh", model=p.get("s", ""))


oc = load("o-cung-products.json")
if oc:
    for p in oc:
        add("oc-" + p["id"], p["n"], p["g"], p["sec"], f"{SITE}/o-cung/{p['i']}", p.get("d", []), 0, 0,
            "Giá và tình trạng hàng liên hệ Mạnh Oanh", model=p.get("s", ""))
for it in items:  # ảnh chụp thực tế tại cửa hàng thay ảnh nhà cung cấp
    if SEO_OVERRIDES.get(it["key"], {}).get("img"): it["img"] = SEO_OVERRIDES[it["key"]]["img"]

# ---- làm giàu dữ liệu: thương hiệu, mã model, bảo hành (chỉ lấy từ dữ liệu có sẵn, không tự tạo) ----
BRANDS = ["Dahua", "Imou", "TP-Link", "Tenda", "Mercusys", "Ruijie", "Pantum", "Epson", "Canon", "HP", "Brother", "Ricoh", "Fuji Xerox",
          "Fujifilm", "Kyocera", "Xerox", "Samsung", "Sharp", "Panasonic", "Toshiba", "Konica Minolta", "Lexmark", "Sony", "ViewSonic", "BenQ",
          "Optoma", "Hitachi", "InFocus", "Plustek", "Avision", "Kodak", "ZKTeco", "Ronald Jack", "Wise Eye", "Zebra", "Honeywell", "Datalogic",
          "Xprinter", "Godex", "TSC", "Asus", "Gigabyte", "MSI", "Intel", "AMD", "Kingston", "Western Digital", "WD", "Seagate", "Transcend",
          "Apple", "Macbook", "Dell", "Lenovo", "Acer", "LG", "AOC", "Logitech", "Isound", "Microsoft", "Kaspersky", "Bkav", "Ugreen", "LS-DVH", "CAVIHAN", "LEAD CABLE", "JASOZ",
          "NAVICOM", "Solis", "Auxsol", "AIKO", "JA Solar", "Jinko", "Longi", "Trina", "Canadian Solar", "Deye", "Growatt", "Huawei", "SMA",
          "Luxpower", "Easyway", "Dyness", "Pylontech", "Sungrow", "GoodWe", "Ezviz", "Hikvision", "1stPlayer", "Yealink", "Grandstream"]
BRANDS = ["SanDisk", "CUSU", "E-DRA", "EDRA", "Aula", "Dareu", "Fuhlen", "Kenoo", "Aigo", "Xigmatek", "VSP", "Hiksemi", "Lexar", "Adata", "XPG", "Corsair", "Cooler Master", "NZXT", "Deepcool", "ID-Cooling", "Jonsbo", "Lian Li", "Thermaltake", "Silicon Power", "Kingmax", "TeamGroup", "T-Force", "GreatWall", "AGI", "SSTC", "Duan", "AIWA", "AiVision", "Xiaomi", "North Bayou", "Hyperwork", "Ergotek", "Centaur", "Rapoo", "Razer", "SteelSeries", "HyperX", "Mikrotik", "Thermal Grizzly", "Segotep", "Sama", "Golden Field", "Vitra", "Forgame", "Montech", "Phanteks", "Arctic", "Noctua", "Thermalright", "Asrock", "Biostar", "Edifier", "Microlab", "Fantech", "Akko", "Leopold", "Crucial", "Totolink", "Orico", "Unitek", "NVIDIA", "Galax", "Philips", "Mobell", "ARKTEK", "Gainward", "Zotac", "Palit", "Colorful", "JGINYUE", "Simorchip", "OCPC", "Inno3D", "PNY", "Manli", "Leadtek", "Ninja", "T-Wolf", "Xppro", "LPT", "VOC", "Eco Screen", "Elmo", "Windora", "FujiE", "Ecoprint", "ZKSoftware", "Cipherlab", "Sunkean", "DSB"] + BRANDS + ["TPlink"]
BRAND_ALIAS = {"EDRA": "E-DRA", "XPG": "Adata", "T-Force": "TeamGroup", "WD": "Western Digital", "Macbook": "Apple", "Fuji Xerox": "Fujifilm", "TPlink": "TP-Link", "ZKSoftware": "ZKTeco"}
COMPAT_GROUPS = ("Mực in, hộp mực", "Linh kiện máy in")  # hàng tương thích: không gán thương hiệu máy in nếu không ghi "chính hãng"
OWN_BRANDS_COMPAT = {"Xppro", "LPT"}
DEFAULT_BRAND = {"jasoz": "JASOZ", "navicom": "NAVICOM"}
def find_brand(it):
    n = " " + re.split(r"\s(?:dùng cho|cho máy|cho|tương thích)\s", it["name"], maxsplit=1)[0] + " "
    if it["group"] == "Máy tính lắp ráp (PC)":
        n = " " + " ".join(re.sub(r"^(PC|COMBO LINH KI\S*)\s+", "", it["name"], flags=re.I).split()[:2]) + " "
    compat = it["group"] in COMPAT_GROUPS and not re.search(r"chính hãng", it["name"], re.I)
    if it["key"].startswith("mt-"):  # linh kiện máy tính: lấy thương hiệu xuất hiện sớm nhất trong tên
        best = None
        for b in BRANDS:
            m = re.search(r"(?<![A-Za-z0-9])" + re.escape(b) + r"(?![A-Za-z0-9])", n, re.I)
            if m and (best is None or m.start() < best[0]): best = (m.start(), b)
        return BRAND_ALIAS.get(best[1], best[1]) if best else ""
    for b in BRANDS:
        if re.search(r"(?<![A-Za-z0-9])" + re.escape(b) + r"(?![A-Za-z0-9])", n, re.I):
            if compat and b not in OWN_BRANDS_COMPAT: return ""
            return BRAND_ALIAS.get(b, b)
    if re.search(r"\b(TL-|Archer|Deco|EAP\d|TL-SG|TL-SF)", it["name"]): return "TP-Link"
    if re.search(r"\bOffice 365\b", it["name"]): return "Microsoft"
    if it["key"].startswith("pk-"): return "JASOZ"
    if it["key"].startswith("xe-"): return "NAVICOM"
    if it["key"].startswith("cam-") and re.search(r"\b(DH|DHI|IPC|HAC|NVR|XVR|DH-)[-A-Z0-9]", it["name"]): return "Dahua"
    return ""
MODEL_RE = re.compile(r"\b(?:DHI?-|IPC-|HAC-|NVR|XVR|SD\d|PFS|PFM|ASN-|ASG-|S6-|AIKO-|JAM\d|TL-|EAP|Archer|Deco)[A-Z0-9][A-Z0-9./-]{2,}", re.I)
def find_model(it):
    if it["model"]: return it["model"]
    m = MODEL_RE.search(it["name"])
    if m: return m.group(0).strip("-")
    for t in re.findall(r"\b[A-Z0-9]+(?:-[A-Z0-9]+){1,}\b", it["name"]):
        if re.search(r"\d", t) and re.search(r"[A-Z]", t) and len(t) >= 5: return t
    return ""
def find_warranty(it):
    for l in it["specs"]:
        m = re.search(r"[Bb]ảo hành[^0-9]{0,25}(\d{1,3})\s*(tháng|năm)", l)
        if m:
            n = int(m.group(1)); months = n * 12 if m.group(2) == "năm" else n
            if 1 <= months <= 300: return months
    return 0
for it in items:
    it["used"] = it["key"].startswith("mt-") and bool(re.search(r"like new", it["name"], re.I))
    it["brand"] = find_brand(it); it["mpn"] = find_model(it); it["warranty"] = find_warranty(it)

# Tách riêng cáp mạng khỏi nhóm phụ kiện tổng hợp để tạo danh mục SEO và URL sản phẩm rõ ràng.
for it in items:
    if it["key"].startswith("pk-") and re.search(r"\bcáp mạng\b", it["name"], re.I):
        it["group"] = "Cáp mạng"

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

CSS = """*{box-sizing:border-box}body{margin:0;font-family:"Be Vietnam Pro",system-ui,-apple-system,Segoe UI,Roboto,sans-serif;color:#17202b;background:#f4f5f7;line-height:1.6;-webkit-font-smoothing:antialiased}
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
.pd,.card{border-color:#e4e7ec}.card{transition:border-color .15s}.card:hover{border-color:#f0b3bd}.card b{font-weight:600;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}.btn{border-radius:10px}h1{letter-spacing:-.015em}.crumb a{text-decoration:none}
@media(max-width:760px){.pd{grid-template-columns:1fr}.grid{grid-template-columns:repeat(2,1fr)}h1{font-size:20px}.hd .btn{display:none}}"""

def page(title, desc, canon, body, img="", ld=None):
    ldj = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in (ld or []))
    return f"""<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title><meta name="description" content="{E(desc)}"><link rel="canonical" href="{canon}">
<meta property="og:type" content="product"><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{canon}"><meta property="og:image" content="{E(img or SITE + '/mat-tien-manh-oanh.jpg')}"><meta property="og:locale" content="vi_VN">
<link rel="icon" href="/logo-512.jpg"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;600;700;800&display=swap" rel="stylesheet"><style>{CSS}</style>{ldj}</head><body>
<header><div class="w hd"><a class="brand" href="/"><img src="/logo-512.jpg" alt="Logo Mạnh Oanh"><span>MẠNH OANH<small>Thiết bị công nghệ</small></span></a>
<a class="btn red" href="tel:{PHONE}">Gọi 0987 576 188</a></div></header><main class="w">{body}</main>
<footer><div class="w"><b>Công ty TNHH Thiết Bị Công Nghệ Mạnh Oanh</b><br>Số 38 đường Quang Trung, phường Minh Xuân, tỉnh Tuyên Quang · Mở cửa 7:30–22:00 hằng ngày<br>
Điện thoại / Zalo: <a href="tel:{PHONE}">0987 576 188</a> · <a href="tel:{PHONE2}">0968 187 531</a> · MST 5000827751<br><a href="/">Về trang chủ manhoanh.com</a> · <a href="/danh-muc/">Tất cả danh mục</a> · <a href="/tu-van/">Tư vấn</a> · <a href="/gioi-thieu/">Giới thiệu</a><br><a href="/may-tinh-tuyen-quang/">Máy tính Tuyên Quang</a> · <a href="/camera-giam-sat-tuyen-quang/">Camera giám sát Tuyên Quang</a> · <a href="/may-in-tuyen-quang/">Máy in Tuyên Quang</a> · <a href="/dinh-vi-o-to-tuyen-quang/">Định vị ô tô Tuyên Quang</a> · <a href="/dien-nang-luong-mat-troi-tuyen-quang/">Điện mặt trời Tuyên Quang</a> · <a href="/cap-mang-tuyen-quang/">Cáp mạng Tuyên Quang</a> · <a href="/the-nho-tuyen-quang/">Thẻ nhớ Tuyên Quang</a> · <a href="/the-nho-o-cung-tuyen-quang/">Ổ cứng, lưu trữ Tuyên Quang</a></div></footer></body></html>"""

BIZ_ID = SITE + "/#cua-hang"
ORG = {"@type": ["LocalBusiness", "ElectronicsStore"], "@id": BIZ_ID, "name": "Công ty TNHH Thiết Bị Công Nghệ Mạnh Oanh",
       "url": SITE + "/", "telephone": "+84987576188"}
BUSINESS = {"@context": "https://schema.org", "@type": ["LocalBusiness", "ElectronicsStore", "ComputerStore"], "@id": BIZ_ID,
    "name": "Công ty TNHH Thiết Bị Công Nghệ Mạnh Oanh", "alternateName": "Mạnh Oanh", "url": SITE + "/", "logo": SITE + "/logo-512.jpg",
    "image": SITE + "/mat-tien-manh-oanh.jpg", "telephone": "+84987576188", "taxID": "5000827751", "priceRange": "₫₫",
    "address": {"@type": "PostalAddress", "streetAddress": "Số 38 đường Quang Trung", "addressLocality": "Phường Minh Xuân",
                "addressRegion": "Tuyên Quang", "addressCountry": "VN"},
    "geo": {"@type": "GeoCoordinates", "latitude": 21.8146656, "longitude": 105.2141136},
    "openingHoursSpecification": [{"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"],
                                   "opens": "07:30", "closes": "22:00"}],
    "contactPoint": [{"@type": "ContactPoint", "telephone": "+84987576188", "contactType": "sales", "areaServed": "VN", "availableLanguage": "vi"},
                     {"@type": "ContactPoint", "telephone": "+84968187531", "contactType": "sales", "areaServed": "VN", "availableLanguage": "vi"}],
    "areaServed": "Tuyên Quang",
    "sameAs": ["https://www.facebook.com/cameragiamsatmanhoanh", "https://www.google.com/maps/place/?q=place_id:ChIJjRUtEgCtNDER9FW8hByg1TY"]}

def card(it):
    pr = ("Giá tham khảo: " + vnd(it["price"])) if it["price"] else "Liên hệ xác nhận"
    im = f'<img src="{E(it["img"])}" alt="{E(it["name"])}" loading="lazy">' if it["img"] else ""
    return f'<a class="card" href="/sp/{it["slug"]}/">{im}<b>{E(it["name"])}</b><span>{pr}</span></a>'

import hashlib
# Dấu vân tay nội dung chính của từng trang: chỉ khi nội dung chính đổi thì lastmod mới đổi.
FP = {}
def fp(*parts): return hashlib.sha1("\x1f".join(parts).encode("utf-8")).hexdigest()[:12]

def write(rel, txt):
    p = os.path.join(OUT, rel); os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8").write(txt)

# ---- chép toàn bộ web gốc sang _site ----
if os.path.exists(OUT): shutil.rmtree(OUT)
shutil.copytree(ROOT, OUT, ignore=shutil.ignore_patterns(".git", ".github", "_site", "tools", "*.py"))

# Tiêu đề sản phẩm: cắt gọn khi quá dài, nhưng không để hai trang trùng tiêu đề (thêm model hoặc mã sản phẩm).
def base_title(it):
    t = f"{it['name']} | Thông tin sản phẩm tại Tuyên Quang – Mạnh Oanh"
    return t if len(t) <= 95 else f"{it['name'][:70]}… | Mạnh Oanh Tuyên Quang"
_tc = collections.Counter(base_title(x) for x in items)
TITLES = {}
for x in items:
    t = base_title(x)
    if _tc[t] > 1:
        tag = x["mpn"] if x.get("mpn") and x["mpn"].lower() not in x["name"].lower() else x["key"]
        t = f"{x['name'][:60]}… ({tag}) | Mạnh Oanh" if len(x["name"]) > 60 else f"{x['name']} ({tag}) | Mạnh Oanh Tuyên Quang"
    TITLES[x["key"]] = t
_tc2 = collections.Counter(TITLES.values())
for x in items:  # vẫn trùng (cùng model) thì dùng mã sản phẩm, luôn duy nhất
    if _tc2[TITLES[x["key"]]] > 1:
        TITLES[x["key"]] = f"{x['name'][:60]}… ({x['key']}) | Mạnh Oanh" if len(x["name"]) > 60 else f"{x['name']} ({x['key']}) | Mạnh Oanh Tuyên Quang"

for it in items:
    lst = groups[(it["sec"], it["group"])]
    idx = lst.index(it); rel = (lst[idx + 1:] + lst[:idx])[:8]
    pr_txt = vnd(it["price"]) if it["price"] else "Liên hệ"
    first = next((s for s in it["specs"] if len(s) > 20), "")
    desc = f"{it['name']} – {('giá tham khảo ' + pr_txt) if it['price'] else 'liên hệ xác nhận giá'} tại Mạnh Oanh Tuyên Quang. {first}"[:300]
    title = TITLES[it["key"]]
    specs = "".join(f"<li>{E(s)}</li>" for s in it["specs"][:80]) or "<li>Gọi hoặc Zalo để được tư vấn thông số chi tiết.</li>"
    seo = SEO_OVERRIDES.get(it["key"], {})
    seo_html = ""
    if seo:
        notes_html = "".join(f"<li>{E(x)}</li>" for x in seo.get("notes", []))
        faq_html = "".join(f"<h3>{E(q)}</h3><p>{E(a)}</p>" for q, a in seo.get("faq", []))
        seo_html = ('<section class="seo-detail"><h2>Thông tin tư vấn riêng cho ' + E(it["name"]) + '</h2><p>' + E(seo.get("intro", "")) + '</p><h3>Điểm cần kiểm tra trước khi mua</h3><ul class="sp">' + notes_html + '</ul><h2>Câu hỏi thường gặp</h2>' + faq_html + '<p class="note">Thông tin và giá cần được Mạnh Oanh xác nhận theo model, phiên bản và tình trạng hàng tại thời điểm đặt mua.</p></section>')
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
<div class="note">{" · ".join(x for x in [("Thương hiệu: " + E(it["brand"])) if it["brand"] else "", ("Model: " + E(it["mpn"])) if it["mpn"] else "", ("Bảo hành: " + str(it["warranty"]) + " tháng") if it["warranty"] else "", "Mã: " + it["key"]] if x)}</div>
<div class="price">Giá tham khảo: {pr_txt}{old}</div><div class="note">Giá và tình trạng hàng cần được Mạnh Oanh xác nhận trước khi đặt mua.</div>{note}
<div class="acts"><a class="btn red" href="tel:{PHONE}">Gọi 0987 576 188</a><a class="btn zalo" href="https://zalo.me/{PHONE}" target="_blank" rel="noopener">Nhắn Zalo</a>
<a class="btn line" href="{it['cat_url']}">Xem trên trang chủ</a></div>
<p class="note">Bán và lắp đặt tận nơi tại Tuyên Quang. Cửa hàng: Số 38 Quang Trung, P. Minh Xuân. Gửi link trang này qua Zalo {PHONE} để được báo giá nhanh.</p>
{var}<h2>Thông số kỹ thuật, tính năng</h2><ul class="sp">{specs}</ul></div></div>
{seo_html}
<h2>Sản phẩm cùng loại</h2><div class="grid">{''.join(card(x) for x in rel)}</div>"""
    prod = {"@context": "https://schema.org", "@type": "Product", "@id": it["url"] + "#sp", "name": it["name"],
            "description": " ".join(it["specs"][:6])[:1000] or it["name"], "sku": it["key"], "category": it["sec"] + " > " + it["group"], "url": it["url"]}
    if it["brand"]: prod["brand"] = {"@type": "Brand", "name": it["brand"]}
    if it["mpn"]: prod["mpn"] = it["mpn"]
    if it["img"]: prod["image"] = [it["img"]]
    if it["price"]:
        # Không ghi tình trạng kho: chưa có dữ liệu tồn kho thực tế (KiotViet chưa kết nối)
        prod["offers"] = {"@type": "Offer", "price": it["price"], "priceCurrency": "VND", "itemCondition": "https://schema.org/" + ("UsedCondition" if it.get("used") else "NewCondition"),
                          "url": it["url"], "seller": {"@id": BIZ_ID}}
        if it["warranty"]:
            prod["offers"]["warranty"] = {"@type": "WarrantyPromise", "durationOfWarranty": {"@type": "QuantitativeValue", "value": it["warranty"], "unitCode": "MON"}}
    crumb = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Trang chủ", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": it["group"], "item": it["cat_url"]},
        {"@type": "ListItem", "position": 3, "name": it["name"], "item": it["url"]}]}
    FP[it["url"]] = fp(title, desc, it["img"], body.split("<h2>Sản phẩm cùng loại</h2>")[0], json.dumps(prod, ensure_ascii=False, sort_keys=True))
    write(f"sp/{it['slug']}/index.html", page(title, desc, it["url"], body, it["img"], [prod, crumb, BUSINESS]))

# ---- trang danh mục ----
cats_html = []
for (sec, g), lst in groups.items():
    gs = lst[0]["cat_slug"]; url = f"{SITE}/danh-muc/{gs}/"
    title = f"{g} tại Tuyên Quang – {len(lst)} sản phẩm | Mạnh Oanh"
    desc = f"Danh mục {g} của Mạnh Oanh tại Tuyên Quang gồm {len(lst)} mã trong dữ liệu website. Vui lòng liên hệ để xác nhận model, giá và tình trạng hàng hiện tại."
    body = f"""<div class="crumb"><a href="/">Trang chủ</a> › <a href="/danh-muc/">Danh mục</a> › {E(g)}</div>
<h1>{E(g)} tại Tuyên Quang</h1><p class="note">{E(sec)} · {len(lst)} mã trong danh mục tham khảo trên website; đây không phải số tồn kho. Bấm vào sản phẩm để xem thông số và giá tham khảo. Gọi/Zalo <a href="tel:{PHONE}">0987 576 188</a> để được tư vấn.</p>
<div class="grid">{''.join(card(x) for x in lst)}</div>"""
    cat_ld = [{"@context": "https://schema.org", "@type": "CollectionPage", "name": f"{g} tại Tuyên Quang", "description": desc, "url": url, "inLanguage": "vi-VN",
               "isPartOf": {"@type": "WebSite", "name": "Mạnh Oanh", "url": SITE + "/"}, "about": {"@id": BIZ_ID},
               "mainEntity": {"@type": "ItemList", "numberOfItems": len(lst), "itemListElement": [
                   {"@type": "ListItem", "position": i + 1, "url": x["url"], "name": x["name"]} for i, x in enumerate(lst[:30])]}},
              {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
                   {"@type": "ListItem", "position": 1, "name": "Trang chủ", "item": SITE + "/"},
                   {"@type": "ListItem", "position": 2, "name": "Danh mục", "item": SITE + "/danh-muc/"},
                   {"@type": "ListItem", "position": 3, "name": g, "item": url}]}]
    write(f"danh-muc/{gs}/index.html", page(title, desc, url, body, ld=cat_ld))
    cats_html.append((sec, g, gs, len(lst)))
body = '<h1>Danh mục sản phẩm Mạnh Oanh Tuyên Quang</h1>'
for sec in dict.fromkeys(c[0] for c in cats_html):
    body += f"<h2>{E(sec)}</h2><ul>" + "".join(f'<li><a href="/danh-muc/{c[2]}/">{E(c[1])}</a> ({c[3]})</li>' for c in cats_html if c[0] == sec) + "</ul>"
DM_DESC = "Toàn bộ danh mục sản phẩm của Mạnh Oanh Tuyên Quang: camera, máy in, phụ kiện, camera ô tô, điện mặt trời."
write("danh-muc/index.html", page("Danh mục sản phẩm | Mạnh Oanh Tuyên Quang", DM_DESC, SITE + "/danh-muc/", body, ld=[
    {"@context": "https://schema.org", "@type": "CollectionPage", "name": "Danh mục sản phẩm Mạnh Oanh Tuyên Quang", "description": DM_DESC, "url": SITE + "/danh-muc/", "inLanguage": "vi-VN",
     "isPartOf": {"@type": "WebSite", "name": "Mạnh Oanh", "url": SITE + "/"}, "about": {"@id": BIZ_ID},
     "hasPart": [{"@type": "CollectionPage", "name": c[1], "url": f"{SITE}/danh-muc/{c[2]}/"} for c in cats_html]},
    {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Trang chủ", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": "Danh mục", "item": SITE + "/danh-muc/"}]}]))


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
        mi = re.fullmatch(r"!\[(.+?)\]\((/[^)\s]+)\)", l)
        if mi:
            out.append(f'<figure style="margin:16px 0"><img src="{E(mi.group(2))}" alt="{E(mi.group(1))}" loading="lazy" style="max-width:100%;height:auto;border-radius:10px"><figcaption class="note">{E(mi.group(1))}</figcaption></figure>'); i += 1; continue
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
        while i < len(lines) and lines[i].strip() and not re.match(r"(## |\||- |\d+\. |!\[)", lines[i]):
            para.append(lines[i].strip()); i += 1
        out.append(f"<p>{inline(' '.join(para))}</p>")
    return "\n".join(out)

arts = []
AD = os.path.join(ROOT, "tools", "bai-viet")
# Ngày đăng/sửa thật của từng bài (không dùng ngày build). Bài mới chưa có trong ngay.json thì lấy ngày build.
_np = os.path.join(AD, "ngay.json")
LM_PATH = os.path.join(ROOT, "tools", "lastmod.json")
try: LM_OLD = json.load(open(LM_PATH, encoding="utf-8"))
except Exception: LM_OLD = {}
NGAY = json.load(open(_np, encoding="utf-8")) if os.path.exists(_np) else {}
ART_LASTMOD = {}
ART_DANG = {}
if os.path.isdir(AD):
    for f in sorted(os.listdir(AD)):
        if not f.endswith(".md"): continue
        head, body_md = open(os.path.join(AD, f), encoding="utf-8").read().split("\n---\n", 1)
        meta = dict(x.split(": ", 1) for x in head.strip().split("\n"))
        _sl = re.sub(r"^\d+-", "", f[:-3]); _ng = NGAY.get(_sl)
        if not _ng:  # bài chưa ghi ngày: giữ ngày lần đầu xuất hiện; chỉ đổi ngày sửa khi nội dung bài đổi
            _o = LM_OLD.get(f"/tu-van/{_sl}/", [])
            _f = fp(head, body_md)
            _d = _o[2] if len(_o) > 2 else TODAY
            _ng = {"dang": _d, "sua": (_o[1] if _o and _o[0] == _f else TODAY), "fp": _f}
        arts.append(dict(dang=_ng["dang"], sua=_ng.get("sua", _ng["dang"]), fp=_ng.get("fp"),
                         slug=_sl, title=meta["title"], desc=meta["desc"],
                         cats=[c.strip() for c in meta.get("cats", "").split(",") if c.strip()], body=md(body_md),
                         img=(re.search(r"^!\[.+?\]\((/[^)\s]+)\)", body_md, re.M) or [None, None])[1]))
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
<article class="art"><h1>{E(a['title'])}</h1><div class="note">Mạnh Oanh Tuyên Quang · Đăng ngày {datetime.date.fromisoformat(a['dang']).strftime('%d/%m/%Y')}{(' · Cập nhật ' + datetime.date.fromisoformat(a['sua']).strftime('%d/%m/%Y')) if a['sua'] != a['dang'] else ''}</div>
{a['body']}
<div class="cta"><b>Cần tư vấn hoặc báo giá?</b><br>Gọi <a href="tel:{PHONE}">0987 576 188</a> hoặc <a href="https://zalo.me/{PHONE}" target="_blank" rel="noopener">nhắn Zalo</a>. Cửa hàng Số 38 Quang Trung, P. Minh Xuân, Tuyên Quang, mở cửa 7:30–22:00.</div>
<p class="note">Xem danh mục: {catl}</p></article>
<h2>Sản phẩm liên quan</h2><div class="grid">{''.join(card(x) for x in rel)}</div>
<h2>Bài tư vấn khác</h2><ul>{others}</ul>"""
    ART_LASTMOD[url] = a["sua"]
    if a["fp"]: FP[url] = a["fp"]; ART_DANG[url] = a["dang"]
    ld = [{"@context": "https://schema.org", "@type": "Article", "headline": a["title"], "description": a["desc"],
           "datePublished": a["dang"], "dateModified": a["sua"], "author": ORG, "publisher": ORG, "mainEntityOfPage": url,
           "image": SITE + (a["img"] or "/mat-tien-manh-oanh.jpg"), "inLanguage": "vi"},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": "Trang chủ", "item": SITE + "/"},
              {"@type": "ListItem", "position": 2, "name": "Tư vấn", "item": SITE + "/tu-van/"},
              {"@type": "ListItem", "position": 3, "name": a["title"], "item": url}]}]
    write(f"tu-van/{a['slug']}/index.html", page(a["title"] + " | Mạnh Oanh", a["desc"], url, body, (SITE + a["img"]) if a["img"] else "", ld).replace('content="product"', 'content="article"'))
if arts:
    lst = "".join(f'<li><a href="/tu-van/{a["slug"]}/"><b>{E(a["title"])}</b></a><br><span class="note">{E(a["desc"])}</span></li>' for a in arts)
    write("tu-van/index.html", page("Tin tức, tư vấn chọn thiết bị | Mạnh Oanh Tuyên Quang",
          "Bài tư vấn của Mạnh Oanh Tuyên Quang: điện mặt trời, camera giám sát, máy in, máy chiếu, định vị GPS.", SITE + "/tu-van/",
          f'<div class="crumb"><a href="/">Trang chủ</a> › Tin tức</div><h1>Tin tức, tư vấn chọn thiết bị</h1><ul class="sp" style="font-size:16px">{lst}</ul>', "", [
          {"@context": "https://schema.org", "@type": "CollectionPage", "name": "Tin tức, tư vấn chọn thiết bị", "url": SITE + "/tu-van/", "inLanguage": "vi-VN",
           "isPartOf": {"@type": "WebSite", "name": "Mạnh Oanh", "url": SITE + "/"}, "about": {"@id": BIZ_ID},
           "hasPart": [{"@type": "Article", "headline": a["title"], "url": f"{SITE}/tu-van/{a['slug']}/"} for a in arts]},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": "Trang chủ", "item": SITE + "/"},
              {"@type": "ListItem", "position": 2, "name": "Tư vấn", "item": SITE + "/tu-van/"}]}]))
    cards = "".join(f'<a class="tv-card" href="/tu-van/{a["slug"]}/"><b>{E(a["title"])}</b><span>{E(a["desc"][:120])}…</span></a>' for a in arts)
    ip = os.path.join(OUT, "index.html"); h = open(ip, encoding="utf-8").read()
    sec = f"""<section id="tu-van"><div class="wrap"><div class="sec-head"><h2>Tin tức, tư vấn</h2><p>Thông tin mới và kinh nghiệm chọn thiết bị từ kỹ thuật Mạnh Oanh. <a href="/tu-van/">Xem tất cả bài viết</a></p></div>
<style>.tv-grid{{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}}.tv-card{{display:block;background:#fff;border:1px solid #eee;border-radius:14px;padding:16px;text-decoration:none;color:inherit}}.tv-card b{{display:block;color:#c8102e;margin-bottom:6px;line-height:1.35}}.tv-card span{{font-size:14px;color:#666}}@media(max-width:860px){{.tv-grid{{grid-template-columns:1fr}}}}</style>
<div class="tv-grid">{cards}</div></div></section>"""
    open(ip, "w", encoding="utf-8").write(h.replace("<!--TU-VAN-->", sec))


# ---- trang giới thiệu + 6 trang địa phương (SEO Tuyên Quang) ----
HUBS = [
 ("may-tinh-tuyen-quang", "Máy tính Tuyên Quang – PC, laptop, linh kiện",
  "Máy tính Tuyên Quang tại cửa hàng Mạnh Oanh, 38 Quang Trung: PC lắp ráp, laptop, màn hình, linh kiện, thiết bị mạng. Gọi/Zalo 0987 576 188 tư vấn cấu hình.",
  ["Tư vấn lựa chọn PC và laptop theo mục đích văn phòng, học tập, đồ họa hoặc gaming.", "Cung cấp máy tính lắp ráp, màn hình, linh kiện và thiết bị mạng theo danh mục.", "Trao đổi nhu cầu nâng cấp SSD, RAM hoặc thay thế linh kiện tương thích.", "Hỗ trợ tư vấn cấu hình cho cá nhân, cửa hàng, cơ quan và doanh nghiệp."],
  lambda it: it["sec"] == "Máy tính, linh kiện" or it["group"] in ("Máy tính, linh kiện, mạng", "Thiết bị mạng", "Card mạng, Bluetooth", "Bộ chia, hub", "Cáp mạng, phụ kiện", "Phần mềm"),
  ["lap-rap-may-tinh-pc-tuyen-quang", "chon-card-do-hoa-rtx-5060-5070", "chon-laptop-van-phong-hoc-tap", "chon-man-hinh-may-tinh", "nang-cap-ssd-ram-may-tinh-cu", "chon-nguon-may-tinh-psu", "thiet-bi-mang-wifi-gia-dinh-cua-hang", "phan-mem-ban-quyen-windows-office", "cai-driver-may-tinh-windows", "tai-cai-zalo-pc-may-tinh", "ultraviewer-dieu-khien-may-tinh-tu-xa"]),
 ("camera-giam-sat-tuyen-quang", "Camera giám sát tại Tuyên Quang – lắp đặt tận nơi",
  "Danh mục camera Dahua, Hikvision, Imou, Ezviz, đầu ghi và thiết bị mạng tại Mạnh Oanh. Liên hệ để trao đổi nhu cầu, kiểm tra model và xác nhận phương án lắp đặt. Gọi/Zalo 0987 576 188.",
  ["Khảo sát miễn phí, tư vấn vị trí đặt camera cho nhà ở, cửa hàng, nhà xưởng.", "Lắp camera Wi-Fi hoặc hệ camera có dây kèm đầu ghi, đi dây gọn.", "Cài đặt xem trực tiếp, xem lại qua điện thoại cho cả gia đình.", "Bảo hành, sửa chữa, nâng cấp hệ thống camera có sẵn."],
  lambda it: it["sec"] == "Camera giám sát" and it["group"] not in ("Máy in Pantum", "Thiết bị mạng"),
  ["lap-camera-giam-sat-gia-dinh-tuyen-quang", "sua-camera-hong-nguon-dau-ghi-km7-tuyen-quang-ha-giang", "camera-wifi-hay-camera-co-day-dau-ghi", "camera-hikvision-ezviz-imou-dahua-chon-hang-nao", "camera-wifi-trong-nha-ngoai-troi", "o-cung-dau-ghi-luu-duoc-bao-nhieu-ngay"]),
 ("may-in-tuyen-quang", "Máy in, mực in, thiết bị văn phòng tại Tuyên Quang",
  "Danh mục máy in laser, máy in đa chức năng, mực in, hộp mực, máy scan, máy chiếu và thiết bị văn phòng tại Mạnh Oanh. Liên hệ để xác nhận model, giá và tình trạng hàng. Gọi/Zalo 0987 576 188.",
  ["Bán máy in văn phòng, máy in màu, máy in hóa đơn, máy in tem nhãn.", "Hộp mực, mực in và linh kiện máy in theo danh mục.", "Máy scan, máy chiếu, màn chiếu, máy chấm công cho cơ quan, trường học.", "Tư vấn chọn máy in theo nhu cầu, có xuất hóa đơn VAT."],
  lambda it: it["group"] in ("Máy in", "Máy in Pantum", "Mực in, hộp mực", "Linh kiện máy in", "Máy scan", "Máy chiếu, màn chiếu", "Chấm công, mã vạch", "Máy văn phòng khác"),
  ["chon-may-in-van-phong", "muc-in-chinh-hang-hay-tuong-thich", "chon-may-chieu-phong-hop-lop-hoc"]),
 ("dinh-vi-o-to-tuyen-quang", "Định vị ô tô, camera hành trình tại Tuyên Quang",
  "Danh mục định vị GPS, camera hành trình, camera giám sát ô tô, camera lùi và phụ kiện tại Mạnh Oanh. Liên hệ để xác nhận thiết bị phù hợp phương tiện và phương án lắp đặt.",
  ["Lắp định vị GPS chống trộm, theo dõi xe qua điện thoại.", "Camera hành trình trước – sau, camera lùi, màn hình ô tô.", "Thiết bị giám sát hành trình, camera ghi hình người lái cho xe kinh doanh vận tải.", "Lắp đặt kín đáo, gọn gàng, cài app và hướng dẫn tại chỗ."],
  lambda it: it["sec"] == "Camera ô tô, định vị",
  ["dinh-vi-gps-o-to-xe-may", "camera-hanh-trinh-xe-kinh-doanh-van-tai"]),
 ("dien-nang-luong-mat-troi-tuyen-quang", "Điện năng lượng mặt trời tại Tuyên Quang",
  "Danh mục tấm pin mặt trời, inverter hòa lưới, inverter hybrid, pin lưu trữ lithium và phụ kiện tại Mạnh Oanh. Phương án hệ thống và chi phí cần được xác định theo nhu cầu điện và điều kiện công trình.",
  ["Khảo sát mái, tính công suất theo hóa đơn tiền điện, miễn phí.", "Hệ hòa lưới và hệ hybrid có pin lưu trữ cho gia đình, cửa hàng, nhà xưởng.", "Hỗ trợ hồ sơ thông báo với điện lực theo quy định hiện hành.", "Bảo hành, bảo trì, cài app theo dõi sản lượng trên điện thoại."],
  lambda it: it["sec"] == "Điện năng lượng mặt trời",
  ["ho-tro-lap-dien-mat-troi-mai-nha-tuyen-quang-2027-2030", "lap-dien-mat-troi-ap-mai-tuyen-quang", "dien-mat-troi-hoa-luoi-hay-hybrid", "cach-tinh-cong-suat-dien-mat-troi-theo-hoa-don", "chon-pin-luu-tru-lithium"]),
 ("cap-mang-tuyen-quang", "Cáp mạng Tuyên Quang – Cat5e, Cat6, Cat6A và cáp camera",
  "Mạnh Oanh là đại lý cáp mạng Việt Hàn tại Tuyên Quang, phân phối LS-DVH, CAVIHAN và LEAD CABLE: Cat5e, Cat6, Cat6E, Cat6A, cáp camera và cáp ngoài trời. Model Việt Hàn công bố ruột dẫn đồng nguyên chất; một số cáp FTP có sợi tiếp mát CCA. Bán buôn, bán lẻ, giao hàng Tuyên Quang và tỉnh lân cận.",
  ["Tư vấn cáp mạng theo chuẩn Cat5e, Cat6, Cat6A và yêu cầu của từng công trình.", "Có lựa chọn cáp lõi đồng nguyên chất và CCA; kiểm tra đúng vật liệu lõi theo từng mã hàng.", "Tư vấn quy cách cuộn 100m, thùng 305m và phương án cấp hàng theo khối lượng thi công.", "Phục vụ khách mua lẻ, thợ thi công, cửa hàng, đại lý và đơn vị triển khai camera – mạng LAN.", "Giao hàng tại Tuyên Quang và các tỉnh lân cận; trao đổi trước về số lượng và lịch giao."],
  lambda it: (it["key"].startswith("pk-") and re.search(r"\bcáp mạng\b", it["name"], re.I)) or it["key"].startswith("vh-"),
  ["chon-cap-mang-cat5e-cat6-cat6a"]),
 ("the-nho-tuyen-quang", "Thẻ nhớ Tuyên Quang – mua thẻ nhớ microSD HIKSEMI, SanDisk",
  "Mua thẻ nhớ ở Tuyên Quang: thẻ microSD HIKSEMI 32GB, 64GB, 128GB, SanDisk Ultra 64GB, 256GB, TeamGroup 64GB, CUSU 64GB cho camera Wi-Fi, camera hành trình, điện thoại tại Mạnh Oanh, Số 38 Quang Trung. Gọi/Zalo 0987 576 188 hỏi giá.",
  ["Thẻ nhớ microSD HIKSEMI NEO 32GB, 64GB, 128GB, SanDisk Ultra 64GB, 256GB, TeamGroup 64GB, CUSU M10 64GB.", "Tư vấn chọn dung lượng thẻ nhớ cho camera Wi-Fi, camera hành trình, điện thoại.", "Mua trực tiếp tại cửa hàng Số 38 đường Quang Trung, phường Minh Xuân, mở cửa 7h30–22h.", "Gọi/Zalo 0987 576 188 để hỏi giá và tình trạng hàng, giao hàng tại Tuyên Quang."],
  lambda it: it["key"].startswith("tn-") and it["group"] == "Thẻ nhớ microSD",
  ["chon-the-nho-camera-dien-thoai", "o-cung-dau-ghi-luu-duoc-bao-nhieu-ngay", "camera-wifi-trong-nha-ngoai-troi", "camera-hanh-trinh-xe-kinh-doanh-van-tai"]),
 ("the-nho-o-cung-tuyen-quang", "Ổ cứng, thẻ nhớ, thiết bị lưu trữ tại Tuyên Quang",
  "Ổ cứng SSD, HDD, ổ cứng chuyên dụng cho camera, thẻ nhớ microSD và phụ kiện lưu trữ tại Tuyên Quang. Gọi/Zalo 0987 576 188 để hỏi mẫu và giá.",
  ["Ổ cứng SSD, HDD cho máy tính và đầu ghi camera.", "Tư vấn dung lượng lưu trữ cho hệ camera giám sát.", "Thẻ nhớ microSD HIKSEMI, SanDisk, TeamGroup, CUSU cho camera, điện thoại: xem trang Thẻ nhớ Tuyên Quang.", "Cài đặt, sao chép dữ liệu khi nâng cấp ổ cứng."],
  lambda it: bool(re.search(r"\b(SSD|HDD|ổ cứng|thẻ nhớ|micro ?sd|USB 3|flash)\b", it["name"], re.I)) or it["group"] == "Phụ kiện thẻ nhớ, ổ cứng" or it["group"] == "Phụ kiện, thẻ nhớ, ổ cứng",
  ["chon-the-nho-camera-dien-thoai", "o-cung-dau-ghi-luu-duoc-bao-nhieu-ngay"]),
]
MT_FAQ = [
    ("Mua máy tính ở đâu tại Tuyên Quang?", "Có thể mua tại cửa hàng Mạnh Oanh, Số 38 đường Quang Trung, phường Minh Xuân, tỉnh Tuyên Quang, mở cửa 7:30–22:00 hằng ngày. Gọi hoặc Zalo 0987 576 188 để được tư vấn trước khi đến."),
    ("Mạnh Oanh có lắp ráp PC theo yêu cầu không?", "Có. Mạnh Oanh tư vấn và lắp ráp máy tính để bàn theo nhu cầu văn phòng, học tập, kế toán, đồ họa hoặc gaming, giá báo theo linh kiện tại thời điểm mua."),
    ("Giá trên website có phải giá bán cuối cùng không?", "Giá trên website là giá tham khảo. Giá bán, cấu hình và tình trạng hàng được Mạnh Oanh xác nhận khi khách liên hệ hoặc đến cửa hàng."),
    ("Mạnh Oanh có xuất hóa đơn VAT không?", "Có. Công ty TNHH Thiết Bị Công Nghệ Mạnh Oanh (MST 5000827751) xuất hóa đơn VAT cho cá nhân, cơ quan và doanh nghiệp."),
    ("Có nâng cấp SSD, RAM cho máy tính cũ không?", "Có. Mạnh Oanh tư vấn và cung cấp SSD, RAM tương thích để nâng cấp máy tính, laptop đang dùng; nên mang máy đến cửa hàng để kiểm tra khả năng nâng cấp."),
    ("Mạnh Oanh có giao hàng không?", "Mạnh Oanh giao hàng tại Tuyên Quang và các tỉnh lân cận; phí và thời gian giao được xác nhận theo địa chỉ và đơn hàng."),
]
art_by = {a["slug"]: a for a in arts}
hub_links = []
for slug_, h1, desc_, svc, pick, art_slugs in HUBS:
    url = f"{SITE}/{slug_}/"
    lst = [it for it in items if pick(it)]
    feat = sorted(lst, key=lambda x: (not x["key"].startswith(("oc-", "tn-")), not x["price"], not x["img"]))[:16]  # hàng có ảnh chụp thật tại cửa hàng lên trước
    cats = {}
    for it in lst: cats.setdefault((it["cat_slug"], it["group"]), 0); cats[(it["cat_slug"], it["group"])] += 1
    catl = "".join(f'<li><a href="/danh-muc/{c}/">{E(g)}</a> ({n} sản phẩm)</li>' for (c, g), n in sorted(cats.items(), key=lambda x: -x[1]))
    artl = "".join(f'<li><a href="/tu-van/{a}/">{E(art_by[a]["title"])}</a></li>' for a in art_slugs if a in art_by)
    body = f"""<div class="crumb"><a href="/">Trang chủ</a> › {E(h1)}</div>
<h1>{E(h1)}</h1><p>{E(desc_)}</p>
<div class="acts"><a class="btn red" href="tel:{PHONE}">Gọi 0987 576 188</a><a class="btn zalo" href="https://zalo.me/{PHONE}" target="_blank" rel="noopener">Nhắn Zalo</a><a class="btn line" href="/gioi-thieu/">Về Mạnh Oanh</a></div>
<h2>Dịch vụ của Mạnh Oanh</h2><ul class="sp">{"".join(f"<li>{E(x)}</li>" for x in svc)}</ul>{'<p>Xem toàn bộ sản phẩm và ưu đãi tại <a href="/">cửa hàng máy tính Tuyên Quang Mạnh Oanh</a>.</p>' if slug_ == "may-tinh-tuyen-quang" else ''}
<h2>Danh mục sản phẩm</h2><ul class="sp">{catl}</ul>
<h2>Sản phẩm tiêu biểu</h2><div class="grid">{"".join(card(x) for x in feat)}</div>
{('<h2>Bài tư vấn liên quan</h2><ul class="sp">' + artl + '</ul>') if artl else ''}
<h2>Địa chỉ cửa hàng</h2><p>Công ty TNHH Thiết Bị Công Nghệ Mạnh Oanh · Số 38 đường Quang Trung, phường Minh Xuân, tỉnh Tuyên Quang · Mở cửa 7:30–22:00 hằng ngày · Điện thoại/Zalo <a href="tel:{PHONE}">0987 576 188</a>, <a href="tel:{PHONE2}">0968 187 531</a> · <a href="https://www.google.com/maps/place/?q=place_id:ChIJjRUtEgCtNDER9FW8hByg1TY" target="_blank" rel="noopener">Chỉ đường Google Maps</a></p>"""
    if slug_ == "may-tinh-tuyen-quang":
        mt_faq = MT_FAQ
        cmap = {}
        for (c, g), n in cats.items(): cmap.setdefault(c, (g, n))
        def mt_links(slugs):
            return "".join(f'<li><a href="/danh-muc/{c}/">{E(cmap[c][0])}</a> ({cmap[c][1]} sản phẩm)</li>' for c in slugs if c in cmap)
        groups_mt = [("Máy tính để bàn, PC lắp ráp", ["may-tinh-lap-rap-pc"]),
                     ("Laptop, máy tính mini", ["laptop-may-tinh-mini"]),
                     ("Màn hình máy tính", ["man-hinh-may-tinh", "ban-ghe-gia-treo-man-hinh"]),
                     ("CPU, RAM, Mainboard", ["cpu", "ram", "mainboard"]),
                     ("Ổ cứng SSD, HDD", ["o-cung-ssd-hdd"]),
                     ("Card đồ họa", ["card-rtx-50-series", "card-rtx-30-20-series", "card-gtx-gt", "card-amd-radeon", "card-do-hoa-chuyen-dung"]),
                     ("Nguồn, vỏ case, tản nhiệt", ["nguon-may-tinh", "vo-case", "tan-nhiet"]),
                     ("Bàn phím, chuột, tai nghe", ["ban-phim-chuot-tai-nghe"]),
                     ("Thiết bị mạng và phụ kiện", ["thiet-bi-mang", "thiet-bi-mang-may-tinh-linh-kien", "card-mang-bluetooth", "cap-mang-phu-kien", "cap-usb-phu-kien"]),
                     ("Phần mềm bản quyền", ["phan-mem-ban-quyen", "phan-mem"])]
        used = {c for _, cs in groups_mt for c in cs}
        rest = [c for c in sorted(cmap, key=lambda c: -cmap[c][1]) if c not in used]
        if rest: groups_mt.append(("Danh mục khác", rest))
        grp_html = "".join(f"<h3>{E(g)}</h3><ul class=\"sp\">{mt_links(cs)}</ul>" for g, cs in groups_mt if mt_links(cs))
        n_pc = cmap.get("may-tinh-lap-rap-pc", ("", 0))[1]; n_lap = cmap.get("laptop-may-tinh-mini", ("", 0))[1]
        def al(s, txt): return f'<a href="/tu-van/{s}/">{E(txt)}</a>' if s in art_by else E(txt)
        body = f"""<div class="crumb"><a href="/">Trang chủ</a> › Máy tính Tuyên Quang</div>
<h1>Máy tính Tuyên Quang – Cửa hàng máy tính Mạnh Oanh</h1>
<p>Mạnh Oanh là cửa hàng máy tính tại Tuyên Quang của Công ty TNHH Thiết Bị Công Nghệ Mạnh Oanh, cung cấp PC lắp ráp, laptop, màn hình, linh kiện, SSD, thiết bị mạng và phần mềm bản quyền. Danh mục trên website hiện có {len(lst)} sản phẩm máy tính, linh kiện và thiết bị mạng; giá, cấu hình và tình trạng hàng được Mạnh Oanh xác nhận trước khi mua.</p>
<div class="acts"><a class="btn red" href="tel:{PHONE}">Gọi 0987 576 188</a><a class="btn zalo" href="https://zalo.me/{PHONE}" target="_blank" rel="noopener">Nhắn Zalo</a><a class="btn line" href="/gioi-thieu/">Về Mạnh Oanh</a></div>
<h2>Cửa hàng máy tính Mạnh Oanh tại Tuyên Quang</h2>
<figure style="margin:16px 0"><img src="/mat-tien-manh-oanh.jpg" alt="Mặt tiền cửa hàng máy tính Mạnh Oanh – Số 38 Quang Trung, Minh Xuân, Tuyên Quang" width="1400" height="1050" loading="lazy" style="width:100%;max-width:720px;height:auto;border-radius:12px"><figcaption>Cửa hàng Mạnh Oanh – Số 38 đường Quang Trung, phường Minh Xuân, Tuyên Quang.</figcaption></figure>
<p>Cửa hàng đặt tại Số 38 đường Quang Trung, phường Minh Xuân, tỉnh Tuyên Quang, mở cửa 7:30–22:00 tất cả các ngày trong tuần. Công ty có mã số thuế 5000827751, xuất hóa đơn VAT cho cá nhân, cơ quan và doanh nghiệp. Khách có thể đến xem hàng trực tiếp hoặc gọi, nhắn Zalo để được tư vấn trước.</p>
<h2>Dịch vụ của Mạnh Oanh</h2><ul class="sp">{"".join(f"<li>{E(x)}</li>" for x in svc)}</ul><p>Xem toàn bộ sản phẩm và ưu đãi tại <a href="/">cửa hàng máy tính Tuyên Quang Mạnh Oanh</a>.</p>
<h2>Các dòng máy tính và linh kiện đang kinh doanh</h2>
<p>Sản phẩm được chia theo nhóm để dễ tìm. Số lượng trong ngoặc là số sản phẩm đang có trên website.</p>
{grp_html}
<h3>Sản phẩm tiêu biểu</h3><div class="grid">{"".join(card(x) for x in feat)}</div>
<h2>Máy tính PC lắp ráp theo yêu cầu</h2>
<p>Mạnh Oanh tư vấn và lắp ráp máy tính để bàn theo nhu cầu sử dụng và ngân sách của từng khách. Danh mục <a href="/danh-muc/may-tinh-lap-rap-pc/">máy tính lắp ráp (PC)</a> hiện có {n_pc} cấu hình tham khảo.</p>
<ul class="sp"><li><b>Văn phòng, kế toán:</b> ưu tiên CPU ổn định, RAM đủ dùng và ổ SSD để mở Excel, phần mềm kế toán, trình duyệt nhanh.</li>
<li><b>Học tập:</b> cấu hình gọn, tiết kiệm điện, đủ cho học trực tuyến, soạn thảo và tra cứu.</li>
<li><b>Đồ họa:</b> cần CPU nhiều nhân, RAM lớn, card đồ họa và màn hình phù hợp phần mềm đang dùng.</li>
<li><b>Gaming:</b> chọn card đồ họa theo game và độ phân giải màn hình, kèm nguồn và tản nhiệt tương xứng.</li></ul>
<p>Tham khảo thêm: {al("lap-rap-may-tinh-pc-tuyen-quang", "lắp ráp máy tính PC tại Tuyên Quang")}, {al("chon-card-do-hoa-rtx-5060-5070", "chọn card đồ họa RTX 5060, 5070")}, {al("chon-nguon-may-tinh-psu", "chọn nguồn máy tính")}. Giá từng cấu hình được báo theo linh kiện tại thời điểm mua.</p>
<h2>Laptop tại Tuyên Quang</h2>
<p>Danh mục <a href="/danh-muc/laptop-may-tinh-mini/">laptop, máy tính mini</a> hiện có {n_lap} sản phẩm cho nhu cầu văn phòng, học tập và các nhu cầu khác. Trước khi chọn laptop, nên xác định phần mềm sẽ dùng, thời gian dùng pin cần thiết và kích thước màn hình. Xem {al("chon-laptop-van-phong-hoc-tap", "kinh nghiệm chọn laptop văn phòng, học tập")}.</p>
<h2>Linh kiện máy tính</h2>
<p>Mạnh Oanh cung cấp CPU, mainboard, RAM, ổ cứng SSD/HDD, card đồ họa, nguồn, vỏ case, tản nhiệt, màn hình và phụ kiện để lắp mới hoặc nâng cấp máy. Một số ổ cứng, thẻ nhớ có ảnh chụp thực tế tại cửa hàng trong mục sản phẩm tiêu biểu. Xem {al("chon-man-hinh-may-tinh", "cách chọn màn hình máy tính")} và trang <a href="/the-nho-o-cung-tuyen-quang/">ổ cứng, thiết bị lưu trữ Tuyên Quang</a>.</p>
<h2>Dịch vụ nâng cấp và hỗ trợ máy tính</h2>
<ul class="sp"><li>Tư vấn nâng cấp SSD, RAM cho máy tính, laptop đang dùng: {al("nang-cap-ssd-ram-may-tinh-cu", "nâng cấp SSD và RAM cho máy tính cũ")}.</li>
<li>Thay thế linh kiện tương thích khi lắp mới hoặc nâng cấp cấu hình.</li>
<li>Hướng dẫn cài driver và phần mềm: {al("cai-driver-may-tinh-windows", "cách cài driver máy tính Windows")}, {al("phan-mem-ban-quyen-windows-office", "phần mềm bản quyền Windows, Office")}.</li>
<li>Thiết bị mạng cho gia đình, cửa hàng: {al("thiet-bi-mang-wifi-gia-dinh-cua-hang", "chọn thiết bị mạng Wi-Fi")}.</li></ul>
<h2>Vì sao nên mua máy tính tại Mạnh Oanh?</h2>
<ul class="sp"><li>Cửa hàng có địa chỉ cố định tại Số 38 Quang Trung, mở cửa 7:30–22:00 hằng ngày, khách có thể đến xem hàng trực tiếp.</li>
<li>Doanh nghiệp có mã số thuế 5000827751, xuất hóa đơn VAT cho cơ quan, doanh nghiệp.</li>
<li>Danh mục {len(lst)} sản phẩm máy tính, linh kiện, thiết bị mạng có thông số trên từng trang sản phẩm.</li>
<li>Tư vấn theo đúng nhu cầu sử dụng, giá và tình trạng hàng được xác nhận trước khi mua.</li>
<li>Hỗ trợ qua điện thoại, Zalo: <a href="tel:{PHONE}">0987 576 188</a> và <a href="tel:{PHONE2}">0968 187 531</a>.</li></ul>
{('<h2>Bài tư vấn liên quan</h2><ul class="sp">' + artl + '</ul>') if artl else ''}
<h2>Địa chỉ mua máy tính tại Tuyên Quang</h2><p>Công ty TNHH Thiết Bị Công Nghệ Mạnh Oanh · Số 38 đường Quang Trung, phường Minh Xuân, tỉnh Tuyên Quang · Mở cửa 7:30–22:00 hằng ngày · Điện thoại/Zalo <a href="tel:{PHONE}">0987 576 188</a>, <a href="tel:{PHONE2}">0968 187 531</a> · <a href="https://www.google.com/maps/place/?q=place_id:ChIJjRUtEgCtNDER9FW8hByg1TY" target="_blank" rel="noopener">Chỉ đường Google Maps</a></p>
<h2>Câu hỏi thường gặp về máy tính tại Tuyên Quang</h2>
{"".join(f"<h3>{E(q)}</h3><p>{E(a)}</p>" for q, a in mt_faq)}"""
    if slug_ == "cap-mang-tuyen-quang":
        cat5 = [x for x in lst if re.search(r"\bcat[.\s]*5e\b", x["name"], re.I)]
        cat6a = [x for x in lst if re.search(r"\bcat[.\s]*6a\b", x["name"], re.I)]
        cat6 = [x for x in lst if re.search(r"\bcat[.\s]*6(?:e)?\b", x["name"], re.I) and not re.search(r"\bcat[.\s]*6a\b", x["name"], re.I)]
        cat78 = [x for x in lst if re.search(r"\bcat[.\s]*(7|8)\b", x["name"], re.I)]
        outdoor = [x for x in lst if "ngoài trời" in x["name"].lower()]
        body = f"""<div class="crumb"><a href="/">Trang chủ</a> › Cáp mạng Tuyên Quang</div>
<h1>Cáp mạng Tuyên Quang – Cat5e, Cat6, Cat6A, cáp ngoài trời và cáp camera</h1>
<p>Mạnh Oanh là đại lý phân phối cáp mạng Việt Hàn tại Tuyên Quang, cung cấp các thương hiệu LS-DVH, CAVIHAN và LEAD CABLE. Danh mục có Cat5e, Cat6, Cat6E, Cat6A, cáp FTP chống nhiễu, cáp Cat5e chuyên camera và cáp Cat6 ngoài trời có cường lực. Theo thông tin từng model do Việt Hàn công bố, ruột dẫn là đồng nguyên chất; một số mã FTP có sợi CCA làm dây tiếp mát, không phải ruột dẫn chính. Quy cách phổ biến trong các model đã kiểm tra là 305m/cuộn; vui lòng hỏi Mạnh Oanh về mã 100m và tồn kho thực tế.</p>
<div class="acts"><a class="btn red" href="tel:{PHONE}">Gọi báo giá sỉ</a><a class="btn zalo" href="https://zalo.me/{PHONE}" target="_blank" rel="noopener">Nhắn Zalo</a></div>
<h2>Danh mục cáp mạng</h2><ul class="sp">
<li><b>Cáp mạng Cat5e:</b> lựa chọn cho mạng LAN thông dụng và các hệ thống camera IP phù hợp với yêu cầu băng thông.</li>
<li><b>Cáp mạng Cat6:</b> lựa chọn cho hệ thống mạng cần băng thông cao hơn; kiểm tra cấu trúc lõi, vật liệu và chiều dài tuyến trước khi thi công.</li>
<li><b>Cáp mạng Cat6A:</b> tư vấn theo yêu cầu công trình; liên hệ để xác nhận mã hàng, cấu trúc chống nhiễu và tình trạng cung ứng.</li>
<li><b>Cáp mạng ngoài trời:</b> chọn loại có cấu tạo vỏ và khả năng bảo vệ phù hợp môi trường lắp đặt; cần xác nhận loại vỏ, chống UV/chống nước theo tài liệu sản phẩm.</li>
<li><b>Cáp mạng camera:</b> tư vấn theo loại camera, khoảng cách, phương án cấp nguồn/PoE và điều kiện đi dây thực tế.</li>
</ul>
<h2>Ruột dẫn đồng nguyên chất và cấu tạo chống nhiễu FTP</h2><p>Các model Việt Hàn trong danh mục nhà sản xuất công bố sử dụng ruột dẫn đồng nguyên chất LS Hàn Quốc và/hoặc SEI Thái Lan theo từng mã. Với một số mẫu FTP, nhà sản xuất liệt kê thêm sợi CCA làm dây tiếp mát, lớp băng nhôm chống nhiễu, màng PS và dầu Jelly chống ẩm. Cần phân biệt sợi tiếp mát CCA với 8 lõi dẫn tín hiệu bằng đồng. Mạnh Oanh tư vấn theo đúng mã sản phẩm, không gộp hai cấu tạo này thành cáp ruột CCA.</p>
<h2>Quy cách cuộn 100m và 305m</h2><p>Các model Việt Hàn đã đối chiếu trên trang nhà sản xuất chủ yếu đóng gói 305m/cuộn. Nếu công trình cần cuộn 100m, Mạnh Oanh sẽ xác nhận riêng theo mã và quy cách nhà sản xuất đang giao, không tự quy đổi hoặc ghi nhầm chiều dài.</p>
<h2>Cáp mạng Cat5e – Việt Hàn và các dòng tham khảo</h2><div class="grid">{"".join(card(x) for x in cat5)}</div>
<h2>Cáp mạng Cat6 và Cat6E</h2><div class="grid">{"".join(card(x) for x in cat6)}</div>
<h2>Cáp mạng Cat6A FTP</h2><div class="grid">{"".join(card(x) for x in cat6a)}</div>
{('<h2>Cáp mạng ngoài trời có cường lực</h2><div class="grid">' + ''.join(card(x) for x in outdoor) + '</div>') if outdoor else ''}
{('<h2>Cáp mạng Cat7, Cat8 và phụ kiện JASOZ</h2><div class="grid">' + ''.join(card(x) for x in cat78) + '</div>') if cat78 else ''}
<h2>Bán buôn, bán lẻ và giao hàng</h2><p>Mạnh Oanh phục vụ khách mua lẻ, thợ thi công camera – mạng, cửa hàng và đại lý. Khách mua số lượng hoặc lấy hàng thường xuyên có thể liên hệ để trao đổi chính sách giá buôn, chiết khấu theo số lượng và lịch giao. Giao hàng tại Tuyên Quang và các tỉnh lân cận; phí và thời gian giao được xác nhận theo địa chỉ, khối lượng và đơn vị vận chuyển.</p>
<h2>Câu hỏi thường gặp về cáp mạng</h2>
<h3>Nên chọn Cat5e hay Cat6 để lắp camera?</h3><p>Cần căn cứ chuẩn cổng mạng của camera, switch/NVR, yêu cầu PoE, chiều dài tuyến và khả năng mở rộng. Cat5e có thể đáp ứng nhiều hệ thống thông dụng; Cat6 phù hợp khi công trình yêu cầu băng thông và dự phòng cao hơn.</p>
<h3>Cáp đồng nguyên chất và CCA khác nhau thế nào?</h3><p>Đồng nguyên chất có điện trở thấp hơn CCA cùng tiết diện danh nghĩa. Cần đọc thông số vật liệu lõi và tiết diện thực tế trên từng mã sản phẩm; không nên chỉ dựa vào tên gọi chung.</p>
<h3>Mạnh Oanh có cáp cuộn 100m và 305m không?</h3><p>Mạnh Oanh tư vấn quy cách theo nhu cầu. Một số mã trong danh mục trực tuyến là thùng 305m; vui lòng liên hệ để xác nhận loại 100m, thương hiệu và tồn hàng hiện tại.</p>
<h3>Có bán buôn cho thợ và đại lý không?</h3><p>Có. Mạnh Oanh tiếp nhận nhu cầu bán buôn và bán lẻ; chính sách giá được trao đổi theo mã hàng, số lượng và tần suất lấy hàng.</p>
<h2>Liên hệ Mạnh Oanh</h2><p>Công ty TNHH Thiết Bị Công Nghệ Mạnh Oanh · Số 38 đường Quang Trung, phường Minh Xuân, tỉnh Tuyên Quang. Gọi/Zalo <a href="tel:{PHONE}">0987 576 188</a> hoặc <a href="tel:{PHONE2}">0968 187 531</a>. Giao hàng tại Tuyên Quang và các tỉnh lân cận.</p>"""
    ld = [BUSINESS, {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": "Trang chủ", "item": SITE + "/"},
              {"@type": "ListItem", "position": 2, "name": h1, "item": url}]},
          {"@context": "https://schema.org", "@type": "ItemList", "name": h1, "itemListElement": [
              {"@type": "ListItem", "position": i + 1, "url": x["url"], "name": x["name"]} for i, x in enumerate(feat)]}]
    if slug_ == "may-tinh-tuyen-quang":
        ld += [{"@context": "https://schema.org", "@type": "CollectionPage", "name": "Máy tính Tuyên Quang – Cửa hàng máy tính Mạnh Oanh", "description": desc_, "url": url, "inLanguage": "vi-VN",
                "isPartOf": {"@type": "WebSite", "name": "Mạnh Oanh", "url": SITE + "/"}, "about": {"@id": BIZ_ID}, "primaryImageOfPage": SITE + "/mat-tien-manh-oanh.jpg"},
               {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
                   {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in MT_FAQ]}]
    if slug_ == "cap-mang-tuyen-quang":
        ld += [{"@context": "https://schema.org", "@type": "CollectionPage", "name": h1, "description": desc_, "url": url, "inLanguage": "vi-VN", "isPartOf": {"@type": "WebSite", "name": "Mạnh Oanh", "url": SITE + "/"}},
               {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": "Nên chọn Cat5e hay Cat6 để lắp camera?", "acceptedAnswer": {"@type": "Answer", "text": "Cần căn cứ chuẩn cổng mạng của camera, switch/NVR, yêu cầu PoE, chiều dài tuyến và khả năng mở rộng. Cat5e đáp ứng nhiều hệ thống thông dụng; Cat6 phù hợp khi công trình yêu cầu băng thông và dự phòng cao hơn."}},
            {"@type": "Question", "name": "Cáp đồng nguyên chất và CCA khác nhau thế nào?", "acceptedAnswer": {"@type": "Answer", "text": "Đồng nguyên chất có điện trở thấp hơn CCA cùng tiết diện danh nghĩa. Cần kiểm tra vật liệu lõi và tiết diện thực tế trên từng mã sản phẩm."}},
            {"@type": "Question", "name": "Mạnh Oanh có cáp cuộn 100m và 305m không?", "acceptedAnswer": {"@type": "Answer", "text": "Mạnh Oanh tư vấn quy cách theo nhu cầu. Một số mã trong danh mục trực tuyến là thùng 305m; vui lòng liên hệ để xác nhận loại 100m, thương hiệu và tồn hàng hiện tại."}},
            {"@type": "Question", "name": "Mạnh Oanh có bán buôn cho thợ và đại lý không?", "acceptedAnswer": {"@type": "Answer", "text": "Có. Mạnh Oanh tiếp nhận nhu cầu bán buôn và bán lẻ; chính sách giá trao đổi theo mã hàng, số lượng và tần suất lấy hàng."}}
        ]}]
    write(f"{slug_}/index.html", page(h1 + " | Mạnh Oanh", desc_, url, body, "", ld).replace('content="product"', 'content="website"'))
    hub_links.append((slug_, h1, len(lst)))
# trang giới thiệu
about_url = SITE + "/gioi-thieu/"
hubl = "".join(f'<li><a href="/{s_}/">{E(h)}</a></li>' for s_, h, n in hub_links)
about = f"""<div class="crumb"><a href="/">Trang chủ</a> › Giới thiệu</div>
<h1>Giới thiệu Công ty TNHH Thiết Bị Công Nghệ Mạnh Oanh</h1>
<p>Mạnh Oanh là cửa hàng thiết bị công nghệ tại Tuyên Quang, cung cấp và lắp đặt tận nơi camera giám sát, điện năng lượng mặt trời, máy tính, linh kiện, thiết bị mạng, máy in, mực in, thiết bị văn phòng, định vị và camera hành trình ô tô cho gia đình, cửa hàng, doanh nghiệp và cơ quan.</p>
<h2>Thông tin doanh nghiệp</h2><ul class="sp">
<li>Tên công ty: Công ty TNHH Thiết Bị Công Nghệ Mạnh Oanh</li><li>Mã số thuế: 5000827751</li>
<li>Địa chỉ: Số 38 đường Quang Trung, phường Minh Xuân, tỉnh Tuyên Quang</li>
<li>Điện thoại / Zalo: <a href="tel:{PHONE}">0987 576 188</a> · <a href="tel:{PHONE2}">0968 187 531</a></li>
<li>Giờ mở cửa: 7:30–22:00, tất cả các ngày trong tuần</li>
<li>Bản đồ: <a href="https://www.google.com/maps/place/?q=place_id:ChIJjRUtEgCtNDER9FW8hByg1TY" target="_blank" rel="noopener">Mạnh Oanh trên Google Maps</a> · <a href="https://www.facebook.com/cameragiamsatmanhoanh" target="_blank" rel="noopener">Facebook</a></li></ul>
<h2>Cam kết khi mua hàng</h2><ul class="sp"><li>Tư vấn đúng nhu cầu, không bán thừa cấu hình.</li><li>Xuất hóa đơn VAT đầy đủ cho cơ quan, doanh nghiệp.</li><li>Lắp đặt tận nơi tại Tuyên Quang, bàn giao và hướng dẫn sử dụng.</li><li>Hỗ trợ sau bán qua điện thoại, Zalo trong giờ mở cửa.</li></ul>
<h2>Sản phẩm và dịch vụ</h2><ul class="sp">{hubl}<li><a href="/danh-muc/">Tất cả danh mục sản phẩm</a> ({len(items)} sản phẩm)</li><li><a href="/tu-van/">Bài tư vấn, kinh nghiệm chọn thiết bị</a></li></ul>"""
write("gioi-thieu/index.html", page("Giới thiệu Mạnh Oanh – Thiết bị công nghệ Tuyên Quang", "Công ty TNHH Thiết Bị Công Nghệ Mạnh Oanh, MST 5000827751, Số 38 Quang Trung, P. Minh Xuân, Tuyên Quang. Camera, điện mặt trời, máy tính, máy in, định vị.", about_url, about, "",
      [BUSINESS, {"@context": "https://schema.org", "@type": "AboutPage", "url": about_url, "about": {"@id": BIZ_ID}}]).replace('content="product"', 'content="website"'))


# ---- OpenAI Product Feed (CSV) + báo cáo lỗi. KHÔNG tự gửi đi; chỉ tạo file để chủ doanh nghiệp duyệt ----
import csv, io
FEED_COLS = ["item_id", "title", "description", "url", "brand", "seller_name", "seller_url", "image_url", "availability", "price",
             "sale_price", "mpn", "condition", "product_category", "is_eligible_search", "target_countries", "store_country"]
rows, errs = [], {"thiếu giá (bắt buộc)": [], "thiếu thương hiệu (bắt buộc)": [], "thiếu ảnh (bắt buộc)": [], "ảnh không phải https": []}
for it in items:
    if not it["price"]: errs["thiếu giá (bắt buộc)"].append(it["key"]); continue
    if not it["brand"]: errs["thiếu thương hiệu (bắt buộc)"].append(it["key"]); continue
    if not it["img"]: errs["thiếu ảnh (bắt buộc)"].append(it["key"]); continue
    if not it["img"].startswith("https://"): errs["ảnh không phải https"].append(it["key"]); continue
    regular, sale = (it["old"], it["price"]) if it["old"] and it["old"] > it["price"] else (it["price"], 0)
    descr = re.sub(r"\s+", " ", " ".join(it["specs"]))[:5000] or it["name"]
    rows.append({"item_id": it["key"], "title": it["name"][:150], "description": descr, "url": it["url"], "brand": it["brand"],
                 "seller_name": "Công ty TNHH Thiết Bị Công Nghệ Mạnh Oanh", "seller_url": SITE + "/", "image_url": it["img"],
                 "availability": "unknown",  # chưa có tồn kho thực tế -> không tự ghi in_stock
                 "price": f"{regular} VND", "sale_price": f"{sale} VND" if sale else "", "mpn": it["mpn"][:70], "condition": "used" if it.get("used") else "new",
                 "product_category": it["sec"] + " > " + it["group"], "is_eligible_search": "true",
                 "target_countries": '["VN"]', "store_country": "VN"})
buf = io.StringIO(); w = csv.DictWriter(buf, fieldnames=FEED_COLS, quoting=csv.QUOTE_MINIMAL, lineterminator="\n"); w.writeheader(); w.writerows(rows)
write("feeds/openai-products.csv", buf.getvalue())
rep = [f"Báo cáo OpenAI Product Feed – {TODAY}", f"Tổng sản phẩm: {len(items)}", f"Dòng hợp lệ đưa vào feed: {len(rows)}"]
for k, v in errs.items(): rep.append(f"Bị loại – {k}: {len(v)}" + (f" (ví dụ: {', '.join(v[:8])})" if v else ""))
rep += ["Cảnh báo chung:",
        "- availability = unknown cho mọi dòng: chưa có tồn kho thực tế (cần nối KiotViet).",
        "- target_countries/store_country = VN: theo đặc tả hiện tại OpenAI chỉ nhận US, CA, MX; feed chưa thể dùng cho thị trường Việt Nam.",
        "- Chưa gửi feed cho OpenAI: cần chủ doanh nghiệp phê duyệt và tài khoản merchant của OpenAI."]
# Báo cáo nội bộ: KHÔNG ghi vào _site (không công khai). Ghi ra tools/bao-cao-noi-bo/ (không xuất bản) và in vào log build.
_rp = os.path.join(ROOT, "tools", "bao-cao-noi-bo"); os.makedirs(_rp, exist_ok=True)
open(os.path.join(_rp, "openai-feed-report.txt"), "w", encoding="utf-8").write("\n".join(rep) + "\n")
print("\n".join(rep))
print("Feed:", len(rows), "dòng hợp lệ;", {k: len(v) for k, v in errs.items()})

# ---- sitemap + robots ----
# Bắt đầu từ các URL được sinh từ dữ liệu sản phẩm/danh mục/bài tư vấn.
urls = [SITE + "/", SITE + "/danh-muc/", SITE + "/tu-van/", about_url] + [f"{SITE}/{h[0]}/" for h in hub_links] + [f"{SITE}/tu-van/{a['slug']}/" for a in arts] + [f"{SITE}/danh-muc/{c[2]}/" for c in cats_html] + [it["url"] for it in items]

# Tự phát hiện mọi trang tĩnh có index.html và canonical trong bản build.
# Nhờ đó bài viết/landing page mới được đưa vào sitemap mà không cần cập nhật danh sách thủ công.
for dirpath, dirnames, filenames in os.walk(OUT):
    dirnames[:] = [d for d in dirnames if not d.startswith(".")]
    if "index.html" not in filenames:
        continue
    page_path = os.path.join(dirpath, "index.html")
    page_html = open(page_path, encoding="utf-8").read()
    if re.search(r"""<meta\s+name=["']robots["']\s+content=["'][^"']*noindex""", page_html, re.I):
        continue
    canonical = re.search(r"""<link\s+rel=["']canonical["']\s+href=["']([^"']+)["']""", page_html, re.I)
    if canonical:
        candidate = canonical.group(1).strip()
        if candidate.startswith(SITE + "/"):
            urls.append(candidate)

# Bỏ URL trùng nhưng giữ thứ tự; chỉ đưa URL thuộc tên miền chính.
urls = list(dict.fromkeys(u for u in urls if u.startswith(SITE + "/")))

# ---- lastmod ổn định ----
# tools/lastmod.json lưu {đường dẫn: [dấu vân tay, ngày]}. Trang nào nội dung chính không đổi thì giữ ngày cũ,
# nên đăng bài mới / sửa giao diện chung không làm đổi ngày của bài viết và sản phẩm cũ.
# Bài tư vấn lấy ngày từ tools/bai-viet/ngay.json. GitHub Actions commit lại file này sau mỗi lần build.
def _main_fp(u):
    p = os.path.join(OUT, u[len(SITE) + 1:], "index.html") if u.endswith("/") else os.path.join(OUT, u[len(SITE) + 1:])
    try: s = open(p, encoding="utf-8").read()
    except Exception: return ""
    m = re.search(r"<main[^>]*>(.*)</main>", s, re.S)
    if m: s = m.group(1)
    else: s = re.sub(r"<(header|footer)\b.*?</\1>", "", s, flags=re.S)
    t_ = re.search(r"<title>(.*?)</title>", s if m is None else open(p, encoding="utf-8").read(), re.S)
    return fp(t_.group(1) if t_ else "", s)
LM_NEW = {}
for u in urls:
    k = u[len(SITE):]
    f_ = FP.get(u) or _main_fp(u)
    if u in ART_LASTMOD: d_ = ART_LASTMOD[u]
    elif k in LM_OLD and LM_OLD[k][0] == f_: d_ = LM_OLD[k][1]
    else: d_ = TODAY
    LM_NEW[k] = [f_, d_] + ([ART_DANG[u]] if u in ART_DANG else [])
with open(LM_PATH, "w", encoding="utf-8") as f:
    f.write("{\n" + ",\n".join(f"{json.dumps(k)}: {json.dumps(v)}" for k, v in sorted(LM_NEW.items())) + "\n}\n")
sitemap_xml = ('<?xml version="1.0" encoding="UTF-8"?>\n'
               '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
               "".join(f"<url><loc>{html.escape(u, quote=True)}</loc><lastmod>{LM_NEW[u[len(SITE):]][1]}</lastmod></url>\n" for u in urls) +
               "</urlset>\n")

# Một nguồn sinh duy nhất: ghi đồng thời vào repository root và thư mục deploy.
# GitHub Actions sẽ commit file root nếu có thay đổi, còn _site là bản public.
with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as f:
    f.write(sitemap_xml)
write("sitemap.xml", sitemap_xml)
INDEXNOW_KEY = "f14e740b4632dbf9741376f7c607a0ef"
write("robots.txt", "".join(f"User-agent: {b}\nAllow: /\n\n" for b in ["OAI-SearchBot", "ChatGPT-User", "GPTBot", "PerplexityBot", "ClaudeBot", "Claude-SearchBot", "Google-Extended", "Bingbot", "Googlebot"])
      + f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
write(f"{INDEXNOW_KEY}.txt", INDEXNOW_KEY)
# danh sách URL quan trọng để báo IndexNow (Bing, ChatGPT dùng chỉ mục Bing)
write("indexnow-urls.txt", "\n".join(urls[:4 + len(hub_links) + len(arts) + len(cats_html)]) + "\n")
# llms.txt: tóm tắt cho các trợ lý AI
hub_md = "\n".join(f"- [{h[1]}]({SITE}/{h[0]}/)" for h in hub_links)
cat_lines = "\n".join(f"- [{c[1]}]({SITE}/danh-muc/{c[2]}/): {c[3]} sản phẩm ({c[0]})" for c in cats_html)
art_lines = "\n".join(f"- [{a['title']}]({SITE}/tu-van/{a['slug']}/): {a['desc']}" for a in arts)
write("llms.txt", f"""# Mạnh Oanh – Thiết bị công nghệ Tuyên Quang

> Công ty TNHH Thiết Bị Công Nghệ Mạnh Oanh (MST 5000827751), cửa hàng tại Số 38 đường Quang Trung, phường Minh Xuân, tỉnh Tuyên Quang. Bán và lắp đặt tận nơi camera giám sát (Dahua, Imou), điện năng lượng mặt trời (tấm pin, inverter hòa lưới, hybrid, pin lưu trữ lithium), máy in, mực in, máy chiếu, máy scan, máy chấm công, máy tính, linh kiện, thiết bị mạng, phụ kiện cáp, camera hành trình và định vị GPS ô tô. Mở cửa 7:30–22:00 hằng ngày. Điện thoại/Zalo: 0987 576 188, 0968 187 531.

Khu vực phục vụ: lắp đặt tận nơi tại tỉnh Tuyên Quang; khách ngoài tỉnh liên hệ để được báo giá giao hàng. Có xuất hóa đơn VAT cho cơ quan, doanh nghiệp. Tổng cộng {len(items)} sản phẩm, mỗi sản phẩm có trang riêng kèm thông số và giá (nếu có).

## Trang chính
- [Trang chủ]({SITE}/)
- [Tất cả danh mục]({SITE}/danh-muc/)
- [Bài tư vấn]({SITE}/tu-van/)
- [Giới thiệu doanh nghiệp]({SITE}/gioi-thieu/)
{hub_md}
- [Sơ đồ trang web]({SITE}/sitemap.xml)

## Danh mục sản phẩm
{cat_lines}

## Bài tư vấn
{art_lines}
""")
open(os.path.join(OUT, ".nojekyll"), "w").close()
print(f"Đã tạo {len(items)} trang sản phẩm, {len(cats_html)} trang danh mục, {len(arts)} bài tư vấn, sitemap {len(urls)} địa chỉ.")
