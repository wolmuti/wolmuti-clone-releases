"""Crea i manuali PDF nelle cinque lingue. Uso: crea.py FIGURE USCITA  (FIGURE/<lingua>/ fatte con prove/figure.py; serve Chrome)
I testi stanno in testi/<lingua>.html: "## Titolo" apre un capitolo, {nome} è una figura, [[chiave]] il testo di un pulsante preso dalle traduzioni del programma."""
import base64, concurrent.futures, json, os, re, subprocess, sys, tempfile
Q = os.path.dirname(os.path.realpath(__file__)); V = open(Q + "/../VERSIONE").read().strip()
dati = lambda f: "data:image/png;base64," + base64.b64encode(open(f, "rb").read()).decode()
CHROME = os.environ.get("CHROME", "google-chrome")
TITOLI = {"it": ("Manuale d’uso", "Versione", "Novità della versione"), "en": ("User manual", "Version", "What’s new in version"), "fr": ("Manuel d’utilisation", "Version", "Nouveautés de la version"),
          "pt": ("Manual do utilizador", "Versão", "Novidades da versão"), "es": ("Manual de uso", "Versión", "Novedades de la versión")}
CSS = """@page{size:A4;margin:16mm 16mm 18mm}*{box-sizing:border-box}body{font:10.5pt/1.5 Inter,sans-serif;color:#0B1F3A;margin:0;-webkit-print-color-adjust:exact}
h1,h2{font-family:Montserrat,sans-serif;font-weight:800}h2{font-size:17pt;margin:0 0 10px;color:#0B1F3A}section{break-before:page}section.segue{break-before:auto;margin-top:26px}
.cop{height:255mm;background:#0B1F3A;color:#fff;border-radius:14px;padding:26mm 18mm;display:flex;flex-direction:column}.cop img{border:0;border-radius:0;margin:0}.cop h1{font-size:38pt;line-height:1.1;margin:12mm 0 6mm}.cop p{font-size:14pt;margin:0 0 8mm;color:#DCE8F5}.cop .b{background:#5BB8FF;color:#0B1F3A;font:800 11pt Montserrat;border-radius:6px;padding:4px 12px;align-self:flex-start}.cop .f{margin-top:auto;font-size:11pt;color:#DCE8F5}
.cop .vista{width:100%;border-radius:8px}img{display:block;width:100%;max-width:142mm;margin:4px auto 12px;border:1px solid #CBD5E1;border-radius:8px}
table{border-collapse:collapse;width:100%;margin:8px 0 12px}th{width:46mm;text-align:left;vertical-align:top;font-weight:700}th,td{padding:6px 8px 6px 0;border-bottom:1px solid #DDE4EC}tr,.nota,img,li{break-inside:avoid}
.nota{background:#FFF6DC;border:1px solid #F2C230;border-radius:8px;padding:10px 12px;margin:12px 0}code{font:9pt 'DejaVu Sans Mono',monospace;background:#EEF3F8;padding:1px 4px;border-radius:4px;overflow-wrap:anywhere}li{margin:3px 0}.pic{font-size:9pt;color:#475569}"""
SEGUE = {1, 3, 10}

def capitoli(lingua):
    parole = json.load(open(f"{Q}/../motore/lingue/{lingua}.json")); novita = json.load(open(f"{Q}/../novita/{V}.json"))
    testo = re.sub(r"\[\[(\w+)\]\]", lambda m: parole[m[1]], open(f"{Q}/testi/{lingua}.html").read()).replace("%V", V)
    cap = [c.split("\n", 1) for c in re.split(r"^## ", testo, flags=re.M)[1:]]
    cap[-1][1] += f"<p class=pic>{parole['trademarks']}</p>"
    return cap[:1] + [[f"{TITOLI[lingua][2]} {V}", "<ul>" + "".join(f"<li>{n}</li>" for n in novita[lingua]) + "</ul>"]] + cap[1:]

def crea(lingua, figure, uscita):
    figura = lambda n: dati(f"{figure}/{lingua}/{n}.png"); T = TITOLI[lingua]
    corpo = "".join(f"<section{' class=segue' if i in SEGUE else ''}><h2>{i + 1}. {t}</h2>{re.sub(r'{([a-z-]+)}', lambda m: figura(m[1]), c)}</section>" for i, (t, c) in enumerate(capitoli(lingua)))
    html = f"""<!doctype html><html lang={lingua}><meta charset=utf-8><title>Wolmuti Clone, {T[0]}</title><style>{CSS}</style>
<div class=cop><img src="{dati(Q + '/../grafica/logo.png')}" style="width:24mm"><h1>Wolmuti Clone</h1><p>{T[0]}</p><span class=b>BETA</span>
<div style="margin-top:14mm"><img class=vista src="{figura('standard')}"></div><div class=f>{T[1]} {V}<br>© 2026 Fly System di Toto Alex – wolmuti<br>wolmuti.com, support@wolmuti.com</div></div>{corpo}</html>"""
    with tempfile.TemporaryDirectory() as d:
        open(d + "/m.html", "w").write(html)
        subprocess.run([CHROME, "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer", f"--user-data-dir={d}/p", f"--print-to-pdf={uscita}/WolmutiClone_{V}_Manuale_{lingua.upper()}.pdf", "file://" + d + "/m.html"], check=True, capture_output=True, timeout=90)

if __name__ == "__main__":
    os.makedirs(sys.argv[2], exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor(3) as p:
        list(p.map(lambda l: crea(l, *sys.argv[1:3]), TITOLI))
