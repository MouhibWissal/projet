"""
joueur.py — Classe Joueur
"""

class Joueur:
    def __init__(self, nom, equipe, poste):
        self._nom   = nom
        self._equipe = equipe
        self._poste  = poste
        self._passes = 0
        self._buts   = 0

    @property
    def nom(self):
        return self._nom

    @property
    def equipe(self):
        return self._equipe

    @property
    def poste(self):
        return self._poste

    def faire_passe(self):
        self._passes += 1

    def marquer(self):
        self._buts += 1

    def __repr__(self):
        return f"Joueur({self._nom}, {self._equipe}, passes={self._passes}, buts={self._buts})"
