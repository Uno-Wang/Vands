"""Render the trip section from trip.json into index.html.

Usage: python3 build_trip.py trip.json index.html
Replaces everything between <!--TRIP:START--> and <!--TRIP:END-->.
"""
import base64, html, json, os, sys
from urllib.parse import quote

data_path, page_path = sys.argv[1], sys.argv[2]
D = json.load(open(data_path, encoding='utf-8'))
BASE = os.path.dirname(os.path.abspath(data_path))
e = html.escape


def cp(row, big=False):
    """One tap-to-copy row."""
    ko = ' lang="ko"' if row.get('ko') else ''
    best = '<span class="best">建議優先</span>' if row.get('best') else ''
    return (f'<button type="button" class="cp{" big" if big else ""}" data-copy="{e(row["text"], quote=True)}">'
            f'<span class="cl">{e(row["lang"])}{best}</span><span class="ct"{ko}>{e(row["text"])}</span>'
            f'<span class="cb">複製</span></button>')


def links(items):
    return ''.join(f'<a class="mapbtn" href="{e(m["url"], quote=True)}" target="_blank" rel="noopener noreferrer">{e(m["text"])} ↗</a>' for m in items)


def photos(lst):
    """Photo strip. Images are linked from their source, not stored in this page."""
    if not lst:
        return ''
    out = ''
    for ph in lst:
        src = ph['src']
        out += (f'<a class="ph" href="{e(src + "=w1600-h1600-k-no", quote=True)}" target="_blank" rel="noopener noreferrer">'
                f'<img src="{e(src + "=w720-h720-k-no", quote=True)}" alt="{e(ph.get("cap", ""))}" loading="lazy" referrerpolicy="no-referrer" '
                f'onerror="this.parentNode.style.display=\'none\'"><span>{e(ph.get("cap", ""))}</span></a>')
    return f'<div class="phs n{len(lst)}">{out}</div>'


def naver(q):
    return 'https://map.naver.com/p/search/' + quote(q)


# ---------- timeline ----------
tl = ''.join(
    f'<li><div class="tt">{e(t["time"])}<small>{e(t["tag"])}</small></div>'
    f'<div class="tb"><b>{e(t["title"])}</b><p>{e(t["note"])}</p></div></li>' for t in D['timeline'])

# ---------- flights ----------
fl = ''
for f in D['flights']:
    rows = ''.join(f'<div><span>{e(k)}</span><b>{e(v)}</b></div>' for k, v in f['rows'])
    fl += f'''<article class="flight">
<header><span class="dir">{e(f["dir"])}</span><b>{e(f["flight"])}</b><span class="al">{e(f["airline"])}</span><span class="dt">{e(f["date"])}</span></header>
<div class="legs">
  <div class="pt"><strong>{e(f["dep_time"])}</strong><em>{e(f["dep_code"])}</em><span>{e(f["dep_name"])}</span></div>
  <div class="mid"><span>{e(f["duration"])}</span><i></i><span>{e(f["aircraft"])}</span></div>
  <div class="pt r"><strong>{e(f["arr_time"])}</strong><em>{e(f["arr_code"])}</em><span>{e(f["arr_name"])}</span></div>
</div>
<div class="facts">{rows}</div>
{cp({"lang": "訂位代號", "text": f["pnr"]})}
<p class="fnote">{e(f["note"])}</p>
</article>'''

checks = ''
for c in D['checks']:
    lk = f' <a href="{e(c["link"], quote=True)}" target="_blank" rel="noopener noreferrer">{e(c["link_text"])} ↗</a>' if c.get('link') else ''
    checks += f'<li><b>{e(c["title"])}</b><span>{e(c["text"])}{lk}</span></li>'

