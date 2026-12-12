import numpy as np

from graphe_BFS import (construire_graphe, bfs, detecter_cycle,
                        est_connexe, rendre_connexe)

BLOC = 256  # lignes traitées à la fois (limite la mémoire pour les grands n)


# ---------------------------------------------------------------- Affichage
def arete(i, j):
    return f"(P{i + 1}, C{j + 1})"


def afficher_table(titre, cellules, droite=None, bas=None):
    """Tableau aligné : toutes les colonnes ont la même largeur."""
    n, m = len(cellules), len(cellules[0])
    lignes = [[""] + [f"C{j + 1}" for j in range(m)]]
    lignes += [[f"P{i + 1}"] + [str(x) for x in cellules[i]] for i in range(n)]
    if droite is not None:
        lignes[0].append("Provisions")
        for i in range(n):
            lignes[i + 1].append(str(droite[i]))
    if bas is not None:
        total = [str(sum(int(x) for x in droite))] if droite is not None else []
        lignes.append(["Commandes"] + [str(x) for x in bas] + total)
    largeur = max(len(x) for ligne in lignes for x in ligne)
    trait = "+" + "+".join(["-" * (largeur + 2)] * len(lignes[0])) + "+"
    print(f"\n{titre}")
    print(trait)
    for ligne in lignes:
        print("| " + " | ".join(x.rjust(largeur) for x in ligne) + " |")
        print(trait)


def afficher_proposition(b, base, p, c):
    n, m = b.shape
    cellules = [[int(b[i, j]) if (i, j) in base else "." for j in range(m)]
                for i in range(n)]
    afficher_table("Proposition de transport (. = hors base)", cellules, p, c)


def cout_total(couts, b):
    lignes, colonnes = np.nonzero(b)
    return int(np.dot(np.asarray(couts)[lignes, colonnes].astype(np.int64),
                      b[lignes, colonnes]))


# ---------------------------------------------------------------- Cycles
def maximiser(b, base, cases, verbose):
    """cases : signes alternés + - + - ... Renvoie delta."""
    moins = cases[1::2]
    delta = min(int(b[x]) for x in moins)
    if verbose:
        print("  Conditions sur le cycle :")
        for k, (i, j) in enumerate(cases):
            signe = "+" if k % 2 == 0 else "-"
            condition = "" if k % 2 == 0 else f" >= 0, donc delta <= {b[i, j]}"
            print(f"    {arete(i, j)} : {b[i, j]} {signe} delta{condition}")
        print(f"  delta = {delta}")
    for k, case in enumerate(cases):
        b[case] += delta if k % 2 == 0 else -delta

    vides = sorted(x for x in moins if b[x] == 0)
    # Pivot dégénéré (delta = 0) : une seule arête sort, la base reste un arbre
    if delta == 0:
        vides = vides[:1]
    for i, j in vides:
        base.discard((i, j))
        if verbose:
            print(f"  Arête supprimée : {arete(i, j)}")
    return delta


def rendre_arbre(a, b, base, p, c, verbose):
    """Supprime les cycles puis rend le graphe connexe. Renvoie la base."""
    n, m = a.shape
    cases = detecter_cycle(base, n, m, verbose)
    while cases is not None:
        # On oriente le cycle pour que le coût n'augmente pas
        if sum((-1) ** k * int(a[x]) for k, x in enumerate(cases)) > 0:
            cases = cases[1:] + cases[:1]
        maximiser(b, base, cases, verbose)
        cases = detecter_cycle(base, n, m, verbose)

    if not est_connexe(base, n, m, verbose):
        base = rendre_connexe(a, base, verbose)
        if verbose:
            afficher_proposition(b, base, p, c)
    return base


# ---------------------------------------------------------------- Potentiels
def potentiels(a, base):
    """E(Pi) - E(Cj) = a[i, j] sur les arêtes de la base, avec E(P1) = 0."""
    n, m = a.shape
    ordre, parents = bfs(construire_graphe(base, n, m), "P1")
    e = {"P1": 0}
    for s in ordre[1:]:
        pere = parents[s]
        k, l = int(s[1:]) - 1, int(pere[1:]) - 1
        if s[0] == "C":  # client découvert depuis un fournisseur
            e[s] = e[pere] - int(a[l, k])
        else:            # fournisseur découvert depuis un client
            e[s] = e[pere] + int(a[k, l])
    u = np.array([e[f"P{i + 1}"] for i in range(n)], dtype=np.int64)
    v = np.array([e[f"C{j + 1}"] for j in range(m)], dtype=np.int64)
    return u, v


