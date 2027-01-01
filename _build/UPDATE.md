# Updating the KlikBrik! catalogue site

## Weekly prices (Prima, 15 Nov 2026)
Prices, stock labels and the set list change on the site ONCE A WEEK: the Sunday (Jakarta) run is the full update.
On any other day the site is only rebuilt when a campaign runs that day (Campaign Guide), with `--keep-prices`:
everything stays as published on Sunday and only the promo is added. Other days: no rebuild.
Exception: Prima explicitly asks for an update now -> full update.
The Sunday build prints `CHG <set> ...` lines + a `PRICE CHANGES` total vs last week: that list is what the team
updates on Shopee / Tokopedia, once a week, so marketplace prices match the site.
Shopee: the ~58 UNLISTED (hidden) listings stay unlisted - Prima switches them on/off herself per order. Never relist or
delete them; the link refresh below only collects live listings, so they get no Shopee button.

1. Read Google Sheet `KlikBrik_Workbook` (id 1tOwj3ar0kDT-qIenjcNpvpceLjm7aQiBOuVLZ01hXdE), range `Catalogue!A5:N1200` (N = "Eksklusif" flag from Admin BB; since 1 Jan 2027 the catalogue runs PAST ROW 1000 - never use A5:N1000, it drops the last sets; build.py aborts on it. If the task text still says N1000, read N1200 instead and go on), and save the raw values result as JSON (e.g. /tmp/cat.json).
   Also read 'Campaign Guide'!A6:J700 (→ /tmp/guide.json).
2. From the repo root: `python3 _build/build.py /tmp/cat.json --guide /tmp/guide.json` (Sunday / full update)
   or add `--keep-prices` (campaign day that is not a Sunday). `--salelist` was only for 11.11 and is no longer needed.
   - Only campaigns running TODAY in Jakarta time are written into the page (future sale prices never leak early). The page itself hides a campaign once its date has passed.
   - It aborts (exit 1) without touching the site if fewer than 100 sets parse.
3. If `git status` shows changes: commit and push to `main`. GitHub Pages republishes in ~1–2 minutes.

Rules: only the Catalogue tab is used (rows with "Put in catalogue?" = Yes). Never add costs, floor prices, Admin columns or sourcing info - this repo is public.
New own photos: put a 720x720 JPG as img/<setno>.jpg.

Stock: Admin column AZ "STOK KLIKBRIK (website)" (Ready stock / Pre-order, blank = Pre-order) → Catalogue column M → website badge.

Keep-on-site list: `_build/catalogue_overrides.json` "include" lists sets that stay on the site (with fixed prices) even if the sheet says "Put in catalogue?" = No. Remove an entry to let the sheet decide again.