# ---------- pickup diagram (own drawing, based on the airport operator's layout maps) ----------
PICKUP_SVG = """<svg class="pkmap" viewBox="0 0 360 590" role="img" aria-label="從國際線入境大廳走到國內線 1 號門前上車點的路線示意圖" xmlns="http://www.w3.org/2000/svg">
<style>.t{font-family:inherit;fill:#12343b}.s{font-size:13.5px}.m{font-size:14.5px;font-weight:700}.b{font-size:17px;font-weight:800}.w{fill:#fff}</style>
<rect x="0" y="0" width="360" height="590" rx="10" fill="#f3f7f7"/>
<rect x="182" y="10" width="54" height="570" fill="#fff"/>
<rect x="236" y="10" width="54" height="570" fill="#c9d3d4"/>
<rect x="290" y="10" width="62" height="570" rx="6" fill="#e3eaea"/>
<text class="t s" x="209" y="28" text-anchor="middle">人行道</text>
<text class="t s" x="263" y="28" text-anchor="middle">車道</text>
<g fill="#fff"><rect x="240" y="138" width="46" height="5"/><rect x="240" y="148" width="46" height="5"/><rect x="240" y="158" width="46" height="5"/><rect x="240" y="168" width="46" height="5"/>
<rect x="240" y="438" width="46" height="5"/><rect x="240" y="448" width="46" height="5"/><rect x="240" y="458" width="46" height="5"/><rect x="240" y="468" width="46" height="5"/></g>
<rect x="8" y="40" width="160" height="232" rx="8" fill="#dfe9e9" stroke="#9fb5b6"/>
<text class="t b" x="72" y="68" text-anchor="middle">國際線航廈</text>
<text class="t s" x="72" y="88" text-anchor="middle">1 樓入境大廳</text>
<rect x="8" y="290" width="160" height="56" rx="8" fill="#dfe9e9" stroke="#9fb5b6"/>
<text class="t s" x="70" y="323" text-anchor="middle">第二入境大廳</text>
<rect x="8" y="366" width="160" height="214" rx="8" fill="#dfe9e9" stroke="#9fb5b6"/>
<text class="t b" x="72" y="500" text-anchor="middle">國內線航廈</text>
<text class="t s" x="72" y="520" text-anchor="middle">국내선 Domestic</text>
<g class="t s" text-anchor="middle">
<rect x="136" y="98" width="62" height="28" rx="7" fill="#fff" stroke="#9fb5b6"/><text x="167" y="117">1 號門</text>
<rect x="136" y="138" width="62" height="28" rx="7" fill="#fff" stroke="#9fb5b6"/><text x="167" y="157">2 號門</text>
<rect x="136" y="178" width="62" height="28" rx="7" fill="#fff" stroke="#9fb5b6"/><text x="167" y="197">3 號門</text>
<rect x="136" y="218" width="62" height="28" rx="7" fill="#fff" stroke="#9fb5b6"/><text x="167" y="237">4 號門</text>
<rect x="136" y="304" width="62" height="28" rx="7" fill="#fff" stroke="#9fb5b6"/><text x="167" y="323">5 號門</text>
<rect x="136" y="382" width="62" height="28" rx="7" fill="#fbe3d6" stroke="#b4552d" stroke-width="2"/><text x="167" y="401" style="font-weight:800;fill:#8a3d1c">1 號門</text>
<rect x="136" y="440" width="62" height="28" rx="7" fill="#fff" stroke="#9fb5b6"/><text x="167" y="459">2 號門</text>
</g>
<rect x="293" y="130" width="56" height="50" rx="6" fill="#fff" stroke="#9fb5b6"/>
<text class="t s" x="321" y="151" text-anchor="middle">排班</text><text class="t s" x="321" y="169" text-anchor="middle">計程車</text>
<rect x="293" y="432" width="56" height="44" rx="6" fill="#fff" stroke="#9fb5b6"/>
<text class="t s" x="321" y="459" text-anchor="middle">輕軌站</text>
<polyline points="78,192 215,192 215,372" fill="none" stroke="#b4552d" stroke-width="4" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="1 9"/>
<polygon points="207,370 223,370 215,386" fill="#b4552d"/>
<circle cx="78" cy="192" r="8" fill="#b4552d"/>
<text class="t m" x="78" y="176" text-anchor="middle">出海關</text>
<rect x="226" y="198" width="88" height="27" rx="13.5" fill="#12343b"/><text class="t m w" x="270" y="216.5" text-anchor="middle">出門右轉</text>
<rect x="226" y="272" width="126" height="27" rx="13.5" fill="#12343b"/><text class="t m w" x="289" y="290.5" text-anchor="middle">直走 3–5 分鐘</text>
<circle cx="215" cy="396" r="9" fill="#b4552d" stroke="#fff" stroke-width="2"/>
<rect x="226" y="370" width="128" height="52" rx="8" fill="#b4552d"/>
<text class="t w" x="290" y="392" text-anchor="middle" style="font-size:15.5px;font-weight:800">Uber 上車點</text>
<text class="t s w" x="290" y="411" text-anchor="middle">1 號門前乘車區</text>
</svg>"""


