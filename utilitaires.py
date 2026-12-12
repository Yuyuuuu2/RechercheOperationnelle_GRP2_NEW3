"""Partie 1 : lecture, affichage et coût des problèmes de transport."""
from pathlib import Path

import numpy as np


DOSSIER = Path(__file__).resolve().parent / "problemes"


def verifier_equilibre(provisions, commandes):
    """Signale un problème non équilibré avant de lancer les algorithmes."""
    offre = sum(map(int, provisions))
    demande = sum(map(int, commandes))
    if offre != demande:
        raise ValueError(f"Problème non équilibré : {offre} disponibles, {demande} demandés.")


def lire_probleme(numero):
    """Accepte un numéro (1 à 24) ou un chemin. Renvoie coûts, provisions, commandes."""
    if str(numero).isdigit():
        chemin = DOSSIER / f"probleme{int(numero)}.txt"
    else:
        chemin = Path(numero)

    with chemin.open(encoding="utf-8-sig") as fichier:
        lignes = [ligne.split() for ligne in fichier if ligne.strip()]

    if not lignes or len(lignes[0]) != 2:
        raise ValueError("La première ligne doit contenir n et m.")
    n, m = map(int, lignes[0])
    if n <= 0 or m <= 0 or len(lignes) != n + 2:
        raise ValueError("Dimensions ou nombre de lignes incorrects.")
    for i, ligne in enumerate(lignes[1:-1], start=1):
        if len(ligne) != m + 1:
            raise ValueError(f"P{i} : il faut {m} coûts et une provision.")
    if len(lignes[-1]) != m:
        raise ValueError(f"Il faut {m} commandes.")

    tableau = np.array(lignes[1:-1], dtype=np.int64)
    couts = tableau[:, :m]
    provisions = tableau[:, m]
    commandes = np.array(lignes[-1], dtype=np.int64)
    if np.any(provisions < 0) or np.any(commandes < 0):
        raise ValueError("Les provisions et les commandes doivent être positives ou nulles.")
    verifier_equilibre(provisions, commandes)
    return couts, provisions, commandes


def cout_total(couts, b):
    """Somme des coûts unitaires multipliés par les quantités transportées."""
    couts, b = np.asarray(couts), np.asarray(b)
    if couts.ndim != 2 or couts.shape != b.shape:
        raise ValueError("Les deux matrices doivent avoir les mêmes dimensions.")
    # Ne multiplier que les cases utilisées, même pour les grandes matrices.
    indices = np.nonzero(b)
    return int(np.dot(couts[indices].astype(np.int64), b[indices].astype(np.int64)))


def afficher_table(titre, cellules, droite=None, bas=None):
    """Affiche toute matrice, avec éventuellement les provisions et commandes."""
    n = len(cellules)
    if not n or not len(cellules[0]):
        raise ValueError("Tableau vide.")
    m = len(cellules[0])
    if any(len(ligne) != m for ligne in cellules):
        raise ValueError("Tableau non rectangulaire.")
    if droite is not None and len(droite) != n:
        raise ValueError("Nombre de provisions incorrect.")
    if bas is not None and len(bas) != m:
        raise ValueError("Nombre de commandes incorrect.")

    lignes = [[""] + [f"C{j + 1}" for j in range(m)]]
    for i, ligne in enumerate(cellules):
        lignes.append([f"P{i + 1}"] + list(map(str, ligne)))
    if droite is not None:
        lignes[0].append("Provisions")
        for i, valeur in enumerate(droite, start=1):
            lignes[i].append(str(valeur))
    if bas is not None:
        lignes.append(["Commandes"] + list(map(str, bas)))
        if droite is not None:
            lignes[-1].append(str(sum(map(int, droite))))

    # Une largeur par colonne, en tenant compte des titres et des signes moins.
    largeurs = [max(map(len, colonne)) for colonne in zip(*lignes)]
    trait = "+" + "+".join("-" * (w + 2) for w in largeurs) + "+"
    print(f"\n{titre}")
    print(trait)
    for ligne in lignes:
        print("| " + " | ".join(x.rjust(w) for x, w in zip(ligne, largeurs)) + " |")
        print(trait)


if __name__ == "__main__":
    for numero in range(1, 25):
        a, p, c = lire_probleme(numero)
        afficher_table(f"Problème {numero} - Matrice des coûts", a, p, c)
