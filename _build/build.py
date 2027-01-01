"""Rebuild the KlikBrik! catalogue site.
Usage (from repo root):
  python3 _build/build.py <catalogue_values.json> [--guide <campaign_guide.json>] [--salelist <1111_sale_list.json>] [--date "text"] [--keep-prices]
--keep-prices (event-day runs, Prima 15 Nov 2026): prices, stock labels, set list, links and the "Harga per" date stay exactly as
published on the last weekly (Sunday) update; only today's campaign promo is added. Without it = full weekly update, which also
prints the price changes vs the published site (PRICE CHANGES / CHG lines) so the marketplaces can be updated once a week.
<campaign_guide.json> = values of 'Campaign Guide'!A6:J700, <1111_sale_list.json> = values of '11.11 Sale List'!A5:L600.
Only campaigns running today (Jakarta time) are put in the page.
<catalogue_values.json> = Google Sheets values result for range Catalogue!A5:N1200 (column N = Eksklusif flag)
of KlikBrik_Workbook (1tOwj3ar0kDT-qIenjcNpvpceLjm7aQiBOuVLZ01hXdE), as {"values":[[...],...]}.
Only public columns are used: set no, name, theme, where to sell, Shopee, Tokopedia,
IG/DM price, official store price (shown as "Harga Pasaran"), status, put in catalogue, Stok KlikBrik (col M).
Photos: any img/<setno>.jpg (Prima's own template photos) is used instead of the online photo.
"""
import json, os, sys, shutil, datetime
B = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(B)
import argparse
ap = argparse.ArgumentParser(); ap.add_argument('catalogue'); ap.add_argument('--guide'); ap.add_argument('--salelist'); ap.add_argument('--date'); ap.add_argument('--keep-prices', action='store_true')
A = ap.parse_args()
src = json.load(open(A.catalogue))
if isinstance(src, list): src = json.loads(src[0]['text']) if 'text' in src[0] else {'values': src}
# The catalogue passed row 1000 on 1 Jan 2027: a read that stops at row 1000 would silently drop the last sets from the site.
if len(src['values']) >= 995 and str(src.get('range', '')).endswith('1000'):
    sys.exit("ABORT: the catalogue was read only to row 1000 - read Catalogue!A5:N1200 and run again, site NOT changed")
BULAN = "Januari Februari Maret April Mei Juni Juli Agustus September Oktober November Desember".split()
d = (datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None) + datetime.timedelta(hours=7)).date()  # Jakarta
updated = A.date or f"{d.day} {BULAN[d.month-1]} {d.year}"
def n(s):
    s = (s or '').replace('Rp', '').replace(',', '').replace('.', '').strip()
    return int(s) if s.isdigit() else None
out = []; allrows = {}
for r in src['values']:
    r = list(r) + [''] * 14
    if r[0].strip().isdigit(): allrows[r[0].strip()] = r
    if r[10] != 'Yes' or not r[0] or r[0] == 'Set No': continue
    theme = r[2].strip(); theme = 'Ideas' if theme.lower() == 'ideas' else theme
    o = dict(n=r[0].strip(), name=r[1].strip(), theme=theme, ch='dm' if r[3].startswith('DM') else 'all',
             shp=n(r[4]), tok=n(r[5]), dm=n(r[6]), ref=n(r[7]), st=r[9].strip(), rs=1 if r[12].strip()=='Ready stock' else 0)
    if o['dm']: out.append(o)
best = {}
for o in out:
    if o['n'] not in best or o['dm'] < best[o['n']]['dm']: best[o['n']] = o
out = list(best.values())
if len(out) < 100: sys.exit(f"ABORT: only {len(out)} sets parsed - check the sheet export, site NOT changed")
import re
def published():
    try:
        h = open(os.path.join(R, 'index.html')).read()
        data = json.loads(re.search(r'const DATA = (\[.*?\]);\n', h, re.S).group(1))
        m = re.search(r'Harga per ([^.<]+)\.', h)
        return data, (m.group(1).strip() if m else None)
    except Exception:
        return None, None
pub, pub_date = published()
if A.keep_prices:
    if not pub or len(pub) < 100: sys.exit("ABORT: --keep-prices but the published page could not be read, site NOT changed")
    out = [dict(o) for o in pub if not o.get('x')]  # frozen weekly data (promo-only sets of old campaigns dropped)
    updated = A.date or pub_date or updated
# (Runs BEFORE the campaign step, so these sets are never flagged as promo-only 'x' and dropped after the campaign - fix 1 Dec 2026.)
# Sets Prima asked to keep on the site even when the sheet leaves them out (_build/catalogue_overrides.json).
_ov = os.path.join(B, 'catalogue_overrides.json')
if os.path.exists(_ov) and not A.keep_prices:
    have = {o['n'] for o in out}
    for sn, it in json.load(open(_ov)).get('include', {}).items():
        if sn in have or sn not in allrows: continue
        r = allrows[sn]; th = r[2].strip()
        out.append(dict(n=sn, name=r[1].strip(), theme='Ideas' if th.lower()=='ideas' else th, ch=it.get('ch', 'all'),
                        shp=it.get('shp'), tok=it.get('tok'), dm=it['dm'], ref=n(r[7]), st=it.get('st', r[9].strip()),
                        rs=1 if r[12].strip()=='Ready stock' else 0))
        have.add(sn)
