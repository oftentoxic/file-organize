"""
Organizátor súborov
--------------------
Automaticky roztriedi súbory v zadanom priečinku do podpriečinkov
podľa typu (obrázky, dokumenty, videá, archívy, hudba, kód, ostatné).

Použitie:
    python organizuj_subory.py "C:/Users/TvojeMeno/Downloads"

Najprv sa spustí v DRY-RUN režime (nič nepresunie, len ukáže čo by urobil).
Ak si spokojný s výstupom, spusti skript znova s parametrom --run,
aby sa súbory reálne presunuli.

Príklad:
    python organizuj_subory.py "C:/Users/TvojeMeno/Downloads" --run
"""

import argparse
import shutil
import sys
from datetime import datetime
from pathlib import Path

# Mapovanie prípon na kategórie/priečinkov
KATEGORIE = {
    "Obrazky": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp", ".heic"],
    "Dokumenty": [".pdf", ".docx", ".doc", ".txt", ".xlsx", ".xls", ".pptx", ".ppt", ".csv", ".odt"],
    "Videa": [".mp4", ".mkv", ".mov", ".avi", ".wmv", ".flv", ".webm"],
    "Hudba": [".mp3", ".wav", ".flac", ".aac", ".ogg", ".m4a"],
    "Archivy": [".zip", ".rar", ".7z", ".tar", ".gz"],
    "Kod": [".py", ".js", ".html", ".css", ".java", ".cpp", ".c", ".json", ".sql", ".ipynb"],
    "Instalatory": [".exe", ".msi", ".dmg", ".apk"],
}


def zisti_kategoriu(pripona: str) -> str:
    """Vráti názov kategórie pre danú príponu, inak 'Ostatne'."""
    pripona = pripona.lower()
    for kategoria, pripony in KATEGORIE.items():
        if pripona in pripony:
            return kategoria
    return "Ostatne"


def organizuj(cesta: str, dry_run: bool = True):
    priecinok = Path(cesta)
    skript = Path(__file__).resolve()

    if not priecinok.exists() or not priecinok.is_dir():
        print(f"Chyba: priečinok '{cesta}' neexistuje.")
        sys.exit(1)

    subory = [f for f in priecinok.iterdir() if f.is_file()]

    if not subory:
        print("V priečinku nie sú žiadne súbory na roztriedenie.")
        return

    log_zaznamy = []
    presunute = 0

    print(f"\n{'DRY-RUN (náhľad, nič sa nepresunie)' if dry_run else 'REÁLNE PRESÚVANIE SÚBOROV'}")
    print(f"Priečinok: {priecinok}\n")

    for subor in subory:
        if subor.resolve() == skript:
            print(f"  Preskakujem skript: {subor.name}")
            continue

        if subor.name.startswith("organizacia_log_") and subor.suffix.lower() == ".txt":
            print(f"  Preskakujem log súbor: {subor.name}")
            continue

        kategoria = zisti_kategoriu(subor.suffix)
        cielovy_priecinok = priecinok / kategoria
        cielova_cesta = cielovy_priecinok / subor.name

        print(f"  {subor.name}  ->  {kategoria}/")
        log_zaznamy.append(f"{subor.name} -> {kategoria}/")

        if not dry_run:
            cielovy_priecinok.mkdir(exist_ok=True)

            # Ak súbor s rovnakým menom už existuje, pridáme príponu s číslom
            if cielova_cesta.exists():
                zaklad = subor.stem
                pripona = subor.suffix
                pocitadlo = 1
                while cielova_cesta.exists():
                    cielova_cesta = cielovy_priecinok / f"{zaklad}_{pocitadlo}{pripona}"
                    pocitadlo += 1

            shutil.move(str(subor), str(cielova_cesta))
            presunute += 1

    print(f"\nSpolu súborov: {len(subory)}")

    if dry_run:
        print("\nToto bol len náhľad. Nič sa nezmenilo.")
        print("Ak chceš súbory reálne presunúť, spusti skript s parametrom --run:")
        print(f'   python organizuj_subory.py "{cesta}" --run')
    else:
        print(f"Presunutých súborov: {presunute}")

        # Uložíme log do súboru pre prípad, že by si to chcel vrátiť späť
        log_subor = priecinok / f"organizacia_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        with open(log_subor, "w", encoding="utf-8") as f:
            f.write("\n".join(log_zaznamy))
        print(f"Log uložený do: {log_subor}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Chýba cesta k priečinku.")
        print('Použitie: python organizuj_subory.py "C:/cesta/k/priecinku" [--run]')
        sys.exit(1)

    cielova_cesta = sys.argv[1]
    skutocny_beh = "--run" in sys.argv

    organizuj(cielova_cesta, dry_run=not skutocny_beh)