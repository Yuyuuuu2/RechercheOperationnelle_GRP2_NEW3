from collections import deque


# 1. Construction du graphe biparti

def construire_graphe(base, n, m):
    graphe = {}

    for i in range(n):
        graphe[f"P{i+1}"] = []

    for j in range(m):
        graphe[f"C{j+1}"] = []

    for i, j in sorted(base):
        fournisseur = f"P{i+1}"
        client = f"C{j+1}"

        graphe[fournisseur].append(client)
        graphe[client].append(fournisseur)

    return graphe


# 2. Parcours en largeur (BFS)

def bfs(graphe, sommet_depart):
    visites = {sommet_depart}
    parents = {sommet_depart: None}
    file = deque([sommet_depart])
    ordre = []

    while file:
        sommet = file.popleft()
        ordre.append(sommet)

        for voisin in graphe[sommet]:
            if voisin not in visites:
                visites.add(voisin)
                parents[voisin] = sommet
                file.append(voisin)

    return ordre, parents


# 3. Reconstruction d'un cycle

def reconstruire_cycle(u, v, parents):
    chemin_u = []
    sommet = u

    while sommet is not None:
        chemin_u.append(sommet)
        sommet = parents[sommet]

    ancetres = set(chemin_u)
    chemin_v = []
    sommet = v

    while sommet not in ancetres:
        chemin_v.append(sommet)
        sommet = parents[sommet]

    ancetre_commun = sommet

    cycle = (
        chemin_u[:chemin_u.index(ancetre_commun) + 1]
        + chemin_v[::-1]
        + [u]
    )

    return cycle


# 4. Conversion d'un cycle en arêtes (i, j)

def cycle_vers_aretes(cycle):
    aretes = []

    for k in range(len(cycle) - 1):
        u = cycle[k]
        v = cycle[k + 1]

        if u.startswith("P"):
            i = int(u[1:]) - 1
            j = int(v[1:]) - 1
        else:
            i = int(v[1:]) - 1
            j = int(u[1:]) - 1

        aretes.append((i, j))

    return aretes


# 5. Détection d'un cycle avec BFS

def detecter_cycle(base, n, m, verbose=True):
    graphe = construire_graphe(base, n, m)
    visites = set()

    for depart in graphe:

        if depart in visites:
            continue

        file = deque([depart])
        visites.add(depart)
        parents = {depart: None}

        while file:
            sommet = file.popleft()

            for voisin in graphe[sommet]:

                if voisin not in visites:
                    visites.add(voisin)
                    parents[voisin] = sommet
                    file.append(voisin)

                elif voisin != parents[sommet]:

                    cycle = reconstruire_cycle(
                        sommet, voisin, parents
                    )

                    if verbose:
                        print("Le graphe est cyclique.")
                        print("Cycle détecté :")
                        print(" -> ".join(cycle))

                    return cycle_vers_aretes(cycle)

    if verbose:
        print("Le graphe est acyclique.")

    return None


# 6. Recherche des composantes connexes

def composantes_connexes(base, n, m, verbose=True):
    graphe = construire_graphe(base, n, m)
    visites = set()
    composantes = []

    for sommet in graphe:

        if sommet not in visites:
            ordre, parents = bfs(graphe, sommet)

            composantes.append(ordre)
            visites.update(ordre)

    if verbose:
        print("Nombre de composantes connexes :",
              len(composantes))

        for i, composante in enumerate(composantes):
            print(
                f"Composante {i+1} :",
                ", ".join(composante)
            )

    return composantes


# 7. Test de connexité

def est_connexe(base, n, m, verbose=True):
    composantes = composantes_connexes(
        base, n, m, verbose=False
    )

    connexe = len(composantes) == 1

    if verbose:

        if connexe:
            print("Le graphe est connexe.")

        else:
            print("Le graphe n'est pas connexe.")
            print("Nombre de composantes :",
                  len(composantes))

            for i, composante in enumerate(composantes):
                print(
                    f"Composante {i+1} :",
                    ", ".join(composante)
                )

    return connexe


# 8. Correction de la non-connexité

def rendre_connexe(A, base, verbose=True):
    n = len(A)
    m = len(A[0])

    # Copier la base pour conserver la base originale
    base = set(base)

    # Le graphe doit être acyclique avant cette étape
    if detecter_cycle(base, n, m, verbose=False) is not None:
        raise ValueError(
            "Le graphe doit être acyclique."
        )

    composantes = composantes_connexes(
        base, n, m, verbose=False
    )

    if len(composantes) == 1:
        if verbose:
            print("Le graphe est déjà connexe.")

        return base

    # Identifier la composante de chaque sommet
    groupes = {}
    appartenance = {}

    for k, composante in enumerate(composantes):
        groupes[k] = set(composante)

        for sommet in composante:
            appartenance[sommet] = k

    # Rechercher les arêtes reliant
    # des composantes différentes
    candidates = []

    for i in range(n):
        for j in range(m):

            fournisseur = f"P{i+1}"
            client = f"C{j+1}"

            if appartenance[fournisseur] != appartenance[client]:
                candidates.append((A[i][j], i, j))

    # Trier les arêtes par coût croissant
    candidates.sort()

    for cout, i, j in candidates:

        fournisseur = f"P{i+1}"
        client = f"C{j+1}"

        groupe_p = appartenance[fournisseur]
        groupe_c = appartenance[client]

        # Éviter la création d'un cycle
        if groupe_p == groupe_c:
            continue

        # Ajouter une arête de base de quantité nulle
        base.add((i, j))

        if verbose:
            print(
                f"Ajout de l'arête ({fournisseur}, {client})"
                f" | Coût : {cout} | Quantité : 0"
            )

        # Fusionner les deux composantes
        if len(groupes[groupe_p]) < len(groupes[groupe_c]):
            groupe_p, groupe_c = groupe_c, groupe_p

        for sommet in groupes[groupe_c]:
            appartenance[sommet] = groupe_p

        groupes[groupe_p].update(groupes[groupe_c])
        del groupes[groupe_c]

        # Arrêter lorsque le graphe est connexe
        if len(groupes) == 1:
            break

    if verbose:
        print("Le graphe est maintenant connexe et acyclique.")

    return base




