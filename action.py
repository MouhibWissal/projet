"""
action.py — Classe Action
Une action = succession de 2 à 5 passes d'une même équipe.
Calcule : XG, DXG, XT, DXT, VAEP
"""
import math


class Action:

    def __init__(self, equipe):
        self._equipe = equipe
        self._passes = []   # liste de (x1,y1,x2,y2)

    @property
    def equipe(self):
        return self._equipe

    @property
    def nb_passes(self):
        return len(self._passes)

    def ajouter_passe(self, x1, y1, x2, y2):
        if len(self._passes) >= 5:
            raise ValueError("Maximum 5 passes par action.")
        self._passes.append((x1, y1, x2, y2))

    def est_valide(self):
        return 2 <= len(self._passes) <= 5

    # ── positions ────────────────────────────────────────
    def _pos_initiale(self):
        return self._passes[0][0], self._passes[0][1]

    def _pos_finale(self):
        return self._passes[-1][2], self._passes[-1][3]

    # ── méthodes VAEP ────────────────────────────────────

    def calculer_xg(self):
        """Probabilité de marquer depuis la position finale."""
        xf, yf = self._pos_finale()
        dist = math.sqrt((100 - xf)**2 + (40 - yf)**2)
        return round(1 / (1 + math.exp(0.1 * dist - 1.5)), 4)

    def calculer_dxg(self):
        """Probabilité d'encaisser si on perd la balle ici."""
        xf, yf = self._pos_finale()
        dist = math.sqrt(xf**2 + (40 - yf)**2)
        return round(1 / (1 + math.exp(0.1 * dist - 2.0)), 4)

    def calculer_xt(self):
        """Menace créée par la progression vers le but adverse."""
        xi, _ = self._pos_initiale()
        xf, _ = self._pos_finale()
        gain  = (xf - xi) / 100.0
        return round(max(0.0, gain) * self.calculer_xg(), 4)

    def calculer_dxt(self):
        """Recul vers son propre but (danger défensif)."""
        xi, _ = self._pos_initiale()
        xf, _ = self._pos_finale()
        recul = (xi - xf) / 100.0
        return round(max(0.0, recul) * self.calculer_dxg(), 4)

    def calculer_proba_marquer(self, k):
        """P(marquer d'ici k actions) — loi géométrique."""
        return round(1 - (1 - self.calculer_xg()) ** k, 4)

    def calculer_proba_encaisser(self, k):
        """P(encaisser d'ici k actions) — loi géométrique."""
        return round(1 - (1 - self.calculer_dxg()) ** k, 4)

    def calculer_vaep(self, k=None):
        """VAEP = P(marquer) - P(encaisser)"""
        if k is None:
            k = self.nb_passes
        k = max(1, min(k, 5))
        return round(self.calculer_proba_marquer(k) - self.calculer_proba_encaisser(k), 4)

    def __repr__(self):
        return f"Action({self._equipe}, {self.nb_passes} passes, VAEP={self.calculer_vaep()})"
