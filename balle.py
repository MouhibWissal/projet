"""
balle.py — Classe Balle
"""

class Balle:
    def __init__(self):
        self._x = 0.0
        self._y = 0.0

    @property
    def x(self):
        return self._x

    @property
    def y(self):
        return self._y

    def deplacer(self, x, y):
        self._x = x
        self._y = y

    def __repr__(self):
        return f"Balle(x={self._x:.1f}, y={self._y:.1f})"
