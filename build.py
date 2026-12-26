#!/usr/bin/env python3
"""標案競爭情報儀表板：從標案王（/workspace/tender-king/site/data/d）已決標資料重算統計，輸出靜態網站到 public/。
只讀標案王資料，不改標案王。輸出的 JSON 不含時間戳（meta.json 除外），沒變的分片檔內容不變，git 只記錄差異。
用法：python3 build.py"""
import json, glob, os, re, zlib, collections, shutil, html, datetime, math
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
SRC = os.environ.get('TK_DATA', '/workspace/tender-king/site/data')
OUT = 'docs'; WEB = 'web'; HOST = 'https://web6.subsidyking.tw'
SH = {'u': 256, 'v': 2048, 'c': 16, 'k': 32}
KW = ('清潔 保全 資訊系統 網站 軟體 資安 雲端 人工智慧 大數據 伺服器 網路 電腦 印表機 影印 監視 通訊 '
      '空調 冷氣 消防 電梯 照明 路燈 太陽光電 節能 充電 電動 變壓器 發電機 電纜 機電 '
      '道路 橋梁 排水 污水 自來水 管線 鋪面 標線 號誌 停車 校舍 修繕 拆除 耐震 補強 屋頂 防水 景觀 綠化 植栽 公園 '
      '規劃設計 監造 測量 委託設計 檢測 環境監測 水質 空氣品質 廢棄物 清運 消毒 防疫 除蟲 '
      '印刷 活動 展覽 行銷 廣告 影片 教育訓練 課程 午餐 餐飲 食材 藥品 醫療器材 疫苗 儀器 實驗室 '
      '車輛 油料 保險 租賃 運輸 物流 船 港 機場 鐵路 捷運 無人機 '
      '家具 制服 被服 文具 糧食 長照 托育 社福 調查 委託研究 評估 稽核 顧問 法律 會計 翻譯 人力 派遣 保養 維護 '
      '運動 球場 游泳池 圖書 博物館 文化 古蹟 觀光 農業 漁業 林業').split()