def pickup(o):
    if not o:
        return ''
    steps = ''.join(f'<li><b>{e(a)}</b><span>{e(t)}</span></li>' for a, t in o['steps'])
    rows = ''.join(cp(x, big=bool(x.get('best'))) for x in o.get('rows', []))
    lk = ''.join(f'<a class="mapbtn plain" href="{e(m["url"], quote=True)}" target="_blank" rel="noopener noreferrer">{e(m["text"])} ↗</a>' for m in o.get('links', []))
    return (f'<section class="pickup"><h4>{e(o["title"])}</h4><p class="plead">{e(o["lead"])}</p>'
            f'<div class="pkgrid"><div class="pkfig">{PICKUP_SVG}</div><ol class="pksteps">{steps}</ol></div>'
            f'<div class="cps">{rows}</div>'
            + (f'<p class="pkalt">{e(o["fallback"])}</p>' if o.get('fallback') else '')
            + (f'<div class="maps">{lk}</div>' if lk else '')
            + (f'<p class="dist">{e(o["note"])}</p>' if o.get('note') else '') + '</section>')


# ---------- routes ----------
rt = ''
for r in D['routes']:
    dest = ''.join(cp(x, big=True) for x in r['dest'])
    origin = ''.join(cp(x) for x in r['origin'])
    tips = ''.join(f'<li>{e(t)}</li>' for t in r['tips'])
    extra = ''.join(f'<div><span>{e(k)}</span><b>{e(v)}</b></div>' for k, v in r.get('extra', []))
    rt += f'''<article class="route" id="{e(r["id"])}">
<header><span class="badge">{e(r["badge"])}</span><h3>{e(r["title"])}</h3></header>
<p class="est">{e(r["est"])}</p>
{pickup(r.get("pickup"))}
<h4>{e(r["dest_title"])}</h4>
{photos(r.get("photos"))}
<div class="cps">{dest}</div>
<div class="maps">{links(r["maps"])}</div>
{'' if r.get("pickup") else f'<details class="origin"><summary>{e(r["origin_title"])}</summary><div class="cps">{origin}</div></details>'}
<ul class="tips">{tips}</ul>
{f'<div class="facts">{extra}</div>' if extra else ''}
<p class="verify"><b>地址比對</b>{e(r["verify"])}</p>
</article>'''

# ---------- places ----------
def intro(o):
    if not o: return ''
    rows = ''.join(cp(x) for x in o.get('rows', []))
    return (f'<div class="intro"><p>{e(o["text"])}</p>' + (f'<p>{e(o["text2"])}</p>' if o.get('text2') else '') + (f'<div class="cps">{rows}</div>' if rows else '')
            + (f'<p class="dist">{e(o["note"])}{e(" " + D["photo_note"]) if D.get("photo_note") else ""}</p>' if o.get('note') else '') + '</div>')


def bar(num, name, kind, meta):
    return (f'<summary><span class="num">{num:02d}</span><span class="nm">{e(name)}</span>'
            f'<span class="kind">{e(kind)}</span><span class="mt">{e(meta)}</span><span class="chev" aria-hidden="true"></span></summary>')


pl = ''
for i, p in enumerate(D['places'], 1):
    rows = [{"lang": "韓文店名", "ko": True, "text": p["ko_name"], "best": True}]
    if p.get('ko_addr'):
        rows.append({"lang": "韓文地址", "ko": True, "text": p["ko_addr"]})
    if p.get('en_name'):
        rows.append({"lang": "英文店名", "text": p["en_name"]})
    if p.get('en_addr'):
        rows.append({"lang": "英文地址", "text": p["en_addr"]})
    if p.get('zh_addr'):
        rows.append({"lang": "中文地址", "text": p["zh_addr"]})
    maps = [{"text": "Naver Map", "url": p.get("naver_url") or naver(p.get("naver_query") or p["ko_name"])}] + p.get('links', [])
    facts = ''.join(f'<div><span>{e(k)}</span><b>{e(v)}</b></div>' for k, v in p.get('facts', []))
    pl += f'''<details class="fi" id="{e(p["id"])}">
{bar(i, p["zh_name"], p.get("kind", "店家"), p.get("meta", ""))}
<div class="ibody">
{photos(p.get("photos"))}
{f'<p class="pdesc">{e(p["desc"])}</p>' if p.get("desc") else ''}
<div class="cps">{''.join(cp(x, big=True) for x in rows)}</div>
<div class="maps">{links(maps)}</div>
{f'<div class="facts">{facts}</div>' if facts else ''}
{f'<p class="verify"><b>查證</b>{e(p["verify"])}</p>' if p.get("verify") else ''}
</div></details>'''
if not D['places']:
    pl = '<p class="empty">還沒有店家。在對話中說「查詢店家地址：店名」，查好後會加到這裡。</p>'

