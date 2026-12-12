"""Partie 2 : propositions initiales (Nord-Ouest et Balas-Hammer).

Signature commune : f(couts, provisions, commandes, verbose=False)
-> matrice numpy (n, m) des quantités transportées b[i, j].
"""
import numpy as np

from marche_pied import afficher_table, cout_total, arete

BLOC = 256  # lignes traitées à la fois (limite la mémoire pour n = 10 000)


def verifier_equilibre(provisions, commandes):
    if int(np.sum(provisions)) != int(np.sum(commandes)):
        raise ValueError("Problème non équilibré : somme des Pi != somme des Cj")


def afficher_resultat(nom, couts, b, provisions, commandes):
    afficher_table(f"Proposition initiale ({nom})", b.tolist(),
                   list(provisions), list(commandes))
    print(f"Coût total ({nom}) : {cout_total(couts, b)}")


# ================================================================ Nord-Ouest
def nord_ouest(couts, provisions, commandes, verbose=False):
    """On part de la case en haut à gauche et on remplit au maximum.
    Provision épuisée -> ligne suivante ; commande satisfaite -> colonne suivante.
    """
    verifier_equilibre(provisions, commandes)
    n, m = len(provisions), len(commandes)
    p = [int(x) for x in provisions]  # copies : on ne modifie pas les données
    c = [int(x) for x in commandes]
    b = np.zeros((n, m), dtype=np.int64)

    if verbose:
        print("\n--- Algorithme Nord-Ouest ---")
    i = j = 0
    while i < n and j < m:
        q = min(p[i], c[j])
        b[i, j] = q
        p[i] -= q
        c[j] -= q
        if verbose:
            print(f"  {arete(i, j)} <- {q}")
        # Si les deux s'annulent, on avance en diagonale (cas dégénéré,
        # corrigé ensuite par le test de connexité du marche-pied)
        if p[i] == 0:
            i += 1
        if c[j] == 0:
            j += 1

    if verbose:
        afficher_resultat("Nord-Ouest", couts, b, provisions, commandes)
    return b


# ============================================================= Balas-Hammer
def deux_minima(a, lignes, colonnes):
    """Pour chaque ligne de `lignes`, restreinte aux `colonnes` encore actives :
    pénalité (2e plus petit coût - plus petit), plus petit coût,
    indice du plus petit et du 2e plus petit.
    Pénalité = -1 si la ligne n'a plus qu'une case (non définie).
    """
    k = len(lignes)
    pen = np.full(k, -1, dtype=np.int64)
    mini = np.zeros(k, dtype=np.int64)
    i1 = np.full(k, -1, dtype=np.int64)
    i2 = np.full(k, -1, dtype=np.int64)
    if k == 0 or len(colonnes) == 0:
        return pen, mini, i1, i2
    if len(colonnes) == 1:
        mini[:] = a[lignes, colonnes[0]]
        i1[:] = colonnes[0]
        return pen, mini, i1, i2

    for d in range(0, k, BLOC):
        sous = a[np.ix_(lignes[d:d + BLOC], colonnes)].astype(np.int64)
        deux = np.argpartition(sous, 1, axis=1)[:, :2]
        v = np.take_along_axis(sous, deux, axis=1)
        # on remet les deux minima dans l'ordre (égalité : plus petit indice)
        inverse = (v[:, 0] > v[:, 1]) | ((v[:, 0] == v[:, 1])
                                         & (deux[:, 0] > deux[:, 1]))
        deux[inverse] = deux[inverse][:, ::-1]
        v[inverse] = v[inverse][:, ::-1]
        pen[d:d + BLOC] = v[:, 1] - v[:, 0]
        mini[d:d + BLOC] = v[:, 0]
        i1[d:d + BLOC] = colonnes[deux[:, 0]]
        i2[d:d + BLOC] = colonnes[deux[:, 1]]
    return pen, mini, i1, i2


def afficher_penalites(a, pl, pc, ligne_active, col_active):
    """Coûts restants, pénalité des lignes à droite, des colonnes en bas.
    '-' = ligne/colonne retirée ; '/' = pénalité non définie (une seule case)."""
    def txt(x, actif):
        return "-" if not actif else ("/" if x < 0 else str(x))
    n, m = len(pl), len(pc)
    lignes = [[""] + [f"C{j + 1}" for j in range(m)] + ["Pénalité"]]
    for i in range(n):
        lignes.append([f"P{i + 1}"]
                      + [str(a[i, j]) if ligne_active[i] and col_active[j] else "-"
                         for j in range(m)]
                      + [txt(pl[i], ligne_active[i])])
    lignes.append(["Pénalité"] + [txt(pc[j], col_active[j]) for j in range(m)] + [""])
    largeur = max(len(x) for ligne in lignes for x in ligne)
    trait = "+" + "+".join(["-" * (largeur + 2)] * len(lignes[0])) + "+"
    print(trait)
    for ligne in lignes:
        print("| " + " | ".join(x.rjust(largeur) for x in ligne) + " |")
        print(trait)


