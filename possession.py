"""
possession.py — Classe Possession
Une possession = une équipe qui tient la balle.
"""

class Possession:

    def __init__(self, equipe):
        self._equipe  = equipe
        self._actions = []

    @property
    def equipe(self):
        return self._equipe

    def ajouter_action(self, action):
        if not action.est_valide():
            raise ValueError("Action invalide (2 à 5 passes requises).")
        self._actions.append(action)

    def vaep_total(self):
        return round(sum(a.calculer_vaep() for a in self._actions), 4)

    def xg_total(self):
        return round(sum(a.calculer_xg() for a in self._actions), 4)

    def __repr__(self):
        return f"Possession({self._equipe}, {len(self._actions)} actions, VAEP={self.vaep_total()})"
