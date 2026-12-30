"""Crea le pagine del programma per wolmuti.com, una per lingua, da incollare in un blocco HTML di WordPress.
Uso: pagine.py ISO_X64 ISO_ARM64|- FIGURE PARTI USCITA [INDIRIZZO_IMMAGINI_E_VIDEO]
Divide le ISO in parti da 90 MB (GitHub accetta file fino a 100 MB), prepara le immagini e scrive USCITA/pagina-<lingua>.html.
Negli script delle pagine niente "&&" e niente segno di minore: WordPress li cambia."""
import datetime, hashlib, json, os, re, subprocess, sys
Q = os.path.dirname(os.path.realpath(__file__)); *iso, figure, parti, uscita = sys.argv[1:6]; IMG = sys.argv[6] if len(sys.argv) > 6 else "immagini/"
V = open(Q + "/../VERSIONE").read().strip(); REPO = "wolmuti/wolmuti-clone-releases"
RAW = f"https://raw.githubusercontent.com/{REPO}"; BLOB = f"https://github.com/{REPO}/blob/main/v{V}"
TESTI = json.load(open(Q + "/testi.json")); NOV = json.load(open(f"{Q}/../novita/{V}.json"))
LINGUE = {"it": "Italiano", "en": "English", "fr": "Français", "pt": "Português", "es": "Español"}
MENU = ["standard", "crea", "ripristina", "ripara", "salute", "guida"]; MENU_A = ["avanzata", None, "crea", "ripristina", "ripara", "salute", "guida-avanzata"]
DEMO = ["condizioni", "standard", "standard-scura", "avanzata", "avanzata-scura", "conferma", "copia", "copia-avanzata", "esito", "crea", "ripristina", "ripara", "salute", "guida", "guida-avanzata", "componenti"]
ALTRI = {"condizioni": {"accetto": "standard", "clausole": "standard"}, "standard": {"via": "conferma", "vista": "avanzata", "tema": "standard-scura"}, "standard-scura": {"tema": "standard", "vista": "avanzata-scura", "via": "conferma"},
         "avanzata": {"vista": "standard", "tema": "avanzata-scura", "via": "copia-avanzata"}, "avanzata-scura": {"vista": "standard-scura", "tema": "avanzata", "via": "copia-avanzata"},
         "copia": {"vista": "copia-avanzata", "ferma": "esito", "pausa": "esito"}, "copia-avanzata": {"vista": "copia", "ferma": "esito", "pausa": "esito"}, "esito": {"nuova": "standard"},
         "guida": {"vista": "guida-avanzata", "licenza": "condizioni", "componenti": "componenti"}, "guida-avanzata": {"vista": "guida", "licenza": "condizioni", "componenti": "componenti"}}
os.makedirs(parti, exist_ok=True); os.makedirs(uscita + "/immagini", exist_ok=True); os.makedirs(uscita + "/schermate", exist_ok=True)
ISO = []
for f in (x for x in iso if x != "-"):
    n = os.path.basename(f); sha, tutta = [], hashlib.sha256(); assert n in (f"WolmutiClone_{V}_x64.iso", f"WolmutiClone_{V}_arm64.iso"), n
    with open(f, "rb") as flusso:
        while b := flusso.read(90 * 1024 * 1024):
            tutta.update(b); sha.append(hashlib.sha256(b).hexdigest()); open(f"{parti}/{n}.{len(sha):03d}", "wb").write(b)
    ISO.append({"nome": n, "base": f"{RAW}/iso/v{V}/{n}.", "sha": sha, "byte": os.path.getsize(f), "tutta": tutta.hexdigest()})


