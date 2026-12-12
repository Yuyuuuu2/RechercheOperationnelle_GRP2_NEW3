<div align="center">

# 🚚 Transportation Optimization Solver

**Projet de recherche opérationnelle — EFREI Paris**  
Semestre 5 · 2026–2027 · NEW3 — Groupe 2

![Python](https://img.shields.io/badge/Python-3.x-3776AB?style=flat-square&logo=python&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-Calcul%20matriciel-013243?style=flat-square&logo=numpy&logoColor=white)
![Tests](https://img.shields.io/badge/Tests-24%2F24-2EA44F?style=flat-square)

[Présentation](#présentation) · [Utilisation](#utilisation) · [Fonctions](#détail-des-fonctions) · [Complexité](#étude-de-complexité)

</div>

## Présentation

Ce projet résout des problèmes de transport équilibrés. L'objectif est de déterminer les quantités à transporter entre plusieurs fournisseurs et plusieurs clients afin de minimiser le coût total, tout en respectant les provisions et les commandes.

Le programme construit une proposition initiale avec **Nord-Ouest** ou **Balas-Hammer**, utilise le **parcours en largeur (BFS)** pour analyser le graphe de transport, puis améliore la proposition avec la **méthode du marche-pied avec potentiels**.

Il permet également de tester les 24 problèmes de l'énoncé, de générer les traces d'exécution et d'étudier les temps de calcul des deux méthodes.

### Modèle du problème

| Notation | Signification |
|---|---|
| `n`, `m` | Nombre de fournisseurs et de clients |
| `A` | Matrice des coûts unitaires |
| `B` | Matrice des quantités transportées |
| `P`, `C` | Provisions des fournisseurs et commandes des clients |
| `base` | Ensemble des arêtes de base, y compris les arêtes de quantité nulle |

Le coût à minimiser est :

$$
Z = \sum_{i=1}^{n}\sum_{j=1}^{m} a_{ij}b_{ij}
$$

Chaque ligne de `B` doit totaliser la provision du fournisseur et chaque colonne doit totaliser la commande du client. Toutes les quantités doivent être positives ou nulles. Le problème est équilibré lorsque la somme des provisions est égale à la somme des commandes.

## Utilisation

### Prérequis

Python 3 et les bibliothèques **NumPy** et **Matplotlib** doivent être disponibles dans l'interpréteur Python du projet. SciPy est facultatif : il sert uniquement à vérifier les résultats dans les tests.

Ouvrir le dossier du projet dans PyCharm et vérifier que le dossier `problemes/` contient les 24 fichiers texte. Les scripts exécutables se lancent par clic droit sur le fichier, puis **Run**.

### Exemple : résolution du problème 1

1. Exécuter `main.py` depuis PyCharm.
2. Sélectionner le problème `1` dans la console.
3. Choisir `1` pour Nord-Ouest, `2` pour Balas-Hammer ou `3` pour exécuter les deux méthodes.
4. Lire les étapes de l'initialisation, les opérations sur le graphe, les potentiels, les coûts marginaux et la proposition optimale.
5. Répondre `o` pour traiter un autre problème ou `n` pour quitter.

Le fichier `problemes/probleme1.txt` représente le tableau suivant :

| Coûts unitaires | C1 | C2 | Provisions |
|---|---:|---:|---:|
| P1 | 30 | 20 | 100 |
| P2 | 10 | 50 | 100 |
| **Commandes** | **100** | **100** | **200** |

Nord-Ouest transporte initialement 100 unités de P1 vers C1 et 100 unités de P2 vers C2. Le coût est de 8 000. Le marche-pied trouve une proposition moins coûteuse : 100 unités de P1 vers C2 et 100 unités de P2 vers C1, pour un coût de 3 000.

| Méthode | Coût initial | Coût optimal |
|---|---:|---:|
| Nord-Ouest | 8 000 | 3 000 |
| Balas-Hammer | 3 000 | 3 000 |

Les deux méthodes conduisent au même optimum. Dans cet exemple, Balas-Hammer fournit déjà une proposition optimale, tandis que Nord-Ouest nécessite une amélioration.

### Autres scripts à exécuter

| Fichier | Utilisation depuis PyCharm |
|---|---|
| `tests.py` | Vérifier les contraintes et les résultats des deux méthodes sur les 24 problèmes. |
| `generer_traces.py` | Enregistrer les 48 résolutions détaillées dans `traces/`. |
| `complexite.py` | Lancer ou reprendre l'étude expérimentale. Attention : les grandes tailles peuvent être très coûteuses. |
| `graphiques.py` | Générer les graphiques à partir des mesures enregistrées, sans refaire les expériences. |
| `utilitaires.py` | Lire et afficher les matrices des 24 problèmes. |

Les autres modules fournissent les fonctions utilisées par le programme principal ; il n'est pas nécessaire de les exécuter séparément.

## Fonctionnement général

```mermaid
flowchart TD
    A[Lecture du problème] --> B{Choix de la méthode}
    B --> C[Nord-Ouest]
    B --> D[Balas-Hammer]
    C --> E[Proposition initiale]
    D --> E
    E --> F[Détection des cycles et correction de la connexité]
    F --> G[Calcul des potentiels et coûts marginaux]
    G --> H{Coût marginal négatif ?}
    H -- Oui --> I[Ajout d'une arête et ajustement sur le cycle]
    I --> F
    H -- Non --> J[Proposition optimale et coût minimal]
```

## Détail des fonctions

Les fonctions sont regroupées par fichier. Le paramètre `verbose` permet, lorsqu'il est disponible, d'afficher les étapes du calcul (`True`) ou de les masquer (`False`), notamment pendant les mesures de complexité.

### 1. `utilitaires.py` — Lecture et affichage

Ce module contient les fonctions générales de manipulation des problèmes de transport.

| Fonction | Rôle |
|---|---|
| `verifier_equilibre(provisions, commandes)` | Compare les quantités totales disponibles et demandées. Signale une erreur si elles sont différentes. |
| `lire_probleme(numero)` | Lit un fichier à partir de son numéro ou de son chemin, vérifie son format, ses dimensions et les quantités, puis renvoie `A`, `P` et `C` sous forme de tableaux NumPy. |
| `cout_total(couts, b)` | Vérifie les dimensions des matrices et calcule le coût total à partir des cases dont la quantité est non nulle. |
| `afficher_table(titre, cellules, droite=None, bas=None)` | Affiche une matrice avec des colonnes alignées et, si nécessaire, les provisions et commandes. |

### 2. `initialisation.py` — Propositions initiales

Nord-Ouest remplit les cases en partant du coin supérieur gauche, sans tenir compte des coûts. Balas-Hammer utilise les écarts entre les deux coûts les plus faibles des lignes et colonnes actives pour orienter le choix des transports.

| Fonction | Rôle |
|---|---|
| `verifier_equilibre(provisions, commandes)` | Vérifie l'égalité entre les provisions et les commandes avant l'initialisation. |
| `afficher_resultat(nom, couts, b, provisions, commandes)` | Affiche la proposition initiale et son coût total. |
| `nord_ouest(couts, provisions, commandes, verbose=False)` | Remplit successivement les cases à partir du coin supérieur gauche, en affectant le minimum entre la provision et la commande restantes. Renvoie la matrice initiale `B`. |
| `deux_minima(a, lignes, colonnes)` | Recherche les deux coûts minimaux des lignes actives, leurs indices et les pénalités. Utilisée aussi sur la matrice transposée pour les colonnes. Une pénalité vaut `-1` lorsqu'elle n'est pas définie. |
| `afficher_penalites(a, pl, pc, ligne_active, col_active)` | Affiche les coûts encore disponibles et les pénalités des lignes et colonnes. |
| `balas_hammer(couts, provisions, commandes, verbose=False)` | Sélectionne une ligne ou colonne de pénalité maximale, remplit sa case de coût minimal et retire les lignes ou colonnes satisfaites. Recalcule les minima concernés et renvoie la proposition initiale `B`. |

En cas d'égalité entre les pénalités maximales, Balas-Hammer privilégie le coût minimal, puis la quantité transportable maximale. Les calculs NumPy sont organisés par blocs pour limiter la mémoire temporaire.

### 3. `graphe_BFS.py` — Graphes et parcours en largeur

Les fournisseurs `P1`, `P2`, etc. et les clients `C1`, `C2`, etc. constituent les sommets d'un graphe biparti. Les cases de base correspondent aux arêtes. Une base valide pour le marche-pied doit former un arbre connexe et acyclique contenant `n + m - 1` arêtes.

| Fonction | Rôle |
|---|---|
| `construire_graphe(base, n, m)` | Construit les listes d'adjacence du graphe non orienté, y compris les sommets isolés. |
| `bfs(graphe, sommet_depart)` | Parcourt les sommets accessibles à l'aide d'une file FIFO. Renvoie l'ordre de visite et le dictionnaire des parents. |
| `reconstruire_cycle(u, v, parents)` | Remonte les chemins des deux sommets jusqu'à leur ancêtre commun pour reconstruire un cycle fermé. |
| `cycle_vers_aretes(cycle)` | Convertit le cycle de sommets en une liste ordonnée de couples d'indices `(i, j)` de la matrice. |
| `detecter_cycle(base, n, m, verbose=True)` | Parcourt le graphe par BFS pour trouver une arête vers un sommet déjà visité autre que le parent. Renvoie les arêtes du cycle détecté ou `None`. |
| `composantes_connexes(base, n, m, verbose=True)` | Lance un BFS depuis chaque sommet non encore visité et renvoie la liste des composantes connexes. |
| `est_connexe(base, n, m, verbose=True)` | Renvoie `True` si le graphe possède une seule composante connexe, sinon `False`. |
| `rendre_connexe(A, base, verbose=True)` | Vérifie que le graphe est acyclique, puis relie ses composantes en ajoutant des arêtes de base de quantité nulle, par coût croissant et sans créer de cycle. Renvoie la base complétée. |

### 4. `marche_pied.py` — Optimisation du transport

Le marche-pied transforme la proposition initiale en une solution optimale. Il calcule les potentiels des sommets, recherche une arête améliorante et ajuste les quantités sur le cycle créé.

| Fonction | Rôle |
|---|---|
| `arete(i, j)` | Convertit les indices internes d'une case en un nom d'arête lisible, par exemple `(P1, C2)`. |
| `afficher_table(titre, cellules, droite=None, bas=None)` | Affiche les tableaux de coûts, de quantités ou de coûts marginaux dans la console. |
| `afficher_proposition(b, base, p, c)` | Affiche la proposition de transport. Les cases hors base sont notées `.` et les cases de base nulles sont affichées avec `0`. |
| `cout_total(couts, b)` | Calcule le coût total des quantités transportées à partir des cases non nulles. |
| `maximiser(b, base, cases, verbose)` | Calcule la quantité maximale `delta` à transférer sur le cycle en alternant les signes `+` et `-`. Modifie la matrice et supprime les arêtes sortantes. Renvoie `delta`. |
| `rendre_arbre(a, b, base, p, c, verbose)` | Détecte et supprime successivement les cycles sans augmenter le coût, puis complète la base si elle n'est pas connexe. Renvoie la base corrigée. |
| `potentiels(a, base)` | Fixe le potentiel de P1 à zéro et calcule les potentiels des fournisseurs et clients par BFS. Renvoie les deux vecteurs de potentiels. |
| `arete_ameliorante(a, u, v, bland)` | Recherche le coût marginal le plus négatif ou, en mode Bland, la première case négative dans l'ordre des indices. Renvoie la case et son coût marginal, ou `None` comme case si aucune amélioration n'est possible. |
| `marche_pied(couts, provisions, commandes, proposition, verbose=False)` | Vérifie les contraintes initiales, construit la base et répète les corrections du graphe, les calculs des potentiels et les ajustements sur les cycles jusqu'à l'optimalité. Renvoie la matrice de transport finale. |

**Convention de potentiels utilisée dans le code :**

$$
E(P_i)-E(C_j)=a_{ij} \quad \text{sur les arêtes de base}
$$

Le coût marginal d'une case est donc :

$$
r_{ij}=a_{ij}-E(P_i)+E(C_j)
$$

Lorsque tous les coûts marginaux sont positifs ou nuls, la proposition réalisable est optimale. Le code détecte également les pivots dégénérés (`delta = 0`) et utilise une stratégie inspirée de la règle de Bland après plus de `n + m` pivots dégénérés consécutifs pour limiter les risques de bouclage.

### 5. `main.py` — Programme principal

Ce fichier relie les différents algorithmes et propose un menu interactif dans la console.

| Fonction | Rôle |
|---|---|
| `_cle_naturelle(chemin)` | Construit une clé de tri numérique pour classer les problèmes dans l'ordre 1, 2, …, 24. |
| `lister_problemes(dossier=DOSSIER_PROBLEMES)` | Recherche et trie les fichiers `.txt` du dossier des problèmes. |
| `lire_probleme(chemin)` | Extrait les entiers d'un fichier et construit les matrices et vecteurs NumPy nécessaires à la résolution. |
| `resoudre(couts, provisions, commandes, methode, verbose=True)` | Exécute la méthode d'initialisation choisie (`NO` ou `BH`), puis le marche-pied. Renvoie les propositions initiale et optimale. |
| `choisir_probleme(fichiers)` | Affiche la liste des problèmes, vérifie la saisie et renvoie le fichier choisi ou `None` pour quitter. |
| `choisir_methode()` | Demande à l'utilisateur de sélectionner Nord-Ouest, Balas-Hammer ou les deux. |
| `main()` | Gère la boucle principale : choix du problème, lecture des données, résolution, affichage du coût optimal et possibilité de recommencer. |

> Certaines fonctions de lecture, d'affichage et de coût existent dans plusieurs modules. La version actuelle de `main.py` utilise sa propre fonction de lecture et les fonctions d'affichage et de coût de `marche_pied.py`.

### 6. `tests.py` — Vérification des résultats

| Fonction | Rôle |
|---|---|
| `contraintes_ok(b, provisions, commandes)` | Vérifie que les quantités sont non négatives et que les sommes des lignes et des colonnes respectent les contraintes. |
| `cout_reference(couts, provisions, commandes)` | Calcule un coût optimal de référence avec `scipy.optimize.linprog`, si SciPy est disponible et que le solveur réussit. Sinon, renvoie `None`. |
| `tester(fichiers=None)` | Exécute les deux méthodes pour chaque problème, vérifie les contraintes, la non-augmentation du coût, l'accord des coûts optimaux et la référence SciPy si disponible. Renvoie le nombre d'erreurs. |

La version des fichiers fournis a été vérifiée sur les 24 problèmes : **24 problèmes réussis, 48 résolutions sans erreur**, avec SciPy disponible pour la comparaison de référence.

### 7. `generer_traces.py` — Traces d'exécution

| Fonction | Rôle |
|---|---|
| `generer()` | Exécute les deux méthodes sur chaque fichier de problème en mode détaillé et redirige l'affichage de la console vers des fichiers texte dans `traces/`. |

Avec 24 problèmes, le script produit 48 traces. Dans le code fourni, elles sont nommées `trace_01_NO.txt`, `trace_01_BH.txt`, etc. Pour le rendu, l'énoncé demande des noms comme `3-2-trace1-no.txt` et `3-2-trace1-bh.txt` pour NEW3, équipe 2. Adapter le nom dans `generer()` si cette correction n'a pas encore été faite.

### 8. `complexite.py` — Mesures expérimentales

| Fonction | Rôle |
|---|---|
| `generer_probleme(n, rng)` | Génère une matrice de coûts aléatoires de taille `n × n` et des provisions et commandes équilibrées à partir d'une seconde matrice aléatoire. |
| `mesurer(fonction, *args)` | Exécute une fonction et renvoie son résultat ainsi que le temps CPU mesuré avec `process_time()`. |
| `mesurer_probleme(couts, provisions, commandes, no, bh, optimiser)` | Mesure les quatre étapes sur un même problème : initialisations NO et BH, puis marche-pied après chacune. Calcule aussi les deux temps totaux et leur rapport. |
| `lancer_etude(no, bh, optimiser, tailles=TAILLES, essais=100, graine=42, fichier="mesures.csv")` | Parcourt les tailles et essais demandés, génère les problèmes avec une graine reproductible, enregistre chaque résultat en CSV et ignore les essais déjà présents. |

### 9. `graphiques.py` — Analyse des mesures

| Fonction | Rôle |
|---|---|
| `tracer(fichier)` | Lit le CSV, calcule les maximums par taille, génère sept graphiques, enregistre les maximums dans `maxima.csv` et estime les exposants empiriques des six séries de temps lorsque les données le permettent. |

## Étude de complexité

Le protocole de l'énoncé prévoit **100 problèmes aléatoires pour chacune des sept tailles** : 10, 40, 100, 400, 1 000, 4 000 et 10 000. Les coûts et les valeurs de la matrice auxiliaire sont des entiers aléatoires entre 1 et 100.

| Mesure | Description |
|---|---|
| `theta_no`, `theta_bh` | Temps CPU des initialisations Nord-Ouest et Balas-Hammer. |
| `t_no`, `t_bh` | Temps CPU du marche-pied après chacune des initialisations. |
| `total_no`, `total_bh` | Temps total d'initialisation et d'optimisation pour chaque méthode. |
| `rapport` | Temps total NO divisé par le temps total BH. Une valeur supérieure à 1 indique que BH est plus rapide sur cet essai. |

Exécuter `complexite.py` pour enregistrer les mesures dans `resultats/mesures.csv`. Les essais déjà enregistrés sont conservés. Pour un essai rapide, ajouter le paramètre `--test` dans la configuration d'exécution PyCharm : seules trois instances de taille 10 sont alors calculées dans `resultats/test.csv`.

Exécuter ensuite `graphiques.py` (avec `--test` également si le fichier de test est utilisé). Chaque série est représentée par un nuage de points accompagné de la courbe des maximums observés. Les fichiers `theta_no.png`, `theta_bh.png`, `t_no.png`, `t_bh.png`, `total_no.png`, `total_bh.png`, `rapport.png` et `maxima.csv` sont enregistrés dans `graphiques/`.

Les maximums expérimentaux permettent d'estimer la croissance des temps de calcul, mais ne constituent pas une preuve mathématique du pire cas. Le protocole complet vise 700 problèmes et 1 400 résolutions ; son avancement réel doit être vérifié dans le CSV. Les mesures doivent provenir de la même machine et de la même version du code.

## Structure du projet

```text
RechercheOperationnelle_GRP2_NEW3/
├── utilitaires.py       # Lecture, validation et affichage
├── initialisation.py    # Nord-Ouest et Balas-Hammer
├── graphe_BFS.py        # Graphes, BFS, cycles et connexité
├── marche_pied.py       # Optimisation avec potentiels
├── main.py              # Menu principal
├── tests.py             # Tests de résolution
├── generer_traces.py    # Traces d'exécution
├── complexite.py        # Mesures CPU
├── graphiques.py        # Analyse et graphiques
├── problemes/           # 24 fichiers de l'énoncé
├── traces/              # Traces générées
├── resultats/           # Mesures CSV générées
├── graphiques/          # Graphiques et maxima générés
└── README.md
```

## Technologies utilisées

**Python** pour les algorithmes, **NumPy** pour les tableaux et calculs numériques, **Matplotlib** pour les graphiques de complexité et **SciPy** (facultatif) pour la comparaison des résultats à un solveur de référence. Le parcours BFS et la correction du graphe sont implémentés dans le projet.

---

<div align="center">

Projet académique réalisé dans le cadre du cours de recherche opérationnelle — EFREI Paris, 2026–2027.

</div>
