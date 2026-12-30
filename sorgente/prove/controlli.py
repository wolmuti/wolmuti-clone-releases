"""Controlli prima di ogni pubblicazione: lingue, testi, licenza, colori, segreti e conti del motore. Uso: python3 prove/controlli.py  (esce con 1 se qualcosa manca)"""
import ast, glob, json, os, pathlib, re, string, sys, tempfile, unittest
R = os.path.dirname(os.path.dirname(os.path.realpath(__file__))); sys.path.insert(0, R + "/motore")
import lingue, uclone
LINGUE = ("it", "en", "fr", "pt", "es"); leggi = lambda f: pathlib.Path(R, f).read_text(encoding="utf-8")
V = leggi("VERSIONE").strip(); T = {l: json.loads(leggi(f"motore/lingue/{l}.json")) for l in LINGUE}
campi = lambda s: sorted(c for _, c, _, _ in string.Formatter().parse(s) if c is not None)


class Lingue(unittest.TestCase):
    def test_stesse_chiavi_e_campi(self):
        for l in LINGUE:
            self.assertEqual(set(T["it"]), set(T[l]), l)
            for k in T["it"]:
                self.assertTrue(T[l][k].strip(), (l, k)); self.assertEqual(campi(T["it"][k]), campi(T[l][k]), (l, k))

    def test_chiavi_usate_esistono(self):
        usate = set()
        for f in glob.glob(R + "/motore/*.py"):
            for n in ast.walk(ast.parse(leggi(f))):
                if isinstance(n, ast.Call) and getattr(n.func, "id", getattr(n.func, "attr", "")) in ("t", "Errore", "avviso", "passo") and n.args:
                    a = n.args[0]
                    usate |= {x.value for x in ([a.body, a.orelse] if isinstance(a, ast.IfExp) else [a]) if isinstance(x, ast.Constant) and isinstance(x.value, str)}
        self.assertGreater(len(usate), 150); self.assertEqual(usate - set(T["en"]), set())

    def test_non_tradotte(self):
        for l in ("it", "fr", "pt", "es"):
            uguali = [k for k in T["en"] if T["en"][k] == T[l][k] and len(T["en"][k].split()) > 3]
            self.assertEqual(uguali, [], l)

    def test_novita_e_manuali(self):
        n = json.loads(leggi(f"novita/{V}.json")); m = {l: leggi(f"manuale/testi/{l}.html") for l in LINGUE}
        for l in LINGUE:
            self.assertEqual(len(n[l]), len(n["it"]), l)
            for schema in (r"^## ", r"<tr>", r"<li>", r"\{[a-z-]+\}", r"<code>"):
                self.assertEqual(len(re.findall(schema, m[l], re.M)), len(re.findall(schema, m["it"], re.M)), (l, schema))
            self.assertEqual(set(re.findall(r"\[\[(\w+)\]\]", m[l])) - set(T[l]), set())


class Licenza(unittest.TestCase):
    def test_stessi_punti(self):
        for l in LINGUE:
            s = leggi(f"legal/{l}.txt")
            self.assertEqual(re.findall(r"^(\d+)\. ", s, re.M), [str(n) for n in range(1, 14)], l)
            for dato in ("Fly System di Toto Alex", "IT04244390284", "Antonio 26, 35011 Campodarsego", "support@wolmuti.com"):
                self.assertTrue(dato in s, (l, dato))

    def test_nome(self):
        for f in glob.glob(R + "/legal/*.txt") + glob.glob(R + "/motore/lingue/*.json") + glob.glob(R + "/manuale/testi/*") + glob.glob(R + "/novita/*"):
            # Nella licenza il vecchio nome compare una volta sola, per dire come si chiamava prima.
            self.assertEqual(len(re.findall(r"Universal Clone|by wolmuti", leggi(f))), int("/legal/" in f), f)


class Colori(unittest.TestCase):
    def test_nomi_che_si_vedono(self):
        self.assertNotRegex(leggi("iso/crea-iso.sh").replace("/opt/universal-clone", ""), r"(?i)universal")
        self.assertIn('"WOLMUTI_CLONE"', leggi("motore/uclone.py"))

    def test_contrasto(self):
        def luce(h):
            c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
            return sum(p * (x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4) for p, x in zip((.2126, .7152, .0722), c))
        for tema in ("chiaro", "scuro"):
            c = dict(re.findall(r"@define-color (\w+) (#\w{6});", leggi(f"grafica/{tema}.css")))
            for a, b in (("testo", "fondo"), ("testo", "carta"), ("tenue", "fondo"), ("tenue", "carta"), ("collegamento", "carta"), ("collegamento", "scelto"), ("pericolo", "carta"), ("giallo_testo", "giallo_fondo"), ("buono", "carta"), ("testo", "registro")):
                x, y = sorted((luce(c[a]), luce(c[b])))
                self.assertGreaterEqual((y + .05) / (x + .05), 4.5, (tema, a, b))