# ---------- foods ----------
fd = ''
for i, f in enumerate(D['foods'], 1):
    items = ''.join(f'<li><span>{e(n)}</span><b>{e(pr)}</b></li>' for n, pr in f.get('items', []))
    rows = [{"lang": "韓文店名", "ko": True, "text": f["ko_name"], "best": True}]
    if f.get('ko_addr'):
        rows.append({"lang": "韓文地址", "ko": True, "text": f["ko_addr"]})
    if f.get('en_addr'):
        rows.append({"lang": "英文地址", "text": f["en_addr"]})
    maps = [{"text": "Naver Map", "url": f.get("naver_url") or naver(f.get("naver_query") or f["ko_name"])}] + f.get('links', [])
    facts = ''.join(f'<div><span>{e(k)}</span><b>{e(v)}</b></div>' for k, v in f.get('facts', []))
    src = ''.join(f'<a href="{e(u, quote=True)}" target="_blank" rel="noopener noreferrer">{e(t)}</a>' for t, u in f.get('sources', []))
    fd += f'''<details class="fi food" id="{e(f["id"])}">
{bar(i, f["zh_name"], f.get("kind", ""), f.get("meta", ""))}
<div class="ibody">
{photos(f.get("photos"))}
<p class="kname"><span lang="ko">{e(f["ko_name"])}</span>　{e(f.get("area", ""))}</p>
<p class="headline">{e(f.get("headline", ""))}</p><p class="pdesc">{e(f.get("desc", ""))}</p>
{f'<div class="meal"><div class="mhead"><span>兩人預估</span><strong>{e(f["total"])}</strong></div><ul>{items}</ul></div>' if f.get("total") else ''}
{f'<div class="facts one">{facts}</div>' if facts else ''}
<div class="cps">{''.join(cp(x, big=True) for x in rows)}</div>
<div class="maps">{links(maps)}</div>
{f'<p class="srcs">來源：{src}</p>' if src else ''}
</div></details>'''
if not D['foods']:
    fd = '<p class="empty">還沒有美食。在對話中說「當地美食：想吃的東西或店名」，查好後會加到這裡。</p>'


def fold(fid, title, n, unit, inner, o):
    return (f'<details class="fold" id="{fid}"><summary><span class="ft">{title}</span><span class="cnt">{n} {unit}</span>'
            f'<span class="chev" aria-hidden="true"></span></summary><div class="fbody">'
            + intro(o) + inner + '</div></details>')


places_html = fold('places', '店家清單', len(D['places']), '間', pl, D.get('places_intro'))
foods_html = fold('foods', '當地美食', len(D['foods']), '間', fd, D.get('foods_intro'))

# ---------- entry cards ----------
ec = ''
if D.get('ecards'):
    radios = ''.join(f'<input class="rd" type="radio" name="ec" id="ec-{e(c["id"])}"{" checked" if i == 0 else ""}>' for i, c in enumerate(D['ecards']))
    tabs = ''.join(f'<label class="ecb" for="ec-{e(c["id"])}">{e(c["label"])}</label>' for c in D['ecards'])
    imgs = ''
    rules = ''
    for c in D['ecards']:
        data = base64.b64encode(open(os.path.join(BASE, c['file']), 'rb').read()).decode()
        imgs += f'<img class="ecimg ec-{e(c["id"])}" src="data:image/jpeg;base64,{data}" alt="{e(c["alt"])}">'
        rules += (f'#ec-{c["id"]}:checked~.ecimgs .ec-{c["id"]}{{display:block}}'
                  f'#ec-{c["id"]}:checked~.ectabs label[for="ec-{c["id"]}"]{{background:var(--ink);color:#fff;border-color:var(--ink)}}')
    ec = (f'<section class="ecards" id="ecard"><h2>入境卡</h2><style>{rules}</style>{radios}'
          f'<div class="ectabs">{tabs}</div><div class="ecimgs">{imgs}</div>'
          f'<p class="dist">{e(D.get("ecards_note", ""))}</p></section>')

srcs = ''.join(f'<li>{(f"""<a href="{e(u, quote=True)}" target="_blank" rel="noopener noreferrer">{e(t)}</a>""" if u else e(t))}</li>' for t, u in D['sources'])

