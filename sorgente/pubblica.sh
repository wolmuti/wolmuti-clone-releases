#!/bin/bash
# Prepara, senza pubblicare nulla, i rami main e iso del repository e le pagine del sito. Uso: pubblica.sh ISO_X64 ISO_ARM64|- FIGURE MANUALI VIDEO USCITA [INDIRIZZO_IMMAGINI_E_VIDEO]
set -euo pipefail
Q=$(cd "$(dirname "$0")" && pwd); V=$(cat "$Q/VERSIONE"); ISO=$1; ARM=$2; U=$6; D=$U/main/v$V
rm -rf "$U/main" "$U/iso" "$U/sito"; mkdir -p "$D" "$U/iso/v$V" "$U/sito"
python3 "$Q/sito/pagine.py" "$ISO" "$ARM" "$3" "$U/iso/v$V" "$U/sito" "${@:7}"
mv "$U/sito/schermate" "$D/"; for l in it en fr pt es; do for f in "$5/$l"/*; do cp "$f" "$U/sito/immagini/wolmuti-clone-$V-$l-$(basename "$f")"; done; done
mkdir "$D/immagini"; cp "$U"/sito/immagini/* "$D/immagini/"   # da qui vanno nella Libreria media
cp "$4"/WolmutiClone_"$V"_Manuale_*.pdf "$D/"
[ "$ARM" = - ] || xorriso -osirrox on -indev "$ARM" -extract /COMPONENTI.txt "$D/COMPONENTI-ARM64.txt" 2> /dev/null
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
xorriso -osirrox on -indev "$ISO" -extract /LICENZA-LICENSE.txt "$D/LICENZA-LICENSE.txt" -extract /COMPONENTI.txt "$D/COMPONENTI.txt" 2> /dev/null; chmod 644 "$D"/*.txt
python3 - "$Q/novita/$V.json" "$V" > "$D/NOVITA.md" <<'P'
import json, sys
n = json.load(open(sys.argv[1])); print(f"# Wolmuti Clone {sys.argv[2]} ({n['data']})")
for l, t in (("it", "Italiano"), ("en", "English"), ("fr", "Français"), ("pt", "Português"), ("es", "Español")):
    print(f"\n## {t}\n" + "".join(f"\n- {x}" for x in n[l]))
P
for f in "$ISO" "$ARM"; do [ "$f" = - ] || (cd "$(dirname "$f")" && sha256sum "$(basename "$f")"); done > "$D/SHA256.txt"; (cd "$D" && sha256sum *.pdf LICENZA-LICENSE.txt COMPONENTI*.txt immagini/*.mp4) >> "$D/SHA256.txt"
(cd "$U/iso/v$V" && sha256sum *.iso.0*) >> "$D/SHA256.txt"
cp -r "$Q/deposito/." "$U/main/"; cp "$Q/SECURITY.md" "$U/main/"; cp "$D/LICENZA-LICENSE.txt" "$D/COMPONENTI.txt" "$U/main/"
mkdir "$U/main/sorgente"; (cd "$Q" && tar c --exclude=__pycache__ .) | tar x -C "$U/main/sorgente"
mkdir "$U/main/sorgente/sito/pagine"; cp "$U"/sito/pagina-*.html "$U/main/sorgente/sito/pagine/"   # copia di ciò che va in WordPress
