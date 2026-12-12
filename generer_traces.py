"""Génère les traces d'exécution complètes : une par problème et par méthode
(24 NO + 24 BH) dans traces/."""
from contextlib import redirect_stdout

from main import (RACINE, lister_problemes, lire_probleme, resoudre, METHODES)
from marche_pied import cout_total

DOSSIER_TRACES = RACINE / "traces"


def generer():
    DOSSIER_TRACES.mkdir(exist_ok=True)
    fichiers = lister_problemes()
    for k, f in enumerate(fichiers, 1):
        couts, p, c = lire_probleme(f)
        for methode, (nom, _) in METHODES.items():
            sortie = DOSSIER_TRACES / f"trace_{k:02d}_{methode}.txt"
            with sortie.open("w", encoding="utf-8") as out, redirect_stdout(out):
                print(f"Problème {k} ({f.stem}) - proposition initiale : {nom}")
                _, b = resoudre(couts, p, c, methode, verbose=True)
                print(f"\nCoût optimal final : {cout_total(couts, b)}")
            print(f"{sortie.name} écrit")
    print(f"\n{len(fichiers) * len(METHODES)} traces dans {DOSSIER_TRACES}")


if __name__ == "__main__":
    generer()