def crc(s): return zlib.crc32(s.encode('utf-8')) & 0xffffffff
def shard(t, s): return crc(s) % SH[t]
def hexid(s): return format(crc(s), '08x')
def tnorm(t): return re.sub(r'\W', '', re.sub(r'[（(][^）)]*(次|公告|招標|更正|流標|廢標)[^）)]*[）)]|第[一二三四五六七八九十\d]+次|重新招標|再公告|重行招標', '', t))
def clean(t): return re.sub(r'(?i)pdf', '電子檔', t or '')
def dump(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    s = json.dumps(obj, ensure_ascii=False, separators=(',', ':'), sort_keys=True)
    if os.path.exists(path) and open(path, encoding='utf-8').read() == s: return
    open(path, 'w', encoding='utf-8').write(s)
# ---- 讀資料 ----
C = []   # (title, unit, cat, subcat, budget, winners, amt, nb, date, url)
dmin, dmax = 99999999, 0
files = sorted(glob.glob(SRC + '/d/*.json'), key=lambda p: int(os.path.basename(p)[:-5]))
if not files: raise SystemExit('找不到標案王資料：' + SRC)
for f in files:
    for d in json.load(open(f, encoding='utf-8')):
        if d[8] != '已決標' or not d[9]: continue
        w = tuple(dict.fromkeys(x.strip() for x in d[9].split('、') if x.strip()))
        if not w: continue
        nb = len([x for x in (d[13] or '').split('、') if x.strip()])
        dt = int(d[12] or 0); dmin = min(dmin, dt); dmax = max(dmax, dt)
        C.append((clean(d[0]), d[1], d[3] or '其他', d[4] or (d[3] or '其他'), int(d[5] or 0), w, int(d[10] or 0), nb, dt, d[11] or ''))
C.sort(key=lambda c: (c[8], c[1], c[0]))
print('已決標案件', len(C))
def stats(t, name, idx):
    n = len(idx); amt = bud = rb = ra = 0; nbs = nbn = single = 0
    Y = collections.defaultdict(lambda: [0, 0, 0, 0, 0, 0])  # n, amt, nbsum, nbn, ra, rb
    vn = collections.Counter(); va = collections.Counter(); un = collections.Counter(); ua = collections.Counter()
    cn = collections.Counter(); ca = collections.Counter()
    for i in idx:
        ti, u, cat, sc, b, w, a, nb, dt, url = C[i]; y = str(dt)[:4]; yy = Y[y]
        amt += a; yy[0] += 1; yy[1] += a
        if nb: nbs += nb; nbn += 1; yy[2] += nb; yy[3] += 1; single += (nb == 1)
        if a > 0 and b > 0 and 0.05 <= a / b <= 1.5: ra += a; rb += b; yy[4] += a; yy[5] += b
        for v in w: vn[v] += 1; va[v] += a / len(w)
        un[u] += 1; ua[u] += a; cn[sc] += 1; ca[sc] += a
    tot = sum(va.values()) or 0
    base = va if tot > 0 else vn; bt = sum(base.values()) or 1
    shares = sorted((x / bt for x in base.values()), reverse=True)
    o = {'t': t, 'name': name, 'n': n, 'amt': amt, 'ratio': round(ra / rb, 4) if rb else None,
         'nb': round(nbs / nbn, 2) if nbn else None, 'single': round(single / nbn, 4) if nbn else None,
         'nv': len(vn), 'hhi': round(sum(s * s for s in shares) * 10000), 'cr1': round(shares[0], 4) if shares else 0,
         'cr3': round(sum(shares[:3]), 4),
         'y': {y: [v[0], v[1], round(v[2] / v[3], 2) if v[3] else None, round(v[4] / v[5], 4) if v[5] else None] for y, v in sorted(Y.items())}}
    if t != 'v': o['tv'] = [[v, vn[v], round(va[v])] for v, _ in sorted(vn.items(), key=lambda x: (-va[x[0]], -x[1], x[0]))[:20]]
    if t != 'u': o['tu'] = [[u, un[u], ua[u]] for u, _ in sorted(un.items(), key=lambda x: (-ua[x[0]], -x[1], x[0]))[:15]]
    if t != 'c': o['tc'] = [[c, cn[c], ca[c]] for c, _ in sorted(cn.items(), key=lambda x: (-ca[x[0]], -x[1], x[0]))[:8]]
    if t != 'v':  # 同一案（同機關＋同案名去掉次別）同一廠商連續得標
        g = collections.defaultdict(list)
        for i in idx:
            k = tnorm(C[i][0])
            if len(k) >= 4: g[(C[i][1], k)].append(i)
        rep = []
        for (u, k), L in g.items():
            if len(L) < 2: continue
            best = cur = 1; bv = None; run = []
            for a_, b_ in zip(L, L[1:]):
                common = set(C[a_][5]) & set(C[b_][5])
                if common and C[b_][8] != C[a_][8]:
                    cur += 1; run = common
                    if cur > best: best = cur; bv = sorted(common)[0]
                else: cur = 1
            if best >= 2: rep.append([C[L[-1]][0], bv, best, u, C[L[-1]][8]])
        rep.sort(key=lambda r: (-r[2], -r[4], r[0])); o['rep'] = rep[:15]; o['repn'] = len(rep)
    rc = sorted(idx, key=lambda i: -C[i][8])[:10 if t == 'v' else 12]
    o['rc'] = [[C[i][8], C[i][0], C[i][1], '、'.join(C[i][5]), C[i][6], C[i][4], C[i][7], C[i][9]] for i in rc]
    return o
groups = {'u': collections.defaultdict(list), 'v': collections.defaultdict(list), 'c': collections.defaultdict(list), 'k': collections.defaultdict(list)}
for i, c in enumerate(C):
    groups['u'][c[1]].append(i); groups['c'][c[3]].append(i)
    for v in c[5]: groups['v'][v].append(i)
    for k in KW:
        if k in c[0]: groups['k'][k].append(i)
if os.path.isdir(OUT + '/data'): pass
os.makedirs(OUT + '/data', exist_ok=True)
IDX = {}; ALL = {}
for t, G in groups.items():
    sh = collections.defaultdict(dict); idx = []
    for name, L in G.items():
        o = stats(t, name, L); sh[shard(t, name)][name] = o
        idx.append([name, o['n'], o['amt']])
        ALL[(t, name)] = o
    for k in range(SH[t]): dump(f'{OUT}/data/{t}/{k}.json', sh.get(k, {}))
    idx.sort(key=lambda x: (-x[1], x[0])); IDX[t] = idx
    dump(f'{OUT}/data/{t}idx.json', [[x[0], x[1]] for x in idx] if t == 'v' else idx)
    print(t, len(idx))
# ---- 總覽 ----
tot_amt = sum(c[6] for c in C)
yrs = collections.defaultdict(lambda: [0, 0])
for c in C: y = str(c[8])[:4]; yrs[y][0] += 1; yrs[y][1] += c[6]
hot = [ [x['name'], x['n'], x['amt'], x['hhi'], x['cr1'], x['tv'][0][0] if x['tv'] else ''] for (t, nm), x in ALL.items() if t == 'u' and x['n'] >= 100 ]
hot.sort(key=lambda r: (-r[3], -r[1]))
meta = {'n': len(C), 'amt': tot_amt, 'from': dmin, 'to': dmax, 'units': len(IDX['u']), 'vendors': len(IDX['v']), 'cats': len(IDX['c']),
        'y': {k: v for k, v in sorted(yrs.items())}, 'kw': [x[0] for x in IDX['k']], 'sh': SH,
        'topu': sorted(IDX['u'], key=lambda x: -x[2])[:20], 'topv': sorted(IDX['v'], key=lambda x: -x[2])[:20],
        'topc': sorted(IDX['c'], key=lambda x: -x[2])[:15], 'conc': hot[:20],
        'built': datetime.datetime.now().strftime('%Y-%m-%d %H:%M')}
dump(OUT + '/data/meta.json', meta)
# ---- 網頁 ----
def ymd(d): s = str(d); return f'{s[:4]}/{s[4:6]}/{s[6:]}'
def yi(a): return f'{a/1e8:,.1f} 億元' if a >= 1e8 else f'{a/1e4:,.0f} 萬元'
tpl = open(WEB + '/page.html', encoding='utf-8').read()
V = str(crc(open(WEB + '/app.js', encoding='utf-8').read() + open(WEB + '/style.css', encoding='utf-8').read()))
for f in ('app.js', 'style.css', 'favicon.svg'): shutil.copy(f'{WEB}/{f}', f'{OUT}/{f}')
open(OUT + '/CNAME', 'w').write('web6.subsidyking.tw\n')
PERIOD = f'{ymd(dmin)}–{ymd(dmax)}'
def page(path, title, desc, ent, noscript, ld, bc=None):
    url = HOST + '/' + (path if path != 'index.html' else '')
    h = (tpl.replace('__TITLE__', html.escape(title)).replace('__DESC__', html.escape(desc, quote=True))
         .replace('__URL__', url).replace('__ENT__', json.dumps(ent, ensure_ascii=False).replace('</', '<\\/'))
         .replace('__NOSCRIPT__', noscript).replace('__LD__', json.dumps(ld, ensure_ascii=False).replace('</', '<\\/'))
         .replace('__BC__', '<script type="application/ld+json">' + json.dumps(bc, ensure_ascii=False).replace('</', '<\\/') + '</script>' if bc else '')
         .replace('__V__', V).replace('__PERIOD__', PERIOD).replace('__BUILT__', meta['built']))
    os.makedirs(os.path.dirname(OUT + '/' + path) or OUT, exist_ok=True)
    p = OUT + '/' + path
    if not (os.path.exists(p) and open(p, encoding='utf-8').read() == h): open(p, 'w', encoding='utf-8').write(h)
    return url
ORG = {'@type': 'Organization', 'name': '仁禾資訊管理', 'email': 'tommyliu2009@gmail.com'}
desc0 = f'用政府電子採購網決標公告分析 {len(C):,} 件標案（{PERIOD}）：依機關、採購類別、關鍵字查歷年得標廠商排行、決標金額、平均投標家數、得標集中度與決標價比。'
urls = [page('index.html', '標案競爭情報儀表板｜機關得標廠商、決標金額與競爭分析', desc0, None,
             f'<h1>標案競爭情報儀表板</h1><p>{html.escape(desc0)}</p>',
             {'@context': 'https://schema.org', '@type': 'WebSite', 'name': '標案競爭情報', 'url': HOST + '/', 'description': desc0, 'inLanguage': 'zh-Hant-TW', 'publisher': ORG},
             {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': '標案競爭情報', 'item': HOST + '/'}]})]
TN = {'u': '機關', 'v': '廠商', 'c': '採購類別', 'k': '關鍵字'}
seo = [('u', x[0]) for x in IDX['u'][:500]] + [('c', x[0]) for x in IDX['c']] + [('k', x[0]) for x in IDX['k']] + [('v', x[0]) for x in sorted(IDX['v'], key=lambda x: -x[2])[:300]]
keep = set()
for t, nm in seo:
    o = ALL[(t, nm)]; p = f'{t}/{hexid(nm)}.html'; keep.add(p)
    top = '、'.join(x[0] for x in (o.get('tv') or o.get('tu') or [])[:3])
    if t == 'v':
        title = f'{nm} 得標紀錄與承攬機關分析｜標案競爭情報'
        desc = f'{nm} 於 {PERIOD} 共得標 {o["n"]:,} 件，決標總額約 {yi(o["amt"])}，主要承攬機關：{top}。'
    else:
        lab = {'u': '', 'c': '類', 'k': '相關'}[t]
        title = f'{nm}{lab}標案得標廠商分析｜決標金額與競爭程度｜標案競爭情報'
        desc = (f'{nm}{lab}標案 {PERIOD} 共 {o["n"]:,} 件決標，決標總額約 {yi(o["amt"])}'
                + (f'，平均投標 {o["nb"]} 家' if o['nb'] else '') + f'，主要得標廠商：{top}。')
    ld = {'@context': 'https://schema.org', '@type': 'Dataset', 'name': title.split('｜')[0], 'description': desc, 'url': HOST + '/' + p,
          'inLanguage': 'zh-Hant-TW', 'creator': ORG, 'isBasedOn': '政府電子採購網決標公告', 'temporalCoverage': f'{ymd(dmin)[:10].replace("/", "-")}/{ymd(dmax).replace("/", "-")}'}
    bc = {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': '標案競爭情報', 'item': HOST + '/'}, {'@type': 'ListItem', 'position': 2, 'name': f'{TN[t]}：{nm}', 'item': HOST + '/' + p}]}
    urls.append(page(p, title, desc, {'t': t, 'name': nm}, f'<h1>{html.escape(title.split("｜")[0])}</h1><p>{html.escape(desc)}</p>', ld, bc))
for t in 'ucvk':  # 移除不再列入的舊靜態頁
    for f in glob.glob(f'{OUT}/{t}/*.html'):
        if os.path.relpath(f, OUT) not in keep: os.remove(f)
today = datetime.date.today().isoformat()
open(OUT + '/sitemap.xml', 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
    ''.join(f'<url><loc>{u}</loc><lastmod>{today}</lastmod></url>\n' for u in urls) + '</urlset>\n')
open(OUT + '/robots.txt', 'w').write(f'User-agent: *\nAllow: /\nSitemap: {HOST}/sitemap.xml\n')
open(OUT + '/llms.txt', 'w', encoding='utf-8').write(f"""# 標案競爭情報儀表板
> {desc0}

- 網址：{HOST}/
- 資料來源：政府電子採購網決標公告（經標案王彙整），每日更新；目前涵蓋 {PERIOD}，共 {len(C):,} 件已決標案件、{len(IDX['u']):,} 個機關、{len(IDX['v']):,} 家得標廠商。
- 指標：得標件數、決標金額（多家共同得標時金額平均分攤）、平均投標家數、單一廠商投標比例、HHI 得標集中度、前三大廠商占比、決標價比（決標金額÷預算，只計 5%–150% 的案件）、同一案連續得標。
- 查詢方式：首頁搜尋機關、廠商、採購類別或熱門關鍵字。

## 頁面類型
- [首頁]({HOST}/)：搜尋入口與指標說明
- 機關頁（/u/）：單一機關歷年決標案件的得標廠商排行、決標金額與競爭程度
- 採購類別頁（/c/）：同一採購類別的得標廠商排行與競爭程度
- 關鍵字頁（/k/）：同一關鍵字相關標案的得標廠商排行與競爭程度
- 廠商頁（/v/）：單一廠商的得標紀錄與承攬機關分析
- 完整頁面清單：{HOST}/sitemap.xml

## 指標說明補充
- HHI 以得標金額占比計算，2,500 以上為高度集中。
- 統計僅供參考，實際內容以政府電子採購網公告為準。

## 姊妹站
- [標案王](https://www.bidking.tw/)
- [政府金流網](https://moneyflow.tw/)

## 維護與聯絡
- 維護單位：仁禾資訊管理
- Email：tommyliu2009@gmail.com
- Line 帳號：tommyliu2009
""")
open(OUT + '/404.html', 'w', encoding='utf-8').write(open(OUT + '/index.html', encoding='utf-8').read())
print('頁面', len(urls), '完成', meta['built'])