def zone(l):
    tutte, r = json.load(open(f"{figure}/{l}/zone.json")), {}
    for s in DEMO:
        z = tutte[s]; r[s] = []; menu = MENU_A if any(x[1] == "partizioni" for x in z) or "avanzata" in s or s == "componenti" else MENU
        voci = [x for x in z if x[1].startswith("b-")]
        if s == "conferma":
            scelte = list(zip(voci[-2:], ("standard", "copia")))
        elif s == "componenti":
            scelte = [(voci[-1], "guida-avanzata")]
        else:
            scelte = [(x, m) for x, m in zip(voci, menu) if m and m != s] + [(x, ALTRI[s][x[1]]) for x in z if x[1] in ALTRI.get(s, {})]
        for (nome, _, x, y, w, h), dove in scelte:
            r[s].append([nome or {"it": "Tema", "en": "Theme", "fr": "Thème", "pt": "Tema", "es": "Tema"}[l], dove, x, y, w, h])
    return r


CSS = """.wc{--t:#0B1F3A;--g:#4F5B70;--l:#DCE3EC;--s:#E6F2FC;--b:#1C74BD;--c:#155C96;--a:#5BB8FF;color:var(--t);font:16px/1.6 Inter,sans-serif;display:grid;gap:44px}.wc *{box-sizing:border-box;min-width:0}
.wc h1,.wc h2,.wc h3{font-family:Montserrat,Inter,sans-serif;line-height:1.2;margin:0;color:var(--t)}.wc h1{font-size:clamp(30px,5vw,44px);font-weight:800}.wc h2{font-size:26px;font-weight:800;margin-bottom:18px}.wc h3{font-size:18px;font-weight:700}
.wc p{margin:0}.wc a{color:var(--c)}.wc :focus-visible{outline:3px solid var(--a);outline-offset:2px}.wc .ver,.wc .nota,.wc .req{color:var(--g)}.wc .ver{font-weight:600;margin:8px 0 20px}.wc .nota{font-size:15px;margin-top:14px}.wc .req{margin:10px 0 0}.wc .lead{font-size:18px;max-width:68ch}
.wc .beta{background:var(--a);color:var(--t);font:800 12px Montserrat,sans-serif;border-radius:5px;padding:5px 9px;vertical-align:middle;margin-left:6px}.wc .av{background:var(--s);border-radius:12px;padding:18px 20px;font-size:15px}
.wc .fatti{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:20px;margin:26px 0 0}.wc dt{font-weight:700}.wc dd{margin:2px 0 0;color:var(--g)}
.wc .box{border:1px solid var(--l);border-radius:12px;padding:24px}.wc .btn{display:inline-block;border:0;cursor:pointer;background:var(--b);color:#fff;border-radius:8px;padding:14px 22px;font:700 17px/1.3 Montserrat,sans-serif;text-decoration:none}.wc .btn:hover{background:var(--c)}.wc .btn.s{background:var(--s);color:var(--c);font-size:16px}.wc .btn.s:hover{background:#D3E8FA}
.wc .prova{display:flex;flex-wrap:wrap;align-items:center;gap:10px 16px;margin-top:26px}.wc .prova span{color:var(--g);flex:1 1 260px}.wc .man{display:flex;flex-wrap:wrap;gap:10px}
.wc .sch{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px}.wc figure{margin:0}.wc .sch img{display:block;width:100%;height:auto;border:1px solid var(--l);border-radius:12px}.wc figcaption{color:var(--g);font-size:15px;margin-top:8px}
.wc details{border-bottom:1px solid var(--l)}.wc details:first-of-type{border-top:1px solid var(--l)}.wc summary{padding:14px 0;font-weight:700;cursor:pointer}.wc details>*:not(summary){margin-bottom:16px;max-width:75ch}.wc code{font-size:13px;overflow-wrap:anywhere}
.wc .vid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}.wc .wc-play{position:relative;display:block;width:100%;padding:0;border:0;border-radius:12px;overflow:hidden;background:#0B1F3A;cursor:pointer}.wc .wc-play img{display:block;width:100%;height:auto}.wc .wc-play svg{position:absolute;right:16px;bottom:16px}.wc .wc-play:hover circle{fill:var(--c)}.wc video{display:block;width:100%;aspect-ratio:16/9;border-radius:12px;background:#0B1F3A}
.wc dialog{border:0;border-radius:12px;padding:0;width:min(1280px,96vw,calc((94vh - 64px)*1.6));max-width:none;max-height:none;color:var(--t);background:#fff}.wc dialog::backdrop{background:#0B1F3Acc}.wc .cima{display:flex;justify-content:space-between;align-items:center;gap:12px;padding:10px 12px 10px 20px}.wc .scena{position:relative;aspect-ratio:16/10;background:#F3F5F8;overflow:hidden}.wc .scena img{position:absolute;inset:0;width:100%;height:100%}.wc .scena button{position:absolute;padding:0;border:0;border-radius:8px;background:#5BB8FF33;box-shadow:0 0 0 2px #1C74BD88;cursor:pointer}.wc .scena button:hover{background:#5BB8FF66}
.wc [hidden]{display:none!important}@media(max-width:700px){.wc .sch,.wc .vid,.wc .fatti{grid-template-columns:minmax(0,1fr)}.wc .box{padding:18px}.wc .btn{display:block;width:100%;text-align:center}.wc .prova span{flex-basis:100%}.wc .cima .btn{width:auto}}"""
JS = """(function () {
var w = document.getElementById('wc'), d = JSON.parse(document.getElementById('wc-dati').textContent), $ = function (x) { return w.querySelector(x); };
var u = navigator.userAgent, tocco = navigator.maxTouchPoints > 1, mac = /Mac/.test(u), tel = /Android|iPhone|iPad|iPod/i.test(u) || (mac ? tocco : false);
if (tel) { $('.n-tel').hidden = false; } else if (mac) { $('.n-mac').hidden = false; }
var uad = navigator.userAgentData;
if (uad) { if (uad.getHighEntropyValues) { uad.getHighEntropyValues(['architecture']).then(function (a) { if (a.architecture === 'arm') { if (!tel) { $('.n-arm').hidden = false; $('.n-mac').hidden = true; if (d.iso[1]) { $('#uc-iso').classList.add('s'); $('#uc-iso-arm').classList.remove('s'); $('#uc-iso-arm').after($('#uc-iso')); } } } }).catch(function () {}); } }
var s = $('#uc-iso-stato'), attivo = false;
function esa(x) { return Array.from(new Uint8Array(x), function (n) { return n.toString(16).padStart(2, '0'); }).join(''); }
async function parte(f, i, prima) {
var r = await fetch(f.base + String(i + 1).padStart(3, '0'));
if (!r.ok) throw new Error(r.status);
var l = r.body.getReader(), pezzi = [], n = 0, x;
while (!(x = await l.read()).done) { pezzi.push(x.value); n += x.value.length; s.textContent = d.corso.replace('%s', Math.floor((prima + n) * 100 / f.byte) + '%'); }
var blob = new Blob(pezzi);
if (esa(await crypto.subtle.digest('SHA-256', await blob.arrayBuffer())) !== f.sha[i]) throw new Error('sha256');
return blob;
}
[['#uc-iso', d.iso[0]], ['#uc-iso-arm', d.iso[1]]].forEach(function (c) {
if (!c[1]) return;
var f = c[1], parti = [];
$(c[0]).addEventListener('click', async function (e) {
e.preventDefault(); if (attivo) return; attivo = true; s.textContent = d.corso.replace('%s', '0%');
try {
while (parti.length !== f.sha.length) { parti.push(await parte(f, parti.length, parti.reduce(function (t, p) { return t + p.size; }, 0))); }
var a = document.createElement('a'); a.href = URL.createObjectURL(new Blob(parti, { type: 'application/octet-stream' })); a.download = f.nome; document.body.appendChild(a); a.click(); a.remove(); s.textContent = d.fine;
} catch (x) { s.textContent = d.errore; }
attivo = false;
});
});
w.querySelectorAll('.wc-play').forEach(function (p) { p.addEventListener('click', function () { var v = document.createElement('video'); v.controls = true; v.playsInline = true; v.src = p.dataset.v; v.setAttribute('aria-label', p.getAttribute('aria-label')); p.replaceWith(v); v.focus(); v.play(); }); });
var g = $('dialog'), scena = $('.scena'), ora = 0;
function mostra(n) {
clearTimeout(ora); scena.replaceChildren(); var i = new Image(); i.src = d.demo + n + '.webp'; i.alt = ''; scena.appendChild(i);
d.zone[n].forEach(function (z) { var k = document.createElement('button'); k.type = 'button'; k.setAttribute('aria-label', z[0]); k.style.cssText = 'left:' + z[2] / 12.8 + '%;top:' + z[3] / 8 + '%;width:' + z[4] / 12.8 + '%;height:' + z[5] / 8 + '%'; k.addEventListener('click', function () { mostra(z[1]); }); scena.appendChild(k); });
if (/^copia/.test(n)) ora = setTimeout(function () { mostra('esito'); }, 6000);
}
$('#wc-demo').addEventListener('click', function () { g.showModal(); mostra('condizioni'); });
$('#wc-chiudi').addEventListener('click', function () { g.close(); });
g.addEventListener('close', function () { clearTimeout(ora); });
})();"""
assert "&&" not in JS and "<" not in JS

