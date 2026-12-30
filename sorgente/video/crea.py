"""Crea i video del sito, muti e con le spiegazioni scritte, nelle cinque lingue. Uso: crea.py FIGURE USCITA [lingua...]
FIGURE/<lingua>/ si fanno con prove/figure.py; servono Chrome e ffmpeg. I testi stanno in testi.json: [figura, titolo, spiegazione]."""
import base64, html, json, os, subprocess, sys, tempfile
Q = os.path.dirname(os.path.realpath(__file__)); figure, uscita = sys.argv[1:3]; TESTI = json.load(open(Q + "/testi.json"))
CHROME = os.environ.get("CHROME", "google-chrome"); DISSOLVENZA = 0.5
dati = lambda f: "data:image/png;base64," + base64.b64encode(open(f, "rb").read()).decode()
CSS = """*{box-sizing:border-box;margin:0}body{width:1920px;height:1080px;background:#0B1F3A;color:#fff;font:38px/1.35 Inter,sans-serif;overflow:hidden}
h1{font:800 58px/1.15 Montserrat,sans-serif}p{color:#DCE8F5;margin-top:14px}.scena{height:100%;padding:44px 80px;display:flex;flex-direction:column;align-items:center;justify-content:space-between;text-align:center}
.scena img{height:800px;border-radius:16px;box-shadow:0 0 0 3px #23416B}.piena{height:100%;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:0 240px}.piena h1{font-size:92px}.piena p{font-size:46px;margin-top:32px}
.piena img{width:150px;margin-bottom:44px}b{background:#5BB8FF;color:#0B1F3A;font:800 30px Montserrat,sans-serif;border-radius:10px;padding:10px 22px;margin-top:44px}"""


def scena(lingua, tipo, titolo, testo):
    t = f"<h1>{html.escape(titolo)}</h1><p>{html.escape(testo)}</p>"
    if tipo in ("titolo", "testo", "fine"):
        logo = "" if tipo == "testo" else f'<img src="{dati(Q + "/../grafica/logo.png")}" alt="">'
        corpo = f'<div class="piena">{logo}{t}{"" if tipo == "testo" else "<b>BETA</b>" if tipo == "titolo" else "<b>wolmuti.com</b>"}</div>'
    else:
        corpo = f'<div class="scena"><div>{t}</div><img src="{dati(f"{figure}/{lingua}/{tipo}.png")}" alt=""></div>'
    return f"<!doctype html><html lang={lingua}><meta charset=utf-8><style>{CSS}</style>{corpo}</html>"


def durata(titolo, testo):
    return round(max(4.5, 2 + len((titolo + " " + testo).split()) / 2.6), 1)   # il tempo di leggere con calma


for lingua in sys.argv[3:] or TESTI:
    os.makedirs(f"{uscita}/{lingua}", exist_ok=True)
    for nome, scene in TESTI[lingua].items():
        with tempfile.TemporaryDirectory() as d:
            comando, filtro, ultimo, inizio = ["ffmpeg", "-v", "error", "-y"], "", "[0]", 0.0
            for i, s in enumerate(scene):
                open(f"{d}/{i}.html", "w").write(scena(lingua, *s))
                subprocess.run([CHROME, "--headless=new", "--no-sandbox", "--hide-scrollbars", "--disable-background-networking", "--disable-component-update", f"--user-data-dir={d}/c", "--window-size=1920,1080", f"--screenshot={d}/{i}.png", f"file://{d}/{i}.html"], check=True, capture_output=True)
                comando += ["-loop", "1", "-framerate", "25", "-t", str(durata(*s[1:]) + DISSOLVENZA), "-i", f"{d}/{i}.png"]
                if i:
                    filtro += f"{ultimo}[{i}]xfade=transition=fade:duration={DISSOLVENZA}:offset={inizio:.2f}[v{i}];"; ultimo = f"[v{i}]"
                inizio += durata(*s[1:])
            subprocess.run(comando + ["-filter_complex", filtro + f"{ultimo}format=yuv420p[v]", "-map", "[v]", "-c:v", "libx264", "-preset", "slow", "-tune", "stillimage", "-crf", "24", "-movflags", "+faststart",
                                      f"{uscita}/{lingua}/{nome}.mp4"], check=True)
            subprocess.run(["convert", f"{d}/0.png", "-resize", "1280x", "-quality", "84", f"{uscita}/{lingua}/{nome}.webp"], check=True)
        print(lingua, nome, round(inizio), "s", os.path.getsize(f"{uscita}/{lingua}/{nome}.mp4") // 1024, "KB", flush=True)
