#!/usr/bin/env python3
# 產生商品靜態頁 p/<id>/index.html 與 sitemap.xml。只用公開資料（df_catalog，anon 可讀）。
# 用法：python3 gen_pages.py [--file catalog.json]   在網站根目錄執行
import json, os, sys, html, urllib.request, datetime, re

SB = "https://othknykewhbvzrgxboms.supabase.co"
KEY = "sb_publishable_da_SHni7Os7_f8LmIuqJHA_vMUJT"
SITE = "https://app.bytheway.tw"
CUR = {"JPY": "日圓", "KRW": "韓元", "USD": "美元", "THB": "泰銖", "HKD": "港幣", "CNY": "人民幣", "EUR": "歐元", "SGD": "新幣", "GBP": "英鎊", "TWD": "台幣"}


def load():
    if "--file" in sys.argv:
        d = json.load(open(sys.argv[sys.argv.index("--file") + 1], encoding="utf-8"))
        if isinstance(d, list):
            d = d[0]["c"]
        return d
    r = urllib.request.Request(SB + "/rest/v1/rpc/df_catalog", data=b"{}", method="POST",
                               headers={"apikey": KEY, "Authorization": "Bearer " + KEY, "Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(r, timeout=40))


def pic(p):
    if not p:
        return SITE + "/icon-512.png"
    if re.match(r"^img/[a-z]+\.jpg$", p):
        return SITE + "/" + p
    return SB + "/storage/v1/object/public/df-pic/" + p


def num(n):
    return f"{int(round(float(n))):,}"


CSS = """*{box-sizing:border-box}body{margin:0;background:#f4f7f8;color:#0d1b2a;font:16px/1.6 -apple-system,BlinkMacSystemFont,"Noto Sans TC","PingFang TC","Microsoft JhengHei",sans-serif}
a{color:inherit}header{display:flex;justify-content:space-between;align-items:center;padding:14px 18px;border-bottom:1px solid #d5dfe5}
header a{font-weight:800;text-decoration:none}main{max-width:560px;margin:0 auto;padding:18px}
img.p{width:100%;aspect-ratio:1;object-fit:contain;background:#fff;border-radius:16px;border:1px solid #d5dfe5}
h1{font-size:22px;line-height:1.35;margin:16px 0 6px}.m{color:#48606f;font-size:14px;margin:0}
dl{display:grid;grid-template-columns:auto 1fr;gap:6px 14px;margin:16px 0;font-size:15px}dt{color:#48606f}dd{margin:0;font-weight:700}
.b{display:block;text-align:center;background:#cf2320;color:#fff;font-weight:800;text-decoration:none;padding:14px;border-radius:12px;margin-top:14px}
.s{display:block;text-align:center;padding:12px;font-size:14px;color:#48606f}footer{text-align:center;color:#48606f;font-size:12px;padding:24px}"""


def page(i):
    e = html.escape
    name, brand, place, country = i["name"], (i.get("brand") or "").strip(), i["place"], i["country"]
    cur = CUR.get(i["cur"], i["cur"])
    title = f"{name}｜{country}{place}代購｜順便買 ByTheWay"
    desc = f"{country}{place}買得到的{(brand + ' ') if brand and brand.lower() not in name.lower() else ''}{name}，當地售價 {num(i['price'])} {cur}（約 NT${num(i['twd'])}）。在順便買找剛好要去的人幫你帶。"
    url = f"{SITE}/p/{i['id']}/"
    img = pic(i.get("pic"))
    ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "順便買", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": name, "item": url}]}
    rows = [("購買地", f"{country}・{place}"), ("當地售價", f"{num(i['price'])} {cur}"), ("約合台幣", f"NT${num(i['twd'])}")]
    if brand:
        rows.insert(0, ("品牌", brand))
    if i.get("shop"):
        rows.insert(2 if brand else 1, ("店家", i["shop"]))
    dl = "".join(f"<dt>{e(a)}</dt><dd>{e(b)}</dd>" for a, b in rows)
    return f"""<!doctype html><html lang="zh-Hant-TW"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{url}">
<meta property="og:type" content="product"><meta property="og:site_name" content="順便買 ByTheWay"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{url}"><meta property="og:image" content="{e(img)}">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{e(title)}"><meta name="twitter:description" content="{e(desc)}"><meta name="twitter:image" content="{e(img)}">
<link rel="icon" href="/favicon.svg"><script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<script async src="https://www.googletagmanager.com/gtag/js?id=G-YWSBPP12GC"></script><script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag('js',new Date());gtag('config','G-YWSBPP12GC',{{cookie_domain:'bytheway.tw'}});gtag('event','product_landing',{{item_id:'{i['id']}'}});</script>
<style>{CSS}</style></head><body>
<header><a href="/">順便買 ByTheWay</a><a href="/#p={i['id']}">打開</a></header>
<main><img class="p" src="{e(img)}" alt="{e(name)}" width="560" height="560">
<h1>{e(name)}</h1><p class="m">{e(country)}{e(place)}買得到。價格是當地標價，匯率每天更新。</p>
<dl>{dl}</dl>
<a class="b" href="/#p={i['id']}">看到手價，找人幫我買</a>
<a class="s" href="/">看其他商品</a></main>
<footer>© 順便買 ByTheWay</footer></body></html>"""


def gone(pid):
    return f"""<!doctype html><html lang="zh-Hant-TW"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>商品已下架｜順便買 ByTheWay</title><meta name="robots" content="noindex"><link rel="icon" href="/favicon.svg"><style>{CSS}</style></head><body>
<header><a href="/">順便買 ByTheWay</a></header><main><h1>這個商品已下架</h1><a class="b" href="/">看其他商品</a></main></body></html>"""


def main():
    d = load()
    items = d["items"]
    if len(items) < 20:
        sys.exit(f"只有 {len(items)} 款，疑似資料異常，不更新")
    live = set()
    for i in items:
        live.add(str(i["id"]))
        os.makedirs(f"p/{i['id']}", exist_ok=True)
        open(f"p/{i['id']}/index.html", "w", encoding="utf-8").write(page(i))
    n_gone = 0
    for pid in os.listdir("p"):
        if pid not in live and pid.isdigit():
            open(f"p/{pid}/index.html", "w", encoding="utf-8").write(gone(pid))
            n_gone += 1
    today = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")
    urls = [f"<url><loc>{SITE}/</loc><changefreq>daily</changefreq></url>"] + \
           [f"<url><loc>{SITE}/p/{i['id']}/</loc><changefreq>weekly</changefreq></url>" for i in items]
    open("sitemap.xml", "w", encoding="utf-8").write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(urls) + "\n</urlset>\n")
    print(f"pages {len(items)} gone {n_gone} sitemap {len(urls)} ({today})")


if __name__ == "__main__":
    main()
