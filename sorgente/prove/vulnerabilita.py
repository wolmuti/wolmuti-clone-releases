"""Confronta i componenti della ISO con gli aggiornamenti di sicurezza di Ubuntu 24.04. Uso: vulnerabilita.py COMPONENTI.txt  (esce con 1 se ce n'è uno più nuovo; serve dpkg)"""
import lzma, re, subprocess, sys, urllib.request

mie = dict(re.findall(r"^  versione/version: (\S+) (\S+)$", open(sys.argv[1], encoding="utf-8").read(), re.M)); nuove = {}
if len(mie) < 50:
    sys.exit("elenco dei componenti non valido")
for ramo in ("main", "universe", "restricted"):
    with urllib.request.urlopen(f"http://security.ubuntu.com/ubuntu/dists/noble-security/{ramo}/source/Sources.xz", timeout=60) as r:
        for blocco in lzma.decompress(r.read()).decode().split("\n\n"):
            n, v = re.search(r"^Package: (\S+)", blocco, re.M), re.search(r"^Version: (\S+)", blocco, re.M)
            if n and v and n[1] in mie and subprocess.run(["dpkg", "--compare-versions", v[1], "gt", nuove.get(n[1], mie[n[1]])]).returncode == 0:
                nuove[n[1]] = v[1]
for n, v in sorted(nuove.items()):
    print(f"{n}: nella ISO {mie[n]}, correzione di sicurezza {v}")
print(f"{len(mie)} componenti controllati, {len(nuove)} da aggiornare")
sys.exit(1 if nuove else 0)
