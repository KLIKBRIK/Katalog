"""Rebuild one campaign in _build/campaign_prices.json from a plain team-sheet price tab (Prima, 11 Dec 2026: 'Sale 12.12'):
  python3 _build/campaign_simple.py "12.12" <tab.json> [--min 5]
<tab.json> = values of 'KlikBrik Team Penjualan'!'Sale 12.12'!A1:I400 with columns
  No. Set | Nama Set | Normal DM/IG | Sale DM/IG | Normal Tokopedia | Sale Tokopedia | Normal Shopee | Sale Shopee | Diskon
Rows with a Diskon below --min % (default 5) are left out (same rule as the customer price list).
A marketplace sale price is used only when it is below that channel's normal price; no marketplace discount -> DM only.
Only public prices are written (no cost / margin)."""
import json, re, sys, os
B = os.path.dirname(os.path.abspath(__file__))
a = sys.argv[1:]
mn = 5.0
if '--min' in a:
    i = a.index('--min'); mn = float(a[i + 1]); del a[i:i + 2]
name, tab_p = a[:2]
d = json.load(open(tab_p)); d = d['values'] if isinstance(d, dict) else d
def n(s):
    s = re.sub(r'\D', '', s or ''); return int(s) if s else None
items = {}
for r in d:
    if not r or not r[0].strip().isdigit(): continue
    r = list(r) + [''] * 9
    sn = r[0].strip()
    dmN, dmS, tokN, tokS, shpN, shpS = (n(x) for x in r[2:8])
    pct = float(re.sub(r'[^\d.]', '', r[8]) or 0)
    if not dmN or not dmS or dmS >= dmN or pct < mn: continue
    shp = shpS if shpS and shpN and shpS < shpN else None
    tok = tokS if tokS and tokN and tokS < tokN else None
    mkt = 'all' if (shp and tok) else ('shopee' if shp else 'none')
    items[sn] = dict(disc=f"{round(pct)}%", dmN=dmN, dmS=dmS, mkt=mkt,
                     shpS=shp if mkt != 'none' else None, tokS=tok if mkt == 'all' else None)
if len(items) < 20: sys.exit(f"ABORT: only {len(items)} sale sets parsed from {tab_p}")
p = os.path.join(B, 'campaign_prices.json')
cp = json.load(open(p)) if os.path.exists(p) else {}
cp[name] = items
json.dump(cp, open(p, 'w'), indent=1, ensure_ascii=False, sort_keys=True)
print(f"OK {name}: {len(items)} sets ({sum(1 for i in items.values() if i['mkt'] == 'all')} all channels, "
      f"{sum(1 for i in items.values() if i['mkt'] == 'shopee')} Shopee only, {sum(1 for i in items.values() if i['mkt'] == 'none')} DM only)")
