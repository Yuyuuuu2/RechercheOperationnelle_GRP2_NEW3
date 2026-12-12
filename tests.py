"""Tests automatiques des problèmes : contraintes et cohérence NO / BH."""
import sys

import numpy as np

from main import lister_problemes, lire_probleme, resoudre, METHODES
from marche_pied import cout_total


def contraintes_ok(b, provisions, commandes):
    return bool((b >= 0).all()
                and np.array_equal(b.sum(axis=1), provisions)
                and np.array_equal(b.sum(axis=0), commandes))


def cout_reference(couts, provisions, commandes):
    """Optimum de référence via scipy (si disponible), sinon None."""
    try:
        from scipy.optimize import linprog
    except ImportError:
        return None
    n, m = couts.shape
    a_eq = np.zeros((n + m, n * m))
    for i in range(n):
        a_eq[i, i * m:(i + 1) * m] = 1
    for j in range(m):
        a_eq[n + j, j::m] = 1
    res = linprog(couts.ravel(), A_eq=a_eq,
                  b_eq=np.concatenate([provisions, commandes]),
                  bounds=(0, None), method="highs")
    return round(res.fun) if res.success else None


def tester(fichiers=None):
    fichiers = fichiers or lister_problemes()
    erreurs = 0
    print(f"{'Problème':<14}{'Init':<6}{'Coût init':>12}{'Coût opt':>12}"
          f"{'Réf.':>10}  Statut")
    for f in fichiers:
        couts, p, c = lire_probleme(f)
        optima = {}
        for methode in METHODES:
            problemes = []
            try:
                b0, b = resoudre(couts, p, c, methode, verbose=False)
                init, opt = cout_total(couts, b0), cout_total(couts, b)
                if not contraintes_ok(b0, p, c):
                    problemes.append("init invalide")
                if not contraintes_ok(b, p, c):
                    problemes.append("optimum invalide")
                if opt > init:
                    problemes.append("coût augmenté")
                optima[methode] = opt
            except Exception as e:  # on continue sur les autres problèmes
                init = opt = None
                problemes.append(f"exception : {e!r}")
            ref = cout_reference(couts, p, c) if methode == "NO" else None
            if ref is not None and opt is not None and opt != ref:
                problemes.append(f"différent de la référence ({ref})")
            statut = "OK" if not problemes else "ERREUR : " + " ; ".join(problemes)
            erreurs += bool(problemes)
            print(f"{f.stem:<14}{methode:<6}{str(init):>12}{str(opt):>12}"
                  f"{str(ref or ''):>10}  {statut}")
        if len(set(optima.values())) > 1:
            erreurs += 1
            print(f"{f.stem:<14}ERREUR : optima différents NO / BH {optima}")
    print(f"\n{len(fichiers)} problèmes testés, "
          + ("aucune erreur." if not erreurs else f"{erreurs} erreur(s)."))
    return erreurs


if __name__ == "__main__":
    sys.exit(1 if tester() else 0)