def balas_hammer(couts, provisions, commandes, verbose=False):
    """Tant qu'il reste des lignes / colonnes :
    1. pénalité de chaque ligne et colonne active = écart entre ses deux plus
       petits coûts (sur les cases encore actives) ;
    2. on prend la ligne / colonne de pénalité maximale ;
       égalité -> plus petit coût minimal, puis plus grande quantité possible ;
    3. on remplit au maximum sa case de coût minimal ;
    4. on retire la ligne (provision épuisée) et/ou la colonne (commande satisfaite).
    Seules les lignes / colonnes dont un des deux minima a été retiré sont
    recalculées (sinon O(n^3) : trop long pour n = 10 000).
    """
    verifier_equilibre(provisions, commandes)
    a = np.asarray(couts)
    n, m = a.shape
    p = np.array(provisions, dtype=np.int64)  # copies
    c = np.array(commandes, dtype=np.int64)
    b = np.zeros((n, m), dtype=np.int64)
    ligne_active = np.ones(n, dtype=bool)
    col_active = np.ones(m, dtype=bool)

    toutes_l, toutes_c = np.arange(n), np.arange(m)
    pl, minl, l1, l2 = deux_minima(a, toutes_l, toutes_c)    # lignes
    pc, minc, c1, c2 = deux_minima(a.T, toutes_c, toutes_l)  # colonnes

    if verbose:
        print("\n--- Algorithme Balas-Hammer ---")
    etape = 0
    while ligne_active.any() and col_active.any():
        etape += 1
        # ---- 1-2. pénalité maximale parmi les lignes et colonnes actives
        max_l = pl[ligne_active].max()
        max_c = pc[col_active].max()
        pmax = max(max_l, max_c)
        cand_l = np.flatnonzero(ligne_active & (pl == pmax))
        cand_c = np.flatnonzero(col_active & (pc == pmax))
        # case de coût minimal de chaque candidat
        ci = np.concatenate([cand_l, c1[cand_c]])
        cj = np.concatenate([l1[cand_l], cand_c])
        # égalité : plus petit coût, puis plus grande quantité transportable
        k = np.lexsort((-np.minimum(p[ci], c[cj]), a[ci, cj]))[0]
        i, j = int(ci[k]), int(cj[k])

        if verbose:
            candidats = [f"P{x + 1}" for x in cand_l] + [f"C{x + 1}" for x in cand_c]
            print(f"\nÉtape {etape}")
            afficher_penalites(a, pl, pc, ligne_active, col_active)
            if pmax >= 0:
                print(f"  Pénalité maximale = {pmax} : {', '.join(candidats)}")
                if len(candidats) > 1:
                    print(f"  Égalité -> on choisit {candidats[k]}"
                          " (coût minimal le plus petit, puis quantité maximale)")
            else:
                print("  Plus de pénalité définie : dernière case restante")

        # ---- 3. remplissage maximal de la case de coût minimal
        q = int(min(p[i], c[j]))
        b[i, j] += q
        p[i] -= q
        c[j] -= q
        if verbose:
            print(f"  Arête remplie : {arete(i, j)}, coût {a[i, j]}, quantité {q}")

        # ---- 4. retrait des lignes / colonnes saturées
        retire_l = p[i] == 0
        retire_c = c[j] == 0
        if retire_l:
            ligne_active[i] = False
        if retire_c:
            col_active[j] = False
        lignes, colonnes = np.flatnonzero(ligne_active), np.flatnonzero(col_active)

        if retire_c:  # les lignes qui avaient j parmi leurs deux minima
            sales = lignes[(l1[lignes] == j) | (l2[lignes] == j)]
            pl[sales], minl[sales], l1[sales], l2[sales] = deux_minima(a, sales, colonnes)
        if retire_l:  # les colonnes qui avaient i parmi leurs deux minima
            sales = colonnes[(c1[colonnes] == i) | (c2[colonnes] == i)]
            pc[sales], minc[sales], c1[sales], c2[sales] = deux_minima(a.T, sales, lignes)

    if verbose:
        afficher_resultat("Balas-Hammer", a, b, provisions, commandes)
    return b


# Exemple de l'énoncé (figure 1.1) + vérifications
if __name__ == "__main__":
    A = [[30, 20, 20], [10, 50, 20], [50, 40, 30], [30, 20, 30]]
    P, C = [450, 250, 250, 450], [500, 600, 300]

    no = nord_ouest(A, P, C, verbose=True)
    assert no.tolist() == [[450, 0, 0], [50, 200, 0], [0, 250, 0], [0, 150, 300]]
    bh = balas_hammer(A, P, C, verbose=True)

    # Contraintes respectées sur des problèmes aléatoires
    rng = np.random.default_rng(0)
    for n in (1, 2, 5, 30, 200):
        a = rng.integers(1, 101, size=(n, n), dtype=np.uint8)
        t = rng.integers(1, 101, size=(n, n))
        p, c = t.sum(axis=1), t.sum(axis=0)
        for f in (nord_ouest, balas_hammer):
            b = f(a, p, c)
            assert (b >= 0).all()
            assert np.array_equal(b.sum(axis=1), p) and np.array_equal(b.sum(axis=0), c)
            assert np.count_nonzero(b) <= 2 * n - 1
    print("\nTests OK")
