"""Parse Campaign Guide (+ optional 11.11 Sale List) into active campaigns for the site.
Only campaigns running TODAY (Asia/Jakarta) are returned, so future sale prices never
appear in the public page before the campaign starts."""
import json, re, datetime
MON = {m: i+1 for i, m in enumerate("jan feb mar apr may jun jul aug sep oct nov dec".split())}
def n(s):
    s = (s or '').replace('Rp', '').replace(',', '').replace('.', '').strip()
    return int(s) if s.isdigit() else None
def load(path):
    src = json.load(open(path))
    if isinstance(src, list): src = json.loads(src[0]['text']) if 'text' in src[0] else {'values': src}
    return src['values']
def parse_dates(s):
    s = s.replace('–', '-').replace('—', '-').strip()
    m = re.match(r'(\d{1,2})(?:\s*([A-Za-z]{3})[a-z]*)?(?:\s*(\d{4}))?\s*-\s*(\d{1,2})\s*([A-Za-z]{3})[a-z]*\s*(\d{4})', s)
    if m:
        d1, m1, y1, d2, m2, y2 = m.groups()
        e = datetime.date(int(y2), MON[m2.lower()], int(d2))
        return datetime.date(int(y1 or y2), MON[(m1 or m2).lower()], int(d1)), e
    m = re.match(r'(\d{1,2})\s*([A-Za-z]{3})[a-z]*\s*(\d{4})', s)
    if m:
        d = datetime.date(int(m.group(3)), MON[m.group(2).lower()], int(m.group(1))); return d, d
    return None, None
def overrides():
    # Campaign date changes not (yet) in the sheet, e.g. an extension. {"<name>": {"start": "YYYY-MM-DD", "end": "YYYY-MM-DD"}}
    import os
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'campaign_overrides.json')
    return json.load(open(p)) if os.path.exists(p) else {}
def active(guide_path, salelist_path=None, today=None):
    ov = overrides()
    today = today or (datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None) + datetime.timedelta(hours=7)).date()
    tok = {}
    if salelist_path:
        for r in load(salelist_path):
            r = list(r) + [''] * 14
            if r[0].strip().isdigit(): tok[r[0].strip()] = (n(r[10]), n(r[11]), n(r[8]), n(r[9]))  # Toko N/S, Shopee N/S
    camps = {}
    for r in load(guide_path):
        r = list(r) + [''] * 12
        name, dates, setno = r[0].strip(), r[1].strip(), r[2].strip()
        if not name or not setno.isdigit(): continue
        s, e = parse_dates(dates)
        o = ov.get(name, {})
        if s and o.get('start'): s = datetime.date.fromisoformat(o['start'])
        if s and o.get('end'): e = datetime.date.fromisoformat(o['end'])
        if not s or not (s <= today <= e): continue
        flag = r[5].lower()
        mkt = 'none' if 'do not' in flag else ('shopee' if 'shopee only' in flag else 'all')
        dmN, dmS = n(r[8]), n(r[9])
        if not dmN or not dmS or dmS >= dmN: continue
        it = dict(disc=r[4].strip(), dmN=dmN, dmS=dmS, mkt=mkt)
        if mkt != 'none':
            tn, ts, sn_, ss = tok.get(setno, (None,) * 4) if name == '11.11' else (None,) * 4
            it['shpN'], it['shpS'] = (sn_, ss) if ss else (n(r[6]), n(r[7]))
            if mkt == 'all':
                it['tokN'], it['tokS'] = (tn, ts) if ts else (n(r[6]), n(r[7]))
        c = camps.setdefault(name, dict(name=name, start=s.isoformat(), end=e.isoformat(), items={}))
        c['items'][setno] = it
    # Per-set sale prices Prima gave in a campaign's own tab (_build/campaign_prices.json, e.g. 'Black Friday 2026' tab:
    # DM, Shopee AND Tokopedia sale prices). They replace the Campaign Guide's prices for that campaign while it runs;
    # Shopee/Tokopedia normal prices = the set's published site price.
    import os
    pp = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'campaign_prices.json')
    cp = json.load(open(pp)) if os.path.exists(pp) else {}
    # A campaign can also live only here (Prima, 6 Dec 2026: Santa Sale): dates in campaign_overrides.json
    # ("start" + "end", optional "page" = its own landing page) + its prices in campaign_prices.json, no Campaign Guide rows.
    for name, o in ov.items():
        if name in camps or name not in cp or not (o.get('start') and o.get('end')): continue
        s, e = datetime.date.fromisoformat(o['start']), datetime.date.fromisoformat(o['end'])
        if s <= today <= e: camps[name] = dict(name=name, start=s.isoformat(), end=e.isoformat(), items={})
    for name, c in camps.items():
        if ov.get(name, {}).get('page'): c['page'] = ov[name]['page']
        for sn, it in cp.get(name, {}).items():
            g = c['items'].get(sn, {})
            new = dict(disc=it['disc'], dmN=it['dmN'], dmS=it['dmS'], mkt=it['mkt'])
            if it.get('gift'):  # Gratis Set: NORMAL price (no BF discount) + a free bonus set
                new.update(gift=it['gift'], giftNo=it['giftNo'], shpN=it.get('shpN'), shpS=None, tokN=it.get('tokN'), tokS=None)
            elif it['mkt'] != 'none':
                new['shpN'], new['shpS'] = None, it.get('shpS')  # normal = published site price
                new['tokN'], new['tokS'] = None, it.get('tokS')
            c['items'][sn] = new
        # Paket Bonus bundles (main set + free bonus set, one price per channel)
        bl = cp.get('_bundles', {}).get(name)
        if bl: c['bundles'] = bl
    # The site shows ONE campaign at a time (the first running one). Overlapping campaigns (Prima, 11 Dec 2026: 12.12 on
    # 12-13 Dec inside Santa Sale 6-31 Dec): "priority" (higher first) picks the one shown, and "merge": [names] carries
    # the other campaign's sets into it, so no set loses its promo; for a set in both, the lower DM sale price wins.
    for name, c in camps.items():
        for other in ov.get(name, {}).get('merge', []):
            for sn, it in camps.get(other, {}).get('items', {}).items():
                if sn not in c['items'] or (it.get('dmS') and it['dmS'] < (c['items'][sn].get('dmS') or 10**12)):
                    c['items'][sn] = dict(it)
    return sorted(camps.values(), key=lambda c: -ov.get(c['name'], {}).get('priority', 0))