Marketplace buttons: `_build/marketplace_links.json` holds each set's own Shopee item id and Tokopedia product path, so "Beli via Shopee / Tokopedia" opens the exact listing. Sets without an entry fall back to the shop page + copied set number.
Refresh it (needs Prima's browser, signed in to Shopee Seller Centre) whenever listings are added, deleted or delisted:
- Shopee: in seller.shopee.co.id, GET /api/v3/opt/mpsku/list/v2/get_product_list?SPC_CDS=<from the page's own requests>&SPC_CDS_VER=2&page_number=N&page_size=48&list_type=live_all → set no = parent_sku (or the 5-digit number in the name) → item id. Shop id 503293604.
- Tokopedia: from www.tokopedia.com, POST https://gql.tokopedia.com/graphql/ShopProducts (GetShopProduct, shopID 7495020848524330673, perPage 80, fmenu "etalase") → product_url path after /klikbrik/ (drop the ?extParam).

Set pages: build.py also writes one landing page per set at set/<no>/ (photo, price, buy buttons, specifications) via _build/set_pages.py, from the same data as the catalogue page. Specs (pieces, minifigs, age, year, box size, weight) come from _marketplace/specs.csv, filled by the "Marketplace assets" GitHub Action from Brickset. build.py appends any new site set to _marketplace/sets.txt; commit that too so the Action fetches its photo + specs (the pages show the specs from the next build on).

Visitor stats: GoatCounter (https://klikbrik.goatcounter.com, Prima's account, added 15 Nov 2026). The count.js line sits before </body> in template.html and set_pages.py.

Fixed prices: `_build/catalogue_overrides.json` "price" pins a set's website/DM price (and optionally "shp"/"tok") on every build,
whatever the sheet says, e.g. 11388 Venetian Neighbourhood Rp10,799,000 and 21330 Home Alone Rp8,729,000 (Prima, 21 Nov 2026).
Remove an entry to let the sheet decide again.

Campaign tab prices (Prima, 26 Nov 2026): `_build/campaign_prices.json` holds a campaign's own per-set sale prices
(DM, Shopee AND Tokopedia, e.g. from the 'Black Friday 2026' tab). While that campaign runs they replace the Campaign
Guide's prices; normal Shopee/Tokopedia prices stay the published site prices. Only public prices go in it (never cost/margin).

Gratis Set + Paket Bonus (Prima, 27 Nov 2026): the team sheet 'KlikBrik Team Penjualan' (id 1RoQGPgZ-MRu2rzMXGFk28MqXrr1RhbRHtbWQOYihPvw)
is the source for Black Friday: tab 'Black Friday 2026' (144 sets; "GRATIS SET" rows are sold at the NORMAL price + a free
bonus set, NOT discounted) and tab 'Bundling BF 2026' (Gratis Set bonus per set + 12 "Paket Bonus" bundles). Rebuild
campaign_prices.json from them with:
  python3 _build/campaign_tab.py "Black Friday" <bf_tab.json> <bundling_tab.json> <catalogue.json>
The promo tab then shows a "Paket Bonus" section above the grid, Gratis Set cards (green tag, normal price + bonus) and a
bundle box on the main set's page - all only while the campaign runs.

Hero slider + views (Prima, 27 Nov 2026): a 5-slide banner under the header (Black Friday sale, Bundling, whole catalogue,
Segera retired, Retired & Eksklusif; campaign slides only while a campaign runs). Each slide opens a view with its own link:
#promo, #bundling, #semua, #segera-retired, #eksklusif. Searching always searches ALL sets (switches to #semua).
Retired & Eksklusif = `_build/catalogue_overrides.json` "exclusive" (Prima's list: 76417 Gringotts Rp16.000.000 DM only (from 1 Dec 2026),
76294, 76269, 10307, 76178, 76218, 76215, 42143, 21322 Barracuda Bay added 1 Dec 2026). An entry with its own "dm" is added even if the sheet leaves it out.

Automatic Retired & Eksklusif (Prima, 1 Dec 2026): no more one-by-one. A set goes on the #eksklusif page by itself when
its sheet status is "Retired" (Admin column H) OR it is ticked in Admin column BB "EKSKLUSIF (website)" (mirrored to
Catalogue column N = "Eksklusif"). Works in both full and --keep-prices builds. The "exclusive" list in
catalogue_overrides.json still works for extras (and for a set the sheet leaves out, with its own "dm").

Pre-order page (Prima, 1 Dec 2026): tab "📦 Pre-order" / link #preorder. `_build/preorder.json` drives it:
- "release": LEGO.com Singapore release date per set. A set released AFTER today (Jakarta) shows as Pre-order, grouped by
  release month ("Pre-order · rilis Januari 2027") with the "ship" line for that month ("Dikirim minggu pertama Januari 2027").
  On the release day it turns into a normal set by itself (in the page and on set pages, even without a rebuild).
- "price": PO price for sheet sets while unreleased (same as the Instagram PO carousel). "add": PO sets not in the sheet yet
  (WA order only, PO price). Once the sheet has the set with "Put in catalogue?" = Yes, the sheet row wins.
- "released": sets the sheet calls "Pre-order" but LEGO.com SG already sells (backorder / available). Shown as normal sets.
  A sheet "Pre-order" set with no date here stays Pre-order without a month - check it on LEGO.com SG and add it.
- Released sets that are not ready stock say "Inden · siap kirim ±3–7 hari" (never "Pre-order").
- To refresh the dates: LEGO.com SG "Coming soon" category + product pages (availabilityStatus A_PRE_ORDER_FOR_DATE = not
  released yet; E_AVAILABLE / F_BACKORDER / G_BACKORDER / H_OUT_OF_STOCK = released). Only reachable from Prima's browser;
  go slowly (1 request every ~1.5 s) - LEGO.com blocks the IP for a while after a burst.

Testimoni (Prima, 1 Dec 2026): `_build/testimoni.json` + photos in img/testi/<name>.jpg (720x900, 4:5). Homepage section
"Sudah pindah rumah" (above "Kenapa aman belanja") + "Sudah dibawa pulang pembeli KlikBrik!" on the set pages of each
entry's "sets". "google" = Prima's Google review link (button). Only real buyers whose photos Prima has posted.

Campaign without Campaign Guide rows + landing page (Prima, 6 Dec 2026: Santa Sale, 6-31 Dec, 25 sets): put the dates in
`_build/campaign_overrides.json` ("start", "end", optional "page": "santa/") and the per-set prices in `campaign_prices.json`
under the same name. `campaigns.active` then runs it on those dates in every build (full or --keep-prices). With "page",
`_build/landing.py` writes <page>/index.html (Christmas look when the name has santa/natal/xmas), and the campaign hero
slide links there. The landing page hides its prices by itself after the end date and points to the catalogue.
Santa Sale prices come from the team sheet tab 'Sale Desember 2026' (owner tab of the same name in KlikBrik_Workbook).

Sale 12.12 (Prima, 11 Dec 2026): 12-13 Dec 2026, no Campaign Guide rows. Dates in campaign_overrides.json "12.12" (with
"priority": 1 so it is the campaign shown, and "merge": ["Santa Sale"] so the Santa Sale sets keep their promo inside it;
for a set in both, the lower DM sale price wins). Prices from the team sheet 'KlikBrik Team Penjualan' tab 'Sale 12.12'
(A1:I400, live from the owner tab, incl. the 3 Speed Champions 77254/77243/77242 added 11 Dec), rebuilt with:
  python3 _build/campaign_simple.py "12.12" <sale_1212_tab.json>      (sets under 5% discount are left out)
build.py drops a campaign Shopee/Tokopedia sale price that is not below the set's published marketplace price (NOTE line).
Santa Sale shows again from 14 Dec (rebuild that day so the set pages switch back too).

Flash Sale (Prima, 12 Dec 2026): `_build/flash.json` = {"end": "2026-12-12T22:00:00+07:00", "endTxt", "items": {set: {dmN, dmS}}}.
While now < end the catalogue shows a "⚡ Flash Sale" tab (#flash, default view), a top bar + first hero slide with a live
countdown, flash cards (flash price wins over any campaign price; marketplace buttons keep their own prices) and the set
pages get a flash box + WA text (set_pages.add_flash). At "end" the page reloads and everything flash disappears by itself.
For a new flash sale: edit flash.json, then `python3 -c "import sys;sys.path.insert(0,'_build');import set_pages;set_pages.add_flash('.')"`
and rebuild index.html (or patch FLASH in it). Flash prices are DM/WA only.
