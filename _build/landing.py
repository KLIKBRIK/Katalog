"""Landing page for a campaign that has its own "page" in campaign_overrides.json (Prima, 6 Dec 2026: Santa Sale -> santa/).
Called by build.py for every campaign running today. Only public prices (from campaign_prices.json via campaigns.active).
The page hides its prices by itself after the campaign's end date (Jakarta time) and points to the catalogue."""
import json, os, html as H

WA = "628126032772"
BULAN = "Januari Februari Maret April Mei Juni Juli Agustus September Oktober November Desember".split()


def rp(v):
    return "Rp" + f"{v:,}".replace(",", ".")


def tgl(iso):
    y, m, d = map(int, iso.split("-"))
    return f"{d} {BULAN[m-1]}"


def build(root, camp, data, photos):
    page = camp.get("page")
    if not page:
        return None
    by = {d["n"]: d for d in data}
    xmas = any(w in camp["name"].lower() for w in ("santa", "natal", "xmas", "christmas"))
    rows = []
    for sn, it in camp["items"].items():
        d = by.get(sn)
        if not d or it.get("gift") or not it.get("dmS") or it["dmS"] >= it["dmN"]:
            continue
        pct = int((it["dmN"] - it["dmS"]) * 100 // it["dmN"])
        shp = it.get("shpS") if it.get("mkt") != "none" else None
        tok = it.get("tokS") if it.get("mkt") != "none" else None
        rows.append(dict(n=sn, name=d["name"], theme=d.get("theme", ""), dmN=it["dmN"], dmS=it["dmS"], pct=pct,
                         shp=shp if d.get("su") or d.get("shp") else None, tok=tok if d.get("tu") or d.get("tok") else None,
                         img=f"../img/{sn}.jpg" if sn in photos else f"../mp/{sn}.jpg", rs=d.get("rs", 0)))
    if not rows:
        return None
    rows.sort(key=lambda r: (-r["pct"], -r["dmS"]))
    maxd = max(r["pct"] for r in rows)
    period = f"{tgl(camp['start'])} – {tgl(camp['end'])}" if camp["start"] != camp["end"] else tgl(camp["end"])
    name = H.escape(camp["name"])
    og_img = f"https://klikbrik.github.io/Katalog/{rows[0]['img'][3:]}"
    cards = []
    for r in rows:
        msg = (f"Halo KlikBrik! Saya mau order PROMO {camp['name']}:\n{r['n']} {r['name']}\n"
               f"Harga promo: {rp(r['dmS'])} (normal {rp(r['dmN'])})\nApakah masih bisa?")
        from urllib.parse import quote
        wa = f"https://wa.me/{WA}?text={quote(msg)}"
        mk = []
        if r["shp"]: mk.append(f"Shopee {rp(r['shp'])}")
        if r["tok"]: mk.append(f"Tokopedia {rp(r['tok'])}")
        mkt = f'<div class="mkt">Juga di {" · ".join(mk)}</div>' if mk else '<div class="mkt">Khusus order via WhatsApp</div>'
        band = "big" if r["pct"] >= 15 else ("mid" if r["pct"] >= 10 else "low")
        cards.append(
            f'<article class="card" data-p="{r["dmS"]}" data-d="{r["pct"]}" data-band="{band}">'
            f'<a class="ph" href="../set/{r["n"]}/"><span class="off">−{r["pct"]}%</span>'
            f'<img loading="lazy" src="{r["img"]}" alt="{H.escape(r["name"])}"></a>'
            f'<div class="bd"><div class="no">{r["n"]} · {H.escape(r["theme"])}</div>'
            f'<h3><a href="../set/{r["n"]}/">{H.escape(r["name"])}</a></h3>'
            f'<div class="old">{rp(r["dmN"])}</div><div class="now">{rp(r["dmS"])}</div>'
            f'<div class="save">Hemat {rp(r["dmN"] - r["dmS"])}</div>{mkt}'
            f'<div class="btns"><a class="wa" href="{H.escape(wa)}" target="_blank" rel="noopener">Order via WhatsApp</a>'
            f'<a class="dt" href="../set/{r["n"]}/">Detail</a></div></div></article>')
    hero_imgs = "".join(f'<img src="{r["img"]}" alt="">' for r in sorted(rows, key=lambda r: -r["dmN"])[:3])
    wa_ask = f"https://wa.me/{WA}?text=" + __import__("urllib.parse").parse.quote(f"Halo KlikBrik! Saya mau tanya soal promo {camp['name']}.")
    kick = "🎅 " if xmas else ""
    title = f"{camp['name']} KlikBrik! · Diskon s.d {maxd}%"
    desc = f"{len(rows)} set LEGO original diskon s.d {maxd}%. {period}. Order via WhatsApp, Shopee atau Tokopedia."
    out = TEMPLATE
    for k, v in dict(TITLE=H.escape(title), DESC=H.escape(desc), OGIMG=og_img, NAME=name, KICK=kick, PERIOD=period,
                     MAXD=str(maxd), N=str(len(rows)), HEROIMGS=hero_imgs, CARDS="\n".join(cards), WAASK=H.escape(wa_ask),
                     H1="Kado Natal lebih hemat, " if xmas else "Promo spesial, ", END=camp["end"], START=camp["start"], THEME="xmas" if xmas else "plain").items():
        out = out.replace("__" + k + "__", v)
    d = os.path.join(root, page.strip("/"))
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w").write(out)
    return len(rows)


TEMPLATE = r"""<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__</title>
<meta name="description" content="__DESC__">
<meta property="og:title" content="__TITLE__">
<meta property="og:description" content="__DESC__">
<meta property="og:image" content="__OGIMG__">
<meta property="og:type" content="website">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,600;12..96,800&family=DM+Sans:wght@400;500;700&display=swap" rel="stylesheet">
<style>
:root{--orange:#ff6000;--ink:#1c1f24;--paper:#fbf7f0;--line:#ece4d8;--muted:#6b6f76;--red:#c8102e;--green:#0f6b3e;--deep:#0b3d2a;--gold:#ffd166}
*{box-sizing:border-box;margin:0;padding:0}
[hidden]{display:none!important}
html{scroll-behavior:smooth}
body{font-family:'DM Sans',system-ui,sans-serif;background:var(--paper);color:var(--ink);line-height:1.45;-webkit-font-smoothing:antialiased}
a{color:inherit}
h1,h2,h3{font-family:'Bricolage Grotesque',system-ui,sans-serif;letter-spacing:-.02em;line-height:1.05}
.wrap{max-width:1140px;margin:0 auto;padding:0 18px}
/* hero */
.top{position:relative;overflow:hidden;color:#fff;background:linear-gradient(135deg,var(--deep) 0%,var(--green) 48%,var(--red) 120%)}
.plain .top{background:linear-gradient(135deg,#0d0d10 0%,#2b0816 55%,#e0115f 135%)}
.snow{position:absolute;inset:0;pointer-events:none;overflow:hidden}
.snow i{position:absolute;top:-12px;width:7px;height:7px;border-radius:50%;background:#fff;opacity:.75;animation:fall linear infinite}
@keyframes fall{to{transform:translate3d(30px,560px,0)}}
@media(prefers-reduced-motion:reduce){.snow{display:none}}
.plain .snow{display:none}
.bar{display:flex;align-items:center;justify-content:space-between;padding:18px 0;position:relative;z-index:2}
.bar img{height:40px;display:block}
.bar a.k{font-size:14px;font-weight:700;text-decoration:none;border:1.5px solid rgba(255,255,255,.4);padding:8px 14px;border-radius:999px}
.hero{position:relative;z-index:2;display:grid;grid-template-columns:1.1fr 1fr;gap:24px;align-items:center;padding:16px 0 56px}
.kick{display:inline-block;font-size:12px;font-weight:800;letter-spacing:.1em;text-transform:uppercase;background:rgba(255,255,255,.16);padding:6px 12px;border-radius:999px}
.hero h1{font-size:clamp(36px,6.4vw,66px);font-weight:800;margin:14px 0 12px}
.hero h1 em{font-style:normal;color:var(--gold)}
.hero p{font-size:17px;opacity:.93;max-width:470px}
.cd{display:flex;gap:8px;margin-top:20px}
.cd div{background:rgba(0,0,0,.22);border:1px solid rgba(255,255,255,.2);border-radius:12px;padding:8px 12px;text-align:center;min-width:64px}
.cd b{display:block;font-family:'Bricolage Grotesque',sans-serif;font-size:26px;line-height:1}
.cd span{font-size:11px;opacity:.85;text-transform:uppercase;letter-spacing:.06em}
.cta{display:flex;flex-wrap:wrap;gap:10px;margin-top:22px}
.cta a{font-weight:800;text-decoration:none;padding:12px 20px;border-radius:999px;font-size:15px}
.cta .p{background:#fff;color:var(--ink)}
.cta .s{border:1.5px solid rgba(255,255,255,.5)}
.pics{position:relative;display:flex;justify-content:center;align-items:center;gap:10px}
.pics img{width:31%;aspect-ratio:1;object-fit:cover;border-radius:18px;background:#fff;box-shadow:0 14px 34px rgba(0,0,0,.35)}
.pics img:nth-child(2){width:40%;z-index:1}
.stamp{position:absolute;top:-14px;right:2%;z-index:2;background:var(--gold);color:var(--ink);font-weight:900;font-size:16px;padding:10px 14px;border-radius:999px;transform:rotate(9deg);box-shadow:0 8px 18px rgba(0,0,0,.28)}
@media(max-width:760px){.hero{grid-template-columns:1fr;padding:4px 0 44px}.pics{order:-1}.hero p{font-size:15px}}
/* trust */
.trust{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin:-26px 0 0;position:relative;z-index:3}
.trust div{background:#fff;border:1px solid var(--line);border-radius:14px;padding:12px 14px;font-size:13.5px;box-shadow:0 8px 22px rgba(28,31,36,.06)}
.trust b{display:block;font-size:15px}
@media(max-width:760px){.trust{grid-template-columns:1fr 1fr}}
/* list */
.head{display:flex;flex-wrap:wrap;align-items:end;justify-content:space-between;gap:10px;margin:34px 0 12px}
.head h2{font-size:clamp(24px,3.6vw,34px)}
.chips{display:flex;gap:6px;overflow-x:auto;padding:2px 0 4px;scrollbar-width:none}
.chips::-webkit-scrollbar{display:none}
.chip{white-space:nowrap;font:inherit;font-size:13px;font-weight:700;padding:8px 13px;border-radius:999px;border:1.5px solid var(--line);background:#fff;cursor:pointer}
.chip[aria-pressed=true]{background:var(--red);border-color:var(--red);color:#fff}
.plain .chip[aria-pressed=true]{background:var(--ink);border-color:var(--ink)}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:14px}
.card{background:#fff;border:1px solid var(--line);border-radius:16px;overflow:hidden;display:flex;flex-direction:column}
.ph{position:relative;display:block;aspect-ratio:1;background:#fff}
.ph img{width:100%;height:100%;object-fit:cover;display:block}
.off{position:absolute;top:10px;left:10px;z-index:1;background:var(--red);color:#fff;font-weight:900;font-size:15px;padding:6px 10px;border-radius:999px;box-shadow:0 4px 12px rgba(200,16,46,.35)}
.plain .off{background:#e0115f}
.bd{padding:12px 14px 14px;display:flex;flex-direction:column;flex:1}
.no{font-size:12px;color:var(--muted)}
.bd h3{font-size:17px;margin:3px 0 8px}
.bd h3 a{text-decoration:none}
.old{font-size:13px;color:var(--muted);text-decoration:line-through}
.now{font-family:'Bricolage Grotesque',sans-serif;font-size:25px;font-weight:800;color:var(--red)}
.plain .now{color:#e0115f}
.save{display:inline-block;align-self:flex-start;margin-top:4px;font-size:12.5px;font-weight:800;color:var(--green);background:#e6f4ec;padding:3px 8px;border-radius:999px}
.mkt{font-size:12px;color:var(--muted);margin-top:8px}
.btns{display:flex;gap:8px;margin-top:auto;padding-top:12px}
.btns a{flex:1;text-align:center;text-decoration:none;font-weight:800;font-size:14px;padding:10px 8px;border-radius:12px}
.btns .wa{background:#1faa59;color:#fff}
.btns .dt{flex:0 0 auto;border:1.5px solid var(--line)}
.empty{padding:30px;text-align:center;color:var(--muted)}
/* faq */
.faq{margin:40px 0 0}
.faq h2{font-size:26px;margin-bottom:10px}
.faq details{background:#fff;border:1px solid var(--line);border-radius:12px;padding:12px 16px;margin-bottom:8px}
.faq summary{font-weight:700;cursor:pointer}
.faq p{margin-top:8px;color:#3c4048;font-size:15px}
.ended{background:#fff;border:1px solid var(--line);border-radius:16px;padding:34px 22px;text-align:center;margin:30px 0}
.ended h2{font-size:28px;margin-bottom:8px}
.ended a{display:inline-block;margin-top:14px;background:var(--orange);color:#fff;font-weight:800;text-decoration:none;padding:12px 20px;border-radius:999px}
footer{margin-top:44px;background:var(--ink);color:#c9ccd1;padding:26px 0;font-size:14px}
footer a{color:#fff}
.fab{position:fixed;right:16px;bottom:16px;z-index:30;background:#1faa59;color:#fff;font-weight:800;text-decoration:none;padding:13px 18px;border-radius:999px;box-shadow:0 10px 26px rgba(0,0,0,.25)}
</style>
</head>
<body class="__THEME__">
<header class="top">
  <div class="snow" id="snow"></div>
  <div class="wrap">
    <div class="bar"><a href="../"><img src="../logo-white.svg" alt="KlikBrik!"></a><a class="k" href="../#semua">Katalog lengkap →</a></div>
    <div class="hero">
      <div>
        <span class="kick">__KICK____NAME__ · __PERIOD__</span>
        <h1>__H1__<em>diskon s.d __MAXD__%</em></h1>
        <p>__N__ set LEGO original pilihan dengan harga spesial. Bayar selama promo, harga langsung terkunci.</p>
        <div class="cd" id="cd" aria-label="Sisa waktu promo"></div>
        <div class="cta"><a class="p" href="#set">Lihat __N__ set promo ↓</a><a class="s" href="__WAASK__" target="_blank" rel="noopener">Tanya via WhatsApp</a></div>
      </div>
      <div class="pics"><span class="stamp">−__MAXD__%</span>__HEROIMGS__</div>
    </div>
  </div>
</header>
<main class="wrap">
  <div class="trust">
    <div><b>100% original</b>Segel, money-back kalau terbukti tidak ori</div>
    <div><b>Harga terkunci</b>Bayar selama promo = harga promo</div>
    <div><b>PO 7 hari</b>Dikirim ke seluruh Indonesia</div>
    <div><b>Bayar mudah</b>QRIS atau transfer bank</div>
  </div>
  <section id="live">
    <div class="head" id="set"><h2>Semua set __NAME__</h2>
      <div class="chips" role="toolbar" aria-label="Filter">
        <button class="chip" data-f="all" aria-pressed="true">Semua (__N__)</button>
        <button class="chip" data-f="big" aria-pressed="false">Diskon 15%+</button>
        <button class="chip" data-f="u15" aria-pressed="false">Di bawah Rp1,5 jt</button>
        <button class="chip" data-f="m" aria-pressed="false">Rp1,5–3 jt</button>
        <button class="chip" data-f="o3" aria-pressed="false">Di atas Rp3 jt</button>
      </div>
    </div>
    <div class="grid" id="grid">
__CARDS__
    </div>
    <div class="empty" id="empty" hidden>Tidak ada set di filter ini.</div>
  </section>
  <section class="ended" id="ended" hidden>
    <h2>__NAME__ sudah berakhir 🎄</h2>
    <p>Terima kasih! Cek promo dan harga terbaru KlikBrik di katalog kami.</p>
    <a href="../">Buka katalog KlikBrik!</a>
  </section>
  <section class="faq">
    <h2>Pertanyaan</h2>
    <details><summary>Sampai kapan __NAME__?</summary><p>__PERIOD__, sampai pukul 23.59 WIB. Selama kamu bayar dalam masa promo, harga promo berlaku.</p></details>
    <details><summary>Bisa beli lewat Shopee atau Tokopedia?</summary><p>Bisa untuk set yang ada tulisan Shopee/Tokopedia. Harga paling hemat tetap lewat WhatsApp (DM), karena tanpa potongan marketplace.</p></details>
    <details><summary>Setnya ready atau pre-order?</summary><p>Semua set promo dikirim dalam ±7 hari (PO 7 hari). Tanya stok ready lewat WhatsApp.</p></details>
    <details><summary>Bayarnya gimana?</summary><p>Lewat QRIS atau transfer bank. Setelah pembayaran kami konfirmasi, pesanan langsung diproses.</p></details>
  </section>
</main>
<footer><div class="wrap">KlikBrik! · klik. build. repeat. · <a href="../">Katalog</a> · <a href="https://www.instagram.com/klikbrik.official/">Instagram</a></div></footer>
<a class="fab" href="__WAASK__" target="_blank" rel="noopener">💬 WhatsApp</a>
<script>
const END = "__END__", START = "__START__";
// Jakarta time
const jkt = () => new Date(Date.now() + 7*3600e3);
const endMs = Date.parse(END + "T23:59:59+07:00");
const todayJ = jkt().toISOString().slice(0,10);
if (todayJ > END) { document.getElementById("live").hidden = true; document.getElementById("ended").hidden = false; document.getElementById("cd").hidden = true; document.querySelectorAll(".cta,.stamp").forEach(e=>e.hidden=true); }
function tick(){
  const s = Math.max(0, Math.floor((endMs - Date.now())/1000));
  const d = Math.floor(s/86400), h = Math.floor(s%86400/3600), m = Math.floor(s%3600/60);
  document.getElementById("cd").innerHTML = `<div><b>${d}</b><span>hari</span></div><div><b>${h}</b><span>jam</span></div><div><b>${m}</b><span>menit</span></div>`;
}
tick(); setInterval(tick, 30000);
// filters
const cards = [...document.querySelectorAll(".card")];
const F = {all:()=>true, big:c=>+c.dataset.d>=15, u15:c=>+c.dataset.p<1500000, m:c=>+c.dataset.p>=1500000&&+c.dataset.p<=3000000, o3:c=>+c.dataset.p>3000000};
document.querySelectorAll(".chip").forEach(b=>b.addEventListener("click",()=>{
  document.querySelectorAll(".chip").forEach(x=>x.setAttribute("aria-pressed", x===b));
  let n=0; cards.forEach(c=>{const ok=F[b.dataset.f](c); c.hidden=!ok; if(ok)n++;});
  document.getElementById("empty").hidden = n>0;
}));
// snow
if (document.body.classList.contains("xmas")) {
  const sn = document.getElementById("snow");
  for (let i=0;i<36;i++){ const e=document.createElement("i"); const z=3+Math.random()*6;
    e.style.cssText=`left:${Math.random()*100}%;width:${z}px;height:${z}px;animation-duration:${6+Math.random()*8}s;animation-delay:${-Math.random()*12}s;opacity:${.35+Math.random()*.5}`; sn.appendChild(e); }
}
</script>
<script data-goatcounter="https://klikbrik.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
</body>
</html>
"""