def arete_ameliorante(a, u, v, bland):
    """Coût marginal le plus négatif (ou le premier négatif si bland)."""
    meilleur, case = 0, None
    for debut in range(0, a.shape[0], BLOC):
        marg = a[debut:debut + BLOC] - u[debut:debut + BLOC, None] + v
        if bland:
            negatifs = np.flatnonzero(marg < 0)
            if negatifs.size:
                i, j = divmod(int(negatifs[0]), a.shape[1])
                return (debut + i, j), int(marg[i, j])
        else:
            k = int(marg.argmin())
            i, j = divmod(k, a.shape[1])
            if marg[i, j] < meilleur:
                meilleur, case = int(marg[i, j]), (debut + i, j)
    return case, meilleur


# ---------------------------------------------------------------- Algorithme
def marche_pied(couts, provisions, commandes, proposition, verbose=False):
    a = np.asarray(couts)
    b = np.array(proposition, dtype=np.int64)  # copie
    p = np.asarray(provisions, dtype=np.int64)
    c = np.asarray(commandes, dtype=np.int64)
    n, m = a.shape
    if (b.shape != (n, m) or (b < 0).any()
            or not np.array_equal(b.sum(axis=1), p)
            or not np.array_equal(b.sum(axis=0), c)):
        raise ValueError("Proposition initiale incompatible avec les contraintes")

    base = set(zip(*(x.tolist() for x in np.nonzero(b))))

    iteration, degeneres = 0, 0
    while True:
        iteration += 1
        if verbose:
            print(f"\n{'=' * 20} Itération {iteration} {'=' * 20}")
            afficher_proposition(b, base, p, c)
            print(f"Coût total : {cout_total(a, b)}")
            degeneree = (len(base) != n + m - 1
                         or not est_connexe(base, n, m, False))
            print(f"Arêtes : {len(base)}, attendu : {n + m - 1} -> "
                  + ("dégénérée" if degeneree else "non dégénérée"))

        base = rendre_arbre(a, b, base, p, c, verbose)
        u, v = potentiels(a, base)
        # Règle de Bland après trop de pivots dégénérés : évite de boucler
        bland = degeneres > n + m
        case, valeur = arete_ameliorante(a, u, v, bland)

        if verbose:
            print("\nPotentiels : " + ", ".join(
                [f"E(P{i + 1}) = {x}" for i, x in enumerate(u.tolist())]
                + [f"E(C{j + 1}) = {x}" for j, x in enumerate(v.tolist())]))
            potentiel = u[:, None] - v
            afficher_table("Coûts potentiels", potentiel.tolist())
            afficher_table("Coûts marginaux", (a - potentiel).tolist())

        if case is None:
            break

        i, j = case
        if verbose:
            print(f"\nArête améliorante : {arete(i, j)}, coût marginal {valeur}")
        base.add((i, j))
        cases = detecter_cycle(base, n, m, verbose)
        k = cases.index((i, j))  # l'arête ajoutée porte le premier "+"
        cases = cases[k:] + cases[:k]
        delta = maximiser(b, base, cases, verbose)
        degeneres = degeneres + 1 if delta == 0 else 0

    if verbose:
        print("\nTous les coûts marginaux sont positifs ou nuls : proposition optimale")
        afficher_proposition(b, base, p, c)
        print(f"Coût total optimal : {cout_total(a, b)}")
    return b


# Exemple de l'énoncé (figure 1.1), à partir de Nord-Ouest
if __name__ == "__main__":
    marche_pied(
        [[30, 20, 20], [10, 50, 20], [50, 40, 30], [30, 20, 30]],
        [450, 250, 250, 450],
        [500, 600, 300],
        [[450, 0, 0], [50, 200, 0], [0, 250, 0], [0, 150, 300]],
        verbose=True,
    )