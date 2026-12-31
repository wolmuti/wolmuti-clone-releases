# Wolmuti Clone: note per chi lavora sul repository
- Policy ufficiali Wolmuti: https://claude.ai/artifact/8S5HisVaovg9Sp9y5Gu7rC . Pubblicare o cambiare il sito solo dopo il sì di Alex.
- Codice interno `universal-clone`: API `wolmuti/v1`, statistiche, cartella `/opt/universal-clone` non cambiano. Tutto ciò che si vede si chiama Wolmuti Clone, anche l’etichetta della chiavetta (`WOLMUTI_CLONE` dalla beta.3). Le pagine del sito sono `/<lingua>/wolmuti-clone...`; i vecchi indirizzi `universal-clone` rimandano a quelle (snippet 38, da non togliere).
- Una versione pubblicata non si modifica: si crea `v<versione>/` nuova e, nel ramo `iso`, le parti da 90 MB. Sul sito e nei due rami resta solo l’ultima versione (Alex, 31/12/2026): dopo aver aggiornato e controllato il sito si tolgono le cartelle precedenti e i loro file nella Libreria media.
- `v<versione>/`: cinque manuali, `LICENZA-LICENSE.txt`, `SHA256.txt`, `COMPONENTI.txt` e `COMPONENTI-ARM64.txt`, `NOVITA.md`, `immagini/` (schermate e video da caricare nella Libreria media), `schermate/<lingua>/` (usate dalla demo del sito).
- Prima di pubblicare: `python3 sorgente/prove/controlli.py`, `sorgente/prove/vulnerabilita.py`, prove in QEMU (vedi `sorgente/README.md`).
- Testi solo in `sorgente/motore/lingue`, `legal`, `manuale/testi`, `novita`, `sito/testi.json`, `video/testi.json`, sempre in it, en, fr, pt, es.
