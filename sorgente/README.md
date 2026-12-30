# Wolmuti Clone (BETA): sorgente

ISO avviabile per clonare dischi e partizioni. Cinque lingue: i testi stanno in `motore/lingue/`.

- `motore/uclone.py` motore senza interfaccia: ogni riga stampata è un oggetto JSON. L'origine viene solo letta.
- `motore/testo.py` modalità testo, sopra il motore.
- `motore/grafica.py` interfaccia grafica (GTK 3), sopra il motore; stili in `grafica/`, condizioni in `legal/`. `prove/figure.py CARTELLA it|en|fr|pt|es 1280x800` ne fotografa le pagine con un motore finto.
- `manuale/crea.py FIGURE USCITA` crea i cinque manuali PDF.
- `iso/crea-iso.sh base` (una volta) e poi `iso/crea-iso.sh iso` creano la ISO in `/var/tmp/uc-iso`. Per prove veloci: `COMPRESSIONE="-comp zstd -Xcompression-level 3"`.
- ISO per ARM: `ARCH=arm64 iso/crea-iso.sh base|iso`, in `/var/tmp/uc-arm`. Su un PC Intel serve `qemu-user-static` con binfmt attivo; la base richiede circa 30 minuti. `prove/vm.sh` e `prove/schermo.sh` accettano `ARCH=arm64`. Provata solo in QEMU, senza Secure Boot.
- `video/crea.py FIGURE USCITA` crea i due video muti del sito nelle cinque lingue, dai testi in `video/testi.json`.
- `prove/vm.sh NOME "comando"` esegue un comando dentro la ISO in QEMU; `prove/dischi.sh gpt|mbr|altri|piccolo|guasti|immagine|partizione|raid|rete` sono le prove del motore; `prove/avvio.sh bios|uefi DISCO` avvia un clone; `prove/registro.py` prova la correzione del registro di Windows.

## Prima di pubblicare
- `prove/controlli.py`: traduzioni complete, licenza, nome, contrasto dei colori, segreti nei file, conti delle partizioni.
- `prove/vulnerabilita.py COMPONENTI.txt`: componenti con una correzione di sicurezza più nuova. In GitHub gira ogni lunedì, con i test e l'antivirus (`deposito/.github/workflows/controlli.yml`).

## Pubblicazione
1. `pubblica.sh ISO_X64 ISO_ARM64 FIGURE MANUALI VIDEO USCITA INDIRIZZO_DELLA_LIBRERIA_MEDIA` prepara tutto: contenuto dei rami `main` e `iso` di `wolmuti/wolmuti-clone-releases` e pagine del sito (`sito/pagine.py`).
2. Sul sito: immagini e video (`v<versione>/immagini/`) nella Libreria media, le cinque pagine come blocco HTML, voce `universal-clone` in Bacheca > Software wolmuti > Impostazioni (versione, repository, cinque manuali). Le altre voci non si toccano.
3. Controllo: `https://wolmuti.com/wp-json/wolmuti/v1/versione?app=universal-clone`.
   Pagine: `/<lingua>/wolmuti-clone...`; i vecchi indirizzi `universal-clone` rimandano a quelle con lo snippet 38.
4. Le statistiche (`motore/statistiche.py`) usano `POST /installazione`: un messaggio per avvio, perché la ISO non conserva nulla fra un avvio e l'altro.

## Come funziona
- I blocchi usati li elenca partclone; li copia ddrescue, che salta i settori illeggibili e tiene la mappa.
- Disco più piccolo: la testa della partizione si copia sul nuovo disco, la coda resta una fotografia dell'origine (dm-snapshot) e il file system viene ristretto su quell'unione: l'origine non cambia mai.
- Avvio: percorso EFI standard, driver NVMe/SATA nel registro di Windows, fstab, inizio partizione in NTFS e FAT.

## Limiti noti
- LVM, LUKS e BitLocker si copiano per intero; LVM si allarga (`pvresize`), i volumi al suo interno no.
- Settori logici diversi (512 e 4096 byte) fra i due dischi: rifiutato.
- RAID creati dal BIOS AMD (RAIDXpert): non riconosciuti. RAID Intel (IMSM): non ancora provato, nelle prove con i loop il volume non si riesce a creare.
- Non ancora provato con Windows veri, macOS veri né su PC reali.
