"""Programme principal : menu interactif du projet de transport équilibré.

Format attendu des fichiers problemes/*.txt (la mise en page importe peu,
seuls les entiers comptent) :
    n m
    a11 ... a1m P1
    ...
    an1 ... anm Pn
    C1 ... Cm
"""
import re
from pathlib import Path

import numpy as np

from initialisation import nord_ouest, balas_hammer
from marche_pied import marche_pied, afficher_table, cout_total

RACINE = Path(__file__).resolve().parent
DOSSIER_PROBLEMES = RACINE / "problemes"

METHODES = {
    "NO": ("Nord-Ouest", nord_ouest),
    "BH": ("Balas-Hammer", balas_hammer),
}


# ------------------------------------------------------------------ Lecture
def _cle_naturelle(chemin):
    """Tri 1, 2, ..., 10 (et non 1, 10, 2)."""
    return [int(t) if t.isdigit() else t
            for t in re.split(r"(\d+)", chemin.stem)]


def lister_problemes(dossier=DOSSIER_PROBLEMES):
    return sorted(Path(dossier).glob("*.txt"), key=_cle_naturelle)


def lire_probleme(chemin):
    """Renvoie (couts, provisions, commandes) sous forme de tableaux numpy."""
    texte = Path(chemin).read_text(encoding="utf-8")
    valeurs = [int(x) for x in re.findall(r"-?\d+", texte)]
    n, m = valeurs[0], valeurs[1]
    attendu = 2 + n * (m + 1) + m
    if len(valeurs) < attendu:
        raise ValueError(f"{Path(chemin).name} : {len(valeurs)} entiers lus, "
                         f"{attendu} attendus")
    reste = valeurs[2:]
    couts = np.zeros((n, m), dtype=np.int64)
    provisions = np.zeros(n, dtype=np.int64)
    for i in range(n):
        ligne = reste[i * (m + 1):(i + 1) * (m + 1)]
        couts[i] = ligne[:m]
        provisions[i] = ligne[m]
    commandes = np.array(reste[n * (m + 1):n * (m + 1) + m], dtype=np.int64)
    return couts, provisions, commandes


# ---------------------------------------------------------------- Résolution
def resoudre(couts, provisions, commandes, methode, verbose=True):
    """Initialisation (NO ou BH) puis marche-pied avec potentiels.
    Renvoie (proposition initiale, proposition optimale)."""
    nom, initialiser = METHODES[methode]
    if verbose:
        afficher_table("Matrice des coûts", couts.tolist(),
                       provisions.tolist(), commandes.tolist())
    b0 = initialiser(couts, provisions, commandes, verbose=verbose)
    if verbose:
        print(f"\n{'#' * 60}\nOptimisation par marche-pied "
              f"(départ : {nom})\n{'#' * 60}")
    b = marche_pied(couts, provisions, commandes, b0, verbose=verbose)
    return b0, b


# -------------------------------------------------------------------- Menu
def choisir_probleme(fichiers):
    print("\nProblèmes disponibles :")
    for k, f in enumerate(fichiers, 1):
        print(f"  {k:>2}. {f.stem}")
    while True:
        s = input(f"Numéro du problème (1-{len(fichiers)}, q pour quitter) : ").strip()
        if s.lower() in ("q", "quit", "quitter"):
            return None
        if s.isdigit() and 1 <= int(s) <= len(fichiers):
            return fichiers[int(s) - 1]
        print("Choix invalide.")


def choisir_methode():
    print("\nProposition initiale :")
    print("  1. Nord-Ouest")
    print("  2. Balas-Hammer")
    print("  3. Les deux")
    while True:
        s = input("Votre choix (1-3) : ").strip()
        if s in ("1", "2", "3"):
            return {"1": ["NO"], "2": ["BH"], "3": ["NO", "BH"]}[s]
        print("Choix invalide.")


def main():
    fichiers = lister_problemes()
    if not fichiers:
        print(f"Aucun fichier .txt dans {DOSSIER_PROBLEMES}")
        return
    while True:
        fichier = choisir_probleme(fichiers)
        if fichier is None:
            print("Au revoir.")
            return
        couts, provisions, commandes = lire_probleme(fichier)
        print(f"\n=== {fichier.stem} : {len(provisions)} fournisseurs, "
              f"{len(commandes)} clients ===")
        for methode in choisir_methode():
            print(f"\n{'=' * 60}\n{METHODES[methode][0].upper()}\n{'=' * 60}")
            _, b = resoudre(couts, provisions, commandes, methode)
            print(f"\nCoût optimal ({METHODES[methode][0]}) : "
                  f"{cout_total(couts, b)}")
        if input("\nTraiter un autre problème ? (o/n) : ").strip().lower() != "o":
            print("Au revoir.")
            return


if __name__ == "__main__":
    main()