CSS = '''
.trip{--ink:#12343b;--teal:#2f6f73;--line:#d5e0e0;--soft:#f3f7f7;--warm:#fbf1e2;--accent:#b4552d}
.trip h1{margin:0 0 4px}.trip .lead{color:#3d555c;margin:0 0 14px}
.trip h2{margin-top:30px}
.tl{list-style:none;margin:0;padding:0}
.tl li{display:flex;gap:12px;padding:10px 0;border-bottom:1px solid var(--line)}
.tl .tt{flex:0 0 5.4em;font-weight:800;color:var(--ink);font-variant-numeric:tabular-nums}
.tl .tt small{display:block;font-weight:500;color:var(--teal);font-size:.78rem}
.tl .tb b{display:block}.tl .tb p{margin:2px 0 0;color:#3d555c;font-size:.9rem}
.flight,.route,.place,.food{border:1px solid var(--line);border-radius:10px;padding:14px;margin:0 0 14px;background:#fff}
.flight header{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-bottom:10px}
.flight .dir{background:var(--teal);color:#fff;border-radius:5px;padding:2px 9px;font-weight:700;font-size:.85rem}
.flight header b{font-size:1.15rem;color:var(--ink)}.flight .al{color:#3d555c;font-size:.9rem}.flight .dt{margin-left:auto;color:#3d555c;font-size:.9rem}
.legs{display:flex;align-items:center;gap:8px;background:var(--soft);border-radius:8px;padding:12px}
.legs .pt{flex:1;min-width:0}.legs .pt.r{text-align:right}
.legs strong{display:block;font-size:1.9rem;line-height:1.15;color:var(--ink);font-variant-numeric:tabular-nums}
.legs em{font-style:normal;font-weight:800;color:var(--teal);letter-spacing:.06em}
.legs .pt span{display:block;font-size:.82rem;color:#3d555c}
.legs .mid{flex:0 0 auto;text-align:center;font-size:.75rem;color:#55686d}
.legs .mid i{display:block;width:64px;height:2px;background:var(--teal);margin:5px auto;position:relative}
.legs .mid i::after{content:"";position:absolute;right:-1px;top:-4px;border:5px solid transparent;border-left-color:var(--teal)}
.facts{display:grid;grid-template-columns:repeat(2,1fr);gap:8px 14px;margin:12px 0}
.facts div span{display:block;font-size:.76rem;color:#55686d}.facts div b{font-weight:600;color:var(--ink);font-size:.92rem}
.fnote{margin:8px 0 0;font-size:.88rem;color:#3d555c}
.checks{list-style:none;margin:0;padding:0}
.checks li{background:var(--warm);border-left:4px solid #e0a458;border-radius:6px;padding:10px 12px;margin:0 0 8px}
.checks b{display:block;color:#6b3b12}.checks span{font-size:.9rem}.checks a{color:var(--accent);font-weight:700;white-space:nowrap}
.route header,.place header{display:flex;align-items:center;gap:10px;margin-bottom:4px}
.route .badge{flex:0 0 34px;height:34px;border-radius:17px;background:var(--ink);color:#fff;font-weight:800;display:grid;place-items:center}
.route h3,.place h3,.food h3{margin:0;font-size:1.12rem;color:var(--ink)}
.est{margin:0 0 10px;font-size:.88rem;color:#3d555c}
.route h4{margin:12px 0 6px;font-size:.95rem;color:var(--teal)}
.cps{display:flex;flex-direction:column;gap:6px}
.cp{font:inherit;text-align:left;display:flex;align-items:center;gap:10px;width:100%;border:1px solid var(--line);background:#fff;border-radius:8px;padding:8px 10px;cursor:pointer;color:inherit;-webkit-tap-highlight-color:transparent;touch-action:manipulation}
.cp.big{padding:10px 12px;min-height:52px}
.cp:active{background:var(--soft)}
.cp .cl{flex:0 0 4.6em;font-size:.74rem;color:#55686d;line-height:1.3}
.cp .best{display:block;color:var(--accent);font-weight:700}
.cp .ct{flex:1;min-width:0;font-weight:600;color:var(--ink);overflow-wrap:anywhere;user-select:all}
.cp .ct[lang=ko]{font-family:"Apple SD Gothic Neo","Noto Sans CJK KR","Malgun Gothic",sans-serif;font-size:1.05rem}
.cp .cb{flex:0 0 auto;font-size:.8rem;font-weight:700;color:#fff;background:var(--teal);border-radius:99px;padding:4px 12px}
.cp.done{border-color:#2e8b62;background:#eaf6ef}.cp.done .cb{background:#2e8b62}
.maps{display:flex;gap:8px;flex-wrap:wrap;margin:10px 0}
.mapbtn{display:inline-flex;align-items:center;min-height:42px;padding:8px 14px;border-radius:8px;background:var(--soft);border:1px solid var(--line);color:var(--ink);font-weight:700;text-decoration:none;font-size:.9rem}
.mapbtn:first-child{background:#03c75a;border-color:#03c75a;color:#fff}
.origin{border:1px dashed var(--line);border-radius:8px;padding:8px 10px;margin:4px 0 10px}
.origin summary{cursor:pointer;font-weight:700;color:var(--teal);font-size:.9rem}
.origin .cps{margin-top:8px}
.tips{margin:8px 0;padding-left:1.2em;font-size:.9rem}.tips li{margin-bottom:5px}
.verify{font-size:.8rem;color:#55686d;background:var(--soft);border-radius:6px;padding:8px 10px;margin:8px 0 0}
.verify b{display:block;color:var(--teal)}
.kind{font-size:.72rem;background:var(--soft);color:var(--teal);border-radius:4px;padding:2px 7px;font-weight:700;white-space:nowrap}
.pdesc{font-size:.9rem;color:#3d555c;margin:4px 0 10px}
.food header{display:flex;gap:8px;align-items:center;margin-bottom:6px}
.food .num{font-family:Georgia,serif;font-size:1.1rem;color:var(--accent)}.food .area{flex:1;font-size:.78rem;color:#55686d}
.food .kname{margin:0 0 8px;color:#55686d;font-size:.9rem}.food .headline{font-weight:700;margin:0 0 4px}
.meal{background:var(--soft);border:1px solid var(--line);border-radius:8px;padding:10px 12px;margin:8px 0}
.meal .mhead{display:flex;justify-content:space-between;align-items:baseline}.meal .mhead span{font-size:.76rem;color:#55686d}
.meal strong{font-size:1.5rem;color:var(--ink)}.meal ul{list-style:none;margin:6px 0 0;padding:0;font-size:.86rem}
.meal li{display:flex;justify-content:space-between;gap:8px;padding:2px 0}.meal li b{white-space:nowrap;font-weight:600}
.srcs{font-size:.78rem;color:#55686d}.srcs a{margin-right:10px;color:var(--teal)}
.empty{border:1px dashed var(--line);border-radius:8px;padding:14px;color:#55686d;font-size:.9rem;background:var(--soft)}
.tsrc{font-size:.8rem;color:#55686d;padding-left:1.2em}.tsrc a{color:var(--teal);overflow-wrap:anywhere}
.toast{position:fixed;left:50%;bottom:calc(76px + env(safe-area-inset-bottom));transform:translateX(-50%);background:#12343b;color:#fff;padding:10px 16px;border-radius:99px;font-size:.9rem;z-index:40;max-width:86vw;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;box-shadow:0 4px 16px rgba(0,0,0,.25)}
.fold{margin:30px 0 0;border:1px solid var(--line);border-radius:10px;background:#fff;scroll-margin-top:calc(var(--toph,104px) + 8px)}
.fold>summary{list-style:none;display:flex;align-items:center;gap:10px;cursor:pointer;padding:13px 14px;background:var(--ink);color:#fff;border-radius:9px;user-select:none;-webkit-tap-highlight-color:transparent}
.fold[open]>summary{border-radius:9px 9px 0 0}
.fold>summary::-webkit-details-marker,.fi>summary::-webkit-details-marker{display:none}
.fold .ft{font-size:1.15rem;font-weight:800;flex:1}
.fold .cnt{font-size:.82rem;background:rgba(255,255,255,.18);border-radius:99px;padding:2px 10px}
.chev{flex:0 0 auto;width:9px;height:9px;border-right:2px solid currentColor;border-bottom:2px solid currentColor;transform:rotate(45deg);transition:transform .15s;margin:0 4px 3px 2px}
details[open]>summary .chev{transform:rotate(-135deg);margin-bottom:-3px}
.fbody{padding:12px}
.intro{background:var(--warm);border-left:4px solid #e0a458;border-radius:6px;padding:10px 12px;margin:0 0 10px;font-size:.9rem}
.intro p{margin:0 0 8px}.intro p:last-child{margin:0}.intro .dist{font-size:.78rem;color:#6b5a3a}
.fi{border:1px solid var(--line);border-radius:8px;margin:0 0 8px;background:#fff;scroll-margin-top:calc(var(--toph,104px) + 8px)}
.fi.food{padding:0}
.fi>summary{list-style:none;display:flex;align-items:center;gap:8px;cursor:pointer;padding:11px 12px;min-height:50px;user-select:none;-webkit-tap-highlight-color:transparent;flex-wrap:wrap}
.fi>summary .num{font-family:Georgia,serif;color:var(--accent);font-size:.95rem;flex:0 0 auto}
.fi>summary .nm{font-weight:700;color:var(--ink);flex:1 1 9em;min-width:0}
.fi>summary .mt{font-size:.78rem;color:#55686d;flex:1 1 100%;order:5;padding-left:1.9em}
.fi>summary .chev{color:var(--teal)}
.fi[open]>summary{border-bottom:1px solid var(--line);background:var(--soft);border-radius:8px 8px 0 0}
.ibody{padding:12px}
.facts.one{grid-template-columns:1fr}
.food .kname{margin:0 0 8px;color:#55686d;font-size:.86rem}
@media (min-width:721px){.fi>summary .mt{flex:0 0 auto;order:0;padding-left:0}}
.fold.src>summary{background:var(--soft);color:var(--ink)}.fold.src .ft{font-size:1rem}.fold.src .cnt{background:#dfe9e9}
.ecards{margin-top:30px;scroll-margin-top:calc(var(--toph,104px) + 8px)}
.ectabs{display:flex;gap:8px;margin:0 0 10px}
.ecb{flex:1;text-align:center;font-weight:800;font-size:1.05rem;padding:10px 0;border:1px solid var(--line);border-radius:8px;background:#fff;color:var(--ink);cursor:pointer;user-select:none;-webkit-tap-highlight-color:transparent}
.ecimg{display:none;width:100%;max-width:720px;height:auto;margin:0 auto;border:1px solid var(--line);border-radius:6px}
.ecimgs{overflow:auto;-webkit-overflow-scrolling:touch}.ecimgs.ecz{display:block;text-align:left}.ecimgs.ecz .ecimg{width:230%;max-width:none;margin:0 !important;align-self:flex-start}.ecimg{cursor:zoom-in}.ecimgs.ecz .ecimg{cursor:zoom-out}
.ecards .dist{font-size:.8rem;color:#55686d;margin:8px 0 0}
.phs{display:flex;gap:6px;overflow-x:auto;margin:0 0 10px;scroll-snap-type:x proximity;scrollbar-width:none}
.phs::-webkit-scrollbar{display:none}
.ph{position:relative;flex:0 0 62%;height:190px;border-radius:8px;overflow:hidden;background:var(--soft);scroll-snap-align:start;display:block}
.phs.n1 .ph{flex-basis:100%;height:200px}.phs.n2 .ph{flex-basis:calc(50% - 3px)}
.ph img{width:100%;height:100%;object-fit:cover;display:block}
.ph span{position:absolute;left:6px;bottom:6px;background:rgba(18,52,59,.78);color:#fff;font-size:.72rem;border-radius:4px;padding:2px 7px}
@media (min-width:721px){.ph{flex-basis:calc(33.33% - 4px);height:230px}.phs.n1 .ph{flex-basis:60%;height:260px}}
.trip h2{scroll-margin-top:calc(var(--toph,104px) + 8px)}
.pickup{border:2px solid var(--accent);border-radius:10px;padding:12px;margin:0 0 14px;background:#fffaf6}
.pickup h4{margin:0 0 6px;color:#8a3d1c;font-size:1.02rem}
.plead{margin:0 0 10px;font-size:.92rem}
.pkgrid{display:grid;grid-template-columns:1fr;gap:10px;margin-bottom:10px}
.pkfig{max-width:380px;margin:0 auto;width:100%}
.pkmap{display:block;width:100%;height:auto;border:1px solid var(--line);border-radius:10px}
.pksteps{list-style:none;counter-reset:pk;margin:0;padding:0}
.pksteps li{counter-increment:pk;position:relative;padding:0 0 10px 38px;min-height:30px}
.pksteps li::before{content:counter(pk);position:absolute;left:0;top:0;width:26px;height:26px;border-radius:13px;background:var(--accent);color:#fff;font-weight:800;font-size:.85rem;display:grid;place-items:center}
.pksteps b{display:block;color:var(--ink)}.pksteps span{font-size:.9rem;color:#3d555c}
.pkalt{font-size:.88rem;background:var(--soft);border-radius:6px;padding:8px 10px;margin:10px 0 0}
.mapbtn.plain,.mapbtn.plain:first-child{background:#fff;border-color:var(--line);color:var(--ink);font-weight:600;font-size:.84rem;min-height:38px;padding:6px 12px}
.pickup .dist{font-size:.76rem;color:#6b5a3a;margin:6px 0 0}
@media (min-width:721px){.pkgrid{grid-template-columns:340px 1fr;align-items:start}.pkfig{margin:0}}
@media (max-width:420px){
.flight,.route,.place{padding:12px 10px}.pickup{padding:10px 8px}
.fbody{padding:8px}.ibody{padding:10px 8px}
.cp{gap:8px;padding:8px}.cp.big{padding:9px 8px}.cp .cl{flex-basis:4.2em}.cp .cb{padding:4px 10px}
.legs{padding:10px 8px;gap:4px}.legs .mid i{width:26px}.legs strong{font-size:1.5rem}
.tl .tt{flex-basis:4.9em}
.ph{flex-basis:70%;height:176px}
}
@media (max-width:720px){.legs strong{font-size:1.6rem}.legs .mid i{width:36px}.facts{gap:8px 10px}}
'''

