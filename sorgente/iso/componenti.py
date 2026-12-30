"""Elenco dei componenti di terzi nella ISO: nome, versione, licenze, autori e provenienza, letti dai pacchetti. Uso: componenti.py RADICE > COMPONENTI.txt"""
import os, re, subprocess, sys

radice = sys.argv[1]
righe = subprocess.run(["dpkg-query", f"--admindir={radice}/var/lib/dpkg", "-W", "-f", "${Package}\t${source:Package}\t${source:Version}\t${Homepage}\n"], stdout=subprocess.PIPE, text=True, check=True).stdout.splitlines()
print("""Wolmuti Clone: componenti di terzi / third-party components / composants tiers / componentes de terceiros / componentes de terceros

Ogni componente resta dei suoi autori, con la sua licenza. Each component belongs to its authors, under its own licence.
Testi completi delle licenze e degli avvisi di copyright, dentro il sistema avviato / Full licence texts and copyright notices, in the running system:
/usr/share/doc/PACCHETTO/copyright, /usr/share/common-licenses
Codice sorgente, versione esatta / Source code, exact version: https://launchpad.net/ubuntu/+source/SORGENTE/VERSIONE
""")
senza = []
for r in sorted(righe):
    nome, sorgente, versione, casa = r.split("\t")
    f = os.path.join(radice, "usr/share/doc", nome, "copyright")
    try:
        # I collegamenti assoluti valgono dentro la ISO, non sul computer che la crea.
        while os.path.islink(f):
            d = os.readlink(f)
            f = radice + d if d.startswith("/") else os.path.join(os.path.dirname(f), d)
        s = open(f, encoding="utf-8", errors="replace").read()
    except OSError:
        senza.append(nome)
        continue
    lic = re.findall(r"^License:[ \t]*(\S[^\n]*)", s, re.M) or re.findall(r"/usr/share/common-licenses/([\w.+-]*\w)", s) or [n for n in ("Expat", "MIT", "BSD", "public domain", "Artistic", "Unicode") if n in s]
    aut = re.search(r"(?:^Copyright:[ \t]*\n?[ \t]*|(?:Copyright|©)[ \t]*(?:\([cC]\))?[ \t]*)([^\n]{3,90})", s, re.M)
    print(f"{nome}\n  versione/version: {sorgente} {versione}\n  licenza/licence: {', '.join(dict.fromkeys(x.strip() for x in lic)) or 'vedi copyright / see copyright'}"
          f"\n  autori/authors: {aut.group(1).strip() if aut else 'vedi copyright / see copyright'}" + (f"\n  origine/origin: {casa}" if casa else ""))
if senza:
    sys.exit("Senza file di licenza: " + ", ".join(senza))