class Segreti(unittest.TestCase):
    def test_nessuno(self):
        schema = re.compile(r"gh[pousr]_\w{30,}|github_pat_\w{30,}|AKIA[0-9A-Z]{16}|sk-[\w-]{30,}|-----BEGIN [A-Z ]*PRIVATE KEY|AIza[\w-]{35}")
        for base, _, file in os.walk(R):
            for f in file if "__pycache__" not in base else ():
                with open(os.path.join(base, f), "rb") as h:
                    s = h.read()
                self.assertIsNone(schema.search(s.decode("latin-1")), f)


class Motore(unittest.TestCase):
    def tab(self, *p, label="gpt"):
        return {"label": label, "partitions": [{"n": i + 1, "node": f"/dev/x{i + 1}", "start": a, "size": b, "fs": fs, "type": t} for i, (a, b, fs, t) in enumerate(p)]}

    def test_allarga_la_piu_grande_e_sposta_le_altre(self):
        a, b, c = uclone.pianifica(self.tab((2048, 204800, "vfat", "EFI"), (206848, 2048000, "ntfs", "W"), (2254848, 102400, "ntfs", "R")), 8388608, 512, True)
        self.assertEqual((a["nuovo_start"], a["nuovo_size"]), (2048, 204800)); self.assertGreater(b["nuovo_size"], 2048000)
        self.assertEqual(b["nuovo_start"] + b["nuovo_size"], c["nuovo_start"]); self.assertLessEqual(c["nuovo_start"] + c["nuovo_size"], 8388608 - 34)

    def test_non_supera_mai_il_disco_ne_si_sovrappone(self):
        minimo, uclone.minimo = uclone.minimo, lambda *_: 1
        try:
            for sett in (512, 4096):
                for grande in range(3000000, 40000000, 1234567):
                    for et in ("gpt", "dos"):
                        p = uclone.pianifica(self.tab((2048, 204800, "vfat", "c"), (206848, 5120000, "ext4", "83"), (5326848, 102400, "ntfs", "7"), label=et), grande, sett, True)
                        for x, y in zip(p, p[1:]):
                            self.assertLessEqual(x["nuovo_start"] + x["nuovo_size"], y["nuovo_start"])
                        self.assertLessEqual(p[-1]["nuovo_start"] + p[-1]["nuovo_size"], grande); self.assertTrue(all(x["nuovo_size"] > 0 for x in p))
        finally:
            uclone.minimo = minimo

    def test_se_non_ci_sta_si_ferma(self):
        minimo, uclone.minimo = uclone.minimo, lambda *_: 10 ** 12
        try:
            with self.assertRaises(uclone.Errore):
                uclone.pianifica(self.tab((2048, 5120000, "ntfs", "W")), 3000000, 512, True)
        finally:
            uclone.minimo = minimo
        with self.assertRaises(uclone.Errore):
            uclone.pianifica(self.tab((2048, 5120000, "crypto_LUKS", "W")), 3000000, 512, True)

    def test_mappa(self):
        with tempfile.NamedTemporaryFile("w", suffix=".map") as f:
            f.write("# commento\n0x0 ? 1\n0x00 0x1000 +\n0x1000 0x200 -\n"); f.flush()
            self.assertEqual(uclone.leggi_mappa(f.name), [(0, 4096, "+"), (4096, 512, "-")])
        self.assertEqual(uclone.leggi_mappa("/non/esiste"), [])

    def test_avvio_efi_per_ogni_processore(self):
        def pe(cpu):
            return b"MZ".ljust(0x3c, b"\0") + (0x40).to_bytes(4, "little") + b"PE\0\0" + cpu.to_bytes(2, "little")
        casi = (({"Microsoft/Boot/bootmgfw.efi": pe(0x8664)}, {"BOOTX64.EFI"}), ({"Microsoft/Boot/bootmgfw.efi": pe(0xaa64)}, {"BOOTAA64.EFI"}),
                ({"ubuntu/shimx64.efi": b"s", "ubuntu/grubx64.efi": b"g"}, {"BOOTX64.EFI", "grubx64.efi"}),
                ({"ubuntu/shimaa64.efi": b"s", "ubuntu/grubaa64.efi": b"g"}, {"BOOTAA64.EFI", "grubaa64.efi"}), ({"BOOT/bootaa64.efi": b"b"}, {"bootaa64.efi"}))
        for prima, dopo in casi:
            with tempfile.TemporaryDirectory() as d:
                for nome, dati in prima.items():
                    f = pathlib.Path(d, "EFI", nome); f.parent.mkdir(parents=True, exist_ok=True); f.write_bytes(dati)
                self.assertTrue(uclone.ripara_efi(d)); self.assertEqual(set(os.listdir(d + "/EFI/BOOT")), dopo)


if __name__ == "__main__":
    unittest.main()
