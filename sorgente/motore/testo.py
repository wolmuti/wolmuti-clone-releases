#!/usr/bin/env python3
"""Wolmuti Clone: modalità testo. Funziona su ogni schermo e anche da console seriale."""
import json, os, subprocess, sys

import lingue
from lingue import t

MOTORE = os.path.join(os.path.dirname(os.path.realpath(__file__)), "uclone.py")


def scegli(domanda, voci, predefinita=1):
    print("\n" + domanda)
    for i, v in enumerate(voci, 1):
        print(f"  {i}) {v}")
    while True:
        r = input(f"[{predefinita}] > ").strip() or str(predefinita)
        if r.isdigit() and 1 <= int(r) <= len(voci):
            return int(r) - 1


def grande(b):
    for u in ("B", "kB", "MB", "GB"):
        if b < 1000:
            return f"{b:.0f} {lingue.unita(u)}"
        b /= 1000
    return lingue.numero(f"{b:.1f} ") + lingue.unita("TB")


def descrivi(d):
    s = f"{d['modello'] or d['raid'] or '?'}  {grande(d['byte'])}  {(d['bus'] or d['raid'] or '').upper()}  {d['dev']}"
    fs = ", ".join(sorted({p["fs"] for p in d["partizioni"] if p["fs"]}))
    if fs:
        s += f"  ({fs})"
    if d["settori_danneggiati"]:
        s += "  ! " + t("bad_sectors_3", settori_danneggiati=d['settori_danneggiati'])
    if d["smart_buono"] is False:
        s += "  ! " + t("disk_failing")
    return s


def righe(*args):
    p = subprocess.Popen([sys.executable, MOTORE, "--lingua", lingue.LINGUA, *args], stdout=subprocess.PIPE, text=True)
    for r in p.stdout:
        yield json.loads(r)


def clona():
    dischi = next(r for r in righe("dischi") if r["tipo"] == "dischi")["dischi"]
    dischi = [d for d in dischi if not d["avvio"]]
    if len(dischi) < 2:
        print(t("at_least_two_connected_disks_are"))
        return
    o = dischi[scegli(t("which_disk_do_you_want_to"), [descrivi(d) for d in dischi])]
    altri = [d for d in dischi if d is not o and d["dev"] not in o["membri"]]
    if not altri:
        print(t("no_other_disk_available"))
        return
    d = altri[scegli(t("onto_which_disk"), [descrivi(x) for x in altri])]
    e = ("ignora", "riprova", "fermati")[scegli(t("if_i_find_bad_sectors"), [
        t("ignore_and_continue"), t("retry_3_times_then_continue"),
        t("stop_at_the_first_error")])]
    m = ("usato", "settori")[scegli(t("what_should_i_copy"), [
        t("used_space_only_fast"), t("sector_by_sector")])]
    v = scegli(t("check_the_copy_at_the_end"), [t("yes"), t("no")])
    vuoto = lambda x: not x["partizioni"] and not x["fs"]
    if vuoto(o) and not vuoto(d):
        print("\n" + t("stop_the_disk_to_copy_is"))
        if scegli(t("what_should_i_do"), [t("back_to_the_menu"), t("copy_anyway")]) == 0:
            return
    parola = t("erase")
    print("\n" + t("warning_everything_on_this_disk_will"))
    print("  " + descrivi(d))
    if input(t("type_to_start", parola=parola)).strip() != parola:
        print(t("cancelled"))
        return
    args = ["clona", o["dev"], d["dev"], "--errori", e, "--modo", m, "--conferma", "--anche-vuoto", *(f"--impronta-{k}={x['seriale'] or ''}:{x['byte']}" for k, x in (("origine", o), ("destinazione", d)))] + (["--no-verifica"] if v else [])
    for r in righe(*args):
        if r["tipo"] == "avanzamento":
            if r["totale"]:
                print(f"\r  {100 * r['fatti'] // r['totale']:3d}%  {grande(r['fatti'])} / {grande(r['totale'])}  {grande(r['velocita'])}/s  "
                      + t("skipped_2") + f" {r['saltati']}   ", end="", flush=True)
        elif r["tipo"] == "controllo":
            print(f"\r  {100 * r['fatti'] // max(r['totale'], 1):3d}%   ", end="", flush=True)
        elif r["tipo"] == "passo":
            print("\n- " + r["testo"])
        elif r["tipo"] in ("avviso", "errore"):
            print("\n! " + r["testo"])
        elif r["tipo"] == "fine":
            print("\n" + t("clone_finished") + (" " + t("copy_checked_identical") if r["verificato"] else ""))
            if r["saltati"]:
                print(t("unreadable_sectors_skipped_affected_files", saltati=r['saltati']))
                for dev, nomi in r["file"].items():
                    for n in nomi or [t("none_identified")]:
                        print(f"  {dev}: {n}")


def ripara():
    dischi = [d for d in next(r for r in righe("dischi") if r["tipo"] == "dischi")["dischi"] if not d["avvio"]]
    if not dischi:
        print(t("no_disk_found"))
        return
    d = dischi[scegli(t("which_disk_needs_its_boot_fixed"), [descrivi(x) for x in dischi])]
    for r in righe("ripara", d["dev"]):
        print("  " + (r.get("testo") or t("boot_fixed") + (", ".join(r["trovati"]) or t("no_system_found"))))


def cambia_lingua():
    lingue.usa(list(lingue.LINGUE)[scegli(t("language"), list(lingue.LINGUE.values()))])
    subprocess.run(["loadkeys", "-u", os.path.join(os.path.dirname(MOTORE), "tastiere", lingue.TASTIERE[lingue.LINGUA] + ".kmap")], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def principale():
    if "--lingua" in sys.argv:
        lingue.usa(sys.argv[sys.argv.index("--lingua") + 1])
    print("\nWolmuti Clone BETA")
    print(t("free_test_version_without_warranty_back"))
    while True:
        s = scegli(t("to_continue_you_must_accept_the"),
                   [t("i_accept"), t("read_the_terms"), "Language / Lingua", t("shut_down")])
        if s == 0:
            if scegli(t("i_specifically_approve"), [t("i_approve"), t("back")], 2) == 0:
                break
        elif s == 1:
            subprocess.run(["more"], input=lingue.condizioni(), text=True)
        elif s == 2:
            cambia_lingua()
        else:
            subprocess.run(["systemctl", "poweroff"])
            return
    while True:
        s = scegli(t("what_do_you_want_to_do"), [
            t("clone_a_disk"), t("fix_the_boot"), "Language / Lingua",
            t("restart"), t("shut_down")])
        if s == 2:
            cambia_lingua()
        elif s > 2:
            subprocess.run(["systemctl", "reboot" if s == 3 else "poweroff"])
            return
        else:
            (clona, ripara)[s]()


if __name__ == "__main__":
    try:
        principale()
    except (KeyboardInterrupt, EOFError):
        print()