data = datetime.date.fromisoformat(NOV["data"])
MESI = {"it": "dicembre", "en": "December", "fr": "décembre", "pt": "de dezembro de", "es": "de diciembre de"}
assert data.month == 12, "aggiorna MESI"
for l, T in TESTI.items():
    os.makedirs(f"{uscita}/schermate/{l}", exist_ok=True)
    for s in DEMO:
        subprocess.run(["convert", f"{figure}/{l}/{s}.png", "-quality", "82", f"{uscita}/schermate/{l}/{s}.webp"], check=True)
    for n, s in enumerate(("standard", "copia-avanzata", "esito"), 1):
        subprocess.run(["convert", f"{figure}/{l}/{s}.png", "-quality", "86", f"{uscita}/immagini/wolmuti-clone-{V}-{l}-{n}.webp"], check=True)
    parole = json.load(open(f"{Q}/../motore/lingue/{l}.json"))
    dati = dict(T["js"], iso=[{k: x[k] for k in ("nome", "base", "sha", "byte")} for x in ISO], demo=f"{RAW}/main/v{V}/schermate/{l}/", zone=zone(l))
    foto = "".join(f'<figure><img src="{IMG}wolmuti-clone-{V}-{l}-{n}.webp" width="1280" height="800" loading="lazy" alt="{c}"><figcaption>{c}</figcaption></figure>' for n, c in enumerate(T["f"], 1))
    est = lambda nome, testo: f'<a href="{BLOB}/{nome}" target="_blank" rel="noopener">{testo}</a>'
    video = "".join(f'<figure><button type="button" class="wc-play" data-v="{IMG}wolmuti-clone-{V}-{l}-{n}.mp4" aria-label="{t}"><img src="{IMG}wolmuti-clone-{V}-{l}-{n}.webp" width="1280" height="720" loading="lazy" alt=""><svg viewBox="0 0 72 72" width="72" height="72" aria-hidden="true"><circle cx="36" cy="36" r="34" fill="#1C74BD" stroke="#fff" stroke-width="3"/><path d="M29 23l22 13-22 13z" fill="#fff"/></svg></button><figcaption>{t}</figcaption></figure>' for n, t in (("presentazione", T["video_p"]), ("come-iniziare", T["video_c"])))
    arm = f'<a class="btn s" role="button" href="#" id="uc-iso-arm">{T["bottone_arm"].replace("%d", str(round(ISO[1]["byte"] / 1e6)))}</a>' if len(ISO) > 1 else ""
    componenti = est("COMPONENTI.txt", "Intel, AMD") + ", " + est("COMPONENTI-ARM64.txt", "ARM64") if len(ISO) > 1 else est("COMPONENTI.txt", "COMPONENTI.txt")
    primo = [l] + [x for x in LINGUE if x != l]
    manuali = "".join(f'<a class="btn{"" if x == l else " s"}" lang="{x}" href="https://wolmuti.com/scarica/WolmutiClone_{V}_Manuale_{x.upper()}.pdf" target="_blank" rel="noopener">{LINGUE[x]} (PDF)</a>' for x in primo)
    lic = re.sub(r'href="[^"]*LICENZA-LICENSE.txt"', f'href="{BLOB}/LICENZA-LICENSE.txt"', T["lic"])
    dov, sic = T["sic"].split("?", 1)
    pagina = f"""<style>{CSS}</style>
<div class="wc" id="wc" lang="{l}">
<section><h1>Wolmuti Clone <span class="beta">BETA</span></h1><p class="ver">{T['ver']} {V}</p><p class="lead">{T['lead']}</p>
<dl class="fatti"><div><dt>{T['su']}</dt><dd>{T['su_v']}</dd></div><div><dt>{T['lin']}</dt><dd>{T['lin_v']}</dd></div><div><dt>{T['no']}</dt><dd>{T['no_v']}</dd></div></dl>
<div class="prova"><button type="button" class="btn s" id="wc-demo">{T['demo']}</button><span>{T['demo_n']}</span></div></section>
<p class="av">{T['beta']}</p>
<section><h2>{T['video_t']}</h2><div class="vid">{video}</div><p class="nota">{T['video_n']}</p></section>
<section><h2>{T['scarica']}</h2><div class="box"><h3>{T['iso_t']}</h3><p style="margin:8px 0 18px">{T['iso']}</p><p class="av n-tel" style="margin-bottom:18px" hidden>{T['tel']}</p><p class="av n-arm" style="margin-bottom:18px" hidden>{T['arm']}</p><p class="av n-mac" style="margin-bottom:18px" hidden>{T['mac']}</p>
<div class="man"><a class="btn" role="button" href="#" id="uc-iso">{T['bottone'].replace('%d', str(round(ISO[0]['byte'] / 1e6)))}</a>{arm}</div><p class="req">{T['req']}</p><p id="uc-iso-stato" role="status" aria-live="polite"></p></div><p class="nota">{T['accetti']}</p></section>
<section><h2>{T['nov']}</h2><div class="box"><h3>{V}</h3><p class="nota" style="margin:2px 0 10px">{data.day} {MESI[l]} {data.year}</p><ul style="margin:0;padding-left:20px">{''.join(f'<li>{x}</li>' for x in NOV[l])}</ul></div></section>
<section><h2>{T['foto']}</h2><div class="sch">{foto}</div></section>
<section><h2>{T['man']}</h2><div class="man">{manuali}</div></section>
<section><h2>{T['info']}</h2>
<details><summary>{T['L']}</summary><p>{lic}</p></details>
<details><summary>{T['S']}</summary><p>{T['S_v']}<br>{"".join(f"<b>{x['nome']}:</b> <code>{x['tutta']}</code><br>" for x in ISO)}{est('SHA256.txt', 'SHA256.txt')}</p></details>
<details><summary>{T['C']}</summary><p>{T['C_v']} {componenti}</p></details>
<details><summary>{T['M']}</summary><p>{parole['trademarks']}</p></details>
<details><summary>{T['Z']}</summary><p><strong>{dov}?</strong>{sic}</p></details>
<details><summary>{T['H']}</summary><p>{T['H_v'].replace('support@wolmuti.com', '<a href="mailto:support@wolmuti.com">support@wolmuti.com</a>')}</p></details></section>
<dialog aria-label="{T['demo']}"><div class="cima"><span>{T['demo_a']}</span><button type="button" class="btn s" id="wc-chiudi">{T['demo_x']}</button></div><div class="scena"></div></dialog>
<script type="application/json" id="wc-dati">{json.dumps(dati, ensure_ascii=False).replace('<', chr(92) + 'u003c').replace('&', chr(92) + 'u0026')}</script>
</div>
<script>
{JS}
</script>
"""
    assert "Universal Clone" not in pagina
    open(f"{uscita}/pagina-{l}.html", "w").write(pagina)
for x in ISO:
    print(x["nome"], len(x["sha"]), "parti,", x["byte"], "byte,", x["tutta"])