camps = []
if A.guide:
    sys.path.insert(0, B); import campaigns
    camps = campaigns.active(A.guide, A.salelist)
    have = {o['n'] for o in out}
    for c in camps:
        for sn, it in c['items'].items():
            if sn in have or sn not in allrows: continue
            r = allrows[sn]; th = r[2].strip()
            out.append(dict(n=sn, name=r[1].strip(), theme='Ideas' if th.lower()=='ideas' else th,
                            ch='dm' if it['mkt']=='none' else 'all', shp=it.get('shpN'), tok=it.get('tokN'),
                            dm=it['dmN'], ref=n(r[7]), st=r[9].strip(), rs=1 if r[12].strip()=='Ready stock' else 0, x=1))
            have.add(sn)
# Fixed DM / website prices Prima set herself ("price" in catalogue_overrides.json), applied on every build until removed.
if os.path.exists(_ov):
    for sn, it in json.load(open(_ov)).get('price', {}).items():
        for o in out:
            if o['n'] == sn and not o.get('x'):
                for f in ('dm', 'shp', 'tok', 'ref'):
                    if f in it: o[f] = it[f]
# Retired & Eksklusif page (Prima, 27 Nov 2026): flag the sets listed in catalogue_overrides.json "exclusive" (both modes);
# entries with their own "dm" are added to the site even when the sheet leaves them out (e.g. 76417 Gringotts).
if os.path.exists(_ov):
    have = {o['n']: o for o in out}
    for sn, it in json.load(open(_ov)).get('exclusive', {}).items():
        if sn.startswith('_'): continue
        if sn not in have and it.get('dm') and sn in allrows:
            r = allrows[sn]; th = r[2].strip()
            o = dict(n=sn, name=r[1].strip(), theme='Ideas' if th.lower()=='ideas' else th, ch=it.get('ch', 'dm'),
                     shp=None, tok=None, dm=it['dm'], ref=n(r[7]), st=it.get('st', r[9].strip()),
                     rs=1 if r[12].strip()=='Ready stock' else 0)
            out.append(o); have[sn] = o
        if sn in have:
            have[sn]['ex'] = 1
            if it.get('dm'): have[sn]['dm'] = it['dm']
# Automatic Retired & Eksklusif (Prima, 1 Dec 2026): every set whose sheet status is "Retired" (Admin H) or that is ticked in
# Admin BB "EKSKLUSIF (website)" (-> Catalogue column N = "Eksklusif") goes on that page by itself, in both modes.
for o in out:
    r = allrows.get(o['n'])
    if r and not o.get('x') and ((len(r) > 9 and r[9].strip() == 'Retired') or (len(r) > 13 and r[13].strip() == 'Eksklusif')):
        o['ex'] = 1
# Pre-order page (Prima, 1 Dec 2026): _build/preorder.json holds LEGO.com SG release dates. A set released AFTER today
# (Jakarta) is a real pre-order: st "Pre-order" + po = release date, PO price ("price" / "add"), shown on #preorder grouped
# by release month. On release day it becomes a normal set by itself. Sets the sheet calls "Pre-order" but LEGO already
# sells ("released", or a release date that has passed) are shown as normal sets. Works in both full and --keep-prices builds.
_po = os.path.join(B, 'preorder.json')
if os.path.exists(_po):
    PO = json.load(open(_po)); today = d.isoformat()
    have = {o['n']: o for o in out}
    for sn, it in PO.get('add', {}).items():
        if sn in have: continue
        if sn in allrows and allrows[sn][10] == 'Yes': continue  # sheet has it now -> sheet row wins
        o = dict(n=sn, name=it['name'], theme=it['theme'], ch='dm', shp=None, tok=None, dm=it['dm'], ref=None,
                 st='Available', rs=0)
        out.append(o); have[sn] = o
    rel = PO.get('release', {}); released = set(PO.get('released', []))
    for o in out:
        if o.get('x'): continue
        r = rel.get(o['n'])
        if r and r > today:
            o['st'] = 'Pre-order'; o['po'] = r; o['rs'] = 0
            pr = PO.get('price', {}).get(o['n']) or PO.get('add', {}).get(o['n'], {}).get('dm')
            if pr: o['dm'] = pr
        else:
            o.pop('po', None)
            if o.get('st') == 'Pre-order' and (r or o['n'] in released): o['st'] = 'Available'
    SHIP = PO.get('ship', {})
else:
    SHIP = {}
# Direct links to each set's own Shopee / Tokopedia listing (_build/marketplace_links.json).
_ml = os.path.join(B, 'marketplace_links.json')
if os.path.exists(_ml) and not A.keep_prices:
    ml = json.load(open(_ml))
    for o in out:
        if o['n'] in ml.get('shopee', {}): o['su'] = ml['shopee'][o['n']]
        if o['n'] in ml.get('tokopedia', {}): o['tu'] = ml['tokopedia'][o['n']]