JS = '''
(function(){
  function fallback(t){var a=document.createElement("textarea");a.value=t;a.setAttribute("readonly","");a.style.position="fixed";a.style.opacity="0";document.body.appendChild(a);a.select();a.setSelectionRange(0,t.length);var ok=false;try{ok=document.execCommand("copy");}catch(e){}a.remove();return ok;}
  var toast;
  function say(m){if(toast)toast.remove();toast=document.createElement("div");toast.className="toast";toast.textContent=m;document.body.appendChild(toast);var t=toast;setTimeout(function(){t.remove();},1800);}
  function done(b,t){b.classList.add("done");var c=b.querySelector(".cb");c.textContent="已複製";say("已複製："+t);setTimeout(function(){b.classList.remove("done");c.textContent="複製";},1800);}
  document.querySelectorAll(".cp").forEach(function(b){b.addEventListener("click",function(){
    var t=b.getAttribute("data-copy");
    if(navigator.clipboard&&window.isSecureContext){navigator.clipboard.writeText(t).then(function(){done(b,t);},function(){if(fallback(t))done(b,t);else say("無法自動複製，請長按文字手動複製");});}
    else if(fallback(t))done(b,t);else say("無法自動複製，請長按文字手動複製");
  });});
  document.querySelectorAll(".ecimgs").forEach(function(w){w.addEventListener("click",function(){w.classList.toggle("ecz");});});
  function topH(){var t=document.querySelector(".top");if(t)document.documentElement.style.setProperty("--toph",t.offsetHeight+"px");}
  topH();window.addEventListener("resize",topH);window.addEventListener("orientationchange",topH);
  document.querySelectorAll('input[name="mode"]').forEach(function(r){r.addEventListener("change",function(){setTimeout(topH,0);});});
  function openHash(){var id=location.hash.slice(1);if(!id)return;var el=document.getElementById(id);if(!el)return;if(el.tagName==="DETAILS")el.open=true;var f=el.closest("details.fold");if(f)f.open=true;}
  window.addEventListener("hashchange",openHash);openHash();
  document.querySelectorAll('.row2 a[href^="#"]').forEach(function(a){a.addEventListener("click",function(){var el=document.getElementById(a.getAttribute("href").slice(1));if(el&&el.tagName==="DETAILS")el.open=true;});});
})();
'''