# Only show a marketplace where the set really has a listing (Prima, 15 Nov 2026).
for o in out:
    if not o.get('su'): o['shp'] = None
    if not o.get('tu'): o['tok'] = None
    if o['ch'] == 'all' and not (o.get('su') or o.get('tu')): o['ch'] = 'dm'
# Weekly report: what changed vs the published site (only on full updates).
if pub and not A.keep_prices:
    old = {o['n']: o for o in pub if not o.get('x')}; cnt = dict(dm=0, shp=0, tok=0); sets = 0
    for o in sorted(out, key=lambda o: o['n']):
        if o.get('x'): continue
        p = old.get(o['n'])
        if not p: print(f"CHG {o['n']} {o['name']}: NEW on site"); continue
        ch = [f"{f} {p.get(f)}->{o.get(f)}" for f in ('dm', 'shp', 'tok') if p.get(f) != o.get(f)]
        if p.get('rs') != o.get('rs'): ch.append('ready stock' if o.get('rs') else 'now pre-order')
        if ch:
            sets += 1; print(f"CHG {o['n']} {o['name']}: " + ', '.join(ch))
            for f in cnt: cnt[f] += p.get(f) != o.get(f)
    gone = sorted(set(old) - {o['n'] for o in out})
    for sn in gone: print(f"CHG {sn} {old[sn]['name']}: REMOVED from site")
    print(f"PRICE CHANGES vs last published: {sets} sets changed (DM {cnt['dm']}, Shopee {cnt['shp']}, Tokopedia {cnt['tok']}), {len(gone)} removed")
# Testimoni (Prima, 1 Dec 2026): _build/testimoni.json -> homepage section + matching set pages.
_ts = os.path.join(B, 'testimoni.json')
TESTI = json.load(open(_ts)) if os.path.exists(_ts) else {'items': []}
TESTI = {'google': TESTI.get('google'), 'rating': TESTI.get('rating'), 'count': TESTI.get('count'), 'reviews': TESTI.get('reviews', []), 'items': [it for it in TESTI.get('items', []) if os.path.exists(os.path.join(R, 'img', 'testi', it['img'] + '.jpg'))]}
# A campaign's marketplace sale price must be below that set's published Shopee/Tokopedia price, else it is dropped
# (the card would show a "sale" price above the normal one; Dec 2026: 12.12 prices vs last Sunday's site prices).
_pub = {o['n']: o for o in out}
for c in camps:
    for sn, it in c['items'].items():
        o = _pub.get(sn, {})
        for k, nk in (('shpS', 'shp'), ('tokS', 'tok')):
            if it.get(k) and not it.get(nk + 'N') and o.get(nk) and it[k] >= o[nk]:
                print(f"NOTE {c['name']} {sn}: {k} {it[k]} >= site {nk} {o[nk]} -> marketplace sale price dropped"); it[k] = None
photos = sorted(f[:-4] for f in os.listdir(os.path.join(R, 'img')) if f.endswith('.jpg'))
t = open(os.path.join(B, 'template.html')).read()
# Flash sale with an exact end time (Prima, 12 Dec 2026): _build/flash.json, the page hides it after "end".
_fp = os.path.join(B, 'flash.json'); FLASH = json.load(open(_fp)) if os.path.exists(_fp) else None
html = (t.replace('__FLASH__', json.dumps(FLASH, ensure_ascii=False, separators=(',', ':')))
         .replace('__PHOTOS__', json.dumps(photos))
         .replace('__DATA__', json.dumps(out, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/'))
         .replace('__CAMP__', json.dumps(camps, separators=(',', ':')))
         .replace('__SHIP__', json.dumps(SHIP, ensure_ascii=False))
         .replace('__TESTI__', json.dumps(TESTI, ensure_ascii=False))
         .replace('__REF_LABEL__', 'Harga Pasaran').replace('__UPDATED__', updated))
open(os.path.join(R, 'index.html'), 'w').write(html)
for f in ['logo-white.svg', 'wordmark-orange.png']: shutil.copy(os.path.join(B, f), R)
# One landing page per set (set/<no>/), same data as the catalogue page.
sys.path.insert(0, B); import set_pages
set_pages.SHIP = SHIP; set_pages.TESTI = TESTI
n_pages, n_specs = set_pages.build(R, out, camps, set(photos), updated)
import landing  # campaign landing pages (campaign_overrides.json "page", e.g. santa/ - Prima 6 Dec 2026)
for c in camps:
    if c.get('page'): print(f"landing page {c['page']}: {landing.build(R, c, out, set(photos))} sets")
# New sets get a marketplace photo + Brickset specs via the "Marketplace assets" GitHub Action.
_st = os.path.join(R, '_marketplace', 'sets.txt')
if os.path.exists(_st):
    known = [l.strip() for l in open(_st) if l.strip()]
    new = sorted({o['n'] for o in out} - set(known))
    if new:
        open(_st, 'w').write('\n'.join(known + new) + '\n')
print(f"OK: {len(out)} sets, {n_pages} set pages ({n_specs} with specs), {len(photos)} own photos, campaigns today: {[(c['name'], len(c['items'])) for c in camps] or 'none'}, updated {updated}")