block = f'''<!--TRIP:START-->
<style>{CSS}</style>
<div class="trip">
<h1>{e(D["title"])}　{e(D["date_label"])}</h1>
<p class="lead">{e(D["summary"])}</p>

<h2 id="plan">當日時間</h2>
<ol class="tl">{tl}</ol>

<h2 id="flight">航班</h2>
{fl}
<h3>出發前確認</h3>
<ul class="checks">{checks}</ul>

<h2 id="ride">叫車（Uber）</h2>
<p class="lead">{e(D["uber_intro"])}</p>
{rt}

{places_html}

{foods_html}

<details class="fold src" id="trip-src"><summary><span class="ft">資料來源</span><span class="cnt">{len(D["sources"])} 項</span><span class="chev" aria-hidden="true"></span></summary><div class="fbody">
<ul class="tsrc">{srcs}</ul>
<p class="note">更新日期：{e(D["updated"])}。車程與車資為估計值；航班時間以航空公司通知為準。</p>
</div></details>

{ec}
</div>
<script>{JS}</script>
<!--TRIP:END-->'''

page = open(page_path, encoding='utf-8').read()
a, b = page.index('<!--TRIP:START-->'), page.index('<!--TRIP:END-->') + len('<!--TRIP:END-->')
open(page_path, 'w', encoding='utf-8').write(page[:a] + block + page[b:])
print('trip section written:', len(D['places']), 'places,', len(D['foods']), 'foods')
