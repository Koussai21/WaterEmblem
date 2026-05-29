"""La grille de jeu : terrains, occupation et recherche de chemin."""

from collections import deque

# Types de terrain : (symbole, cout de deplacement, bonus d'esquive, bonus de def, passable)
TERRAIN = {
    "plaine": {"symbol": ".", "cost": 1, "avoid": 0,  "def": 0, "passable": True},
    "foret":  {"symbol": "f", "cost": 2, "avoid": 20, "def": 1, "passable": True},
    "colline": {"symbol": "n", "cost": 2, "avoid": 10, "def": 2, "passable": True},
    "mur":    {"symbol": "#", "cost": 99, "avoid": 0, "def": 0, "passable": False},
}


class Grid:
    def __init__(self, layout):
        """layout : liste de chaines de symboles de terrain."""
        self._symbol_to_terrain = {v["symbol"]: k for k, v in TERRAIN.items()}
        self.tiles = []
        for line in layout:
            row = [self._symbol_to_terrain.get(ch, "plaine") for ch in line]
            self.tiles.append(row)
        self.height = len(self.tiles)
        self.width = len(self.tiles[0]) if self.tiles else 0

    def in_bounds(self, r, c):
        return 0 <= r < self.height and 0 <= c < self.width

    def terrain(self, r, c):
        return TERRAIN[self.tiles[r][c]]

    def passable(self, r, c):
        return self.in_bounds(r, c) and self.terrain(r, c)["passable"]

    @staticmethod
    def manhattan(a, b):
        return abs(a[0] - b[0]) + abs(a[1] - b[1])

    def reachable(self, unit, units):
        """Cases atteignables par `unit` selon son deplacement.

        On ne peut pas traverser une unite ennemie ni s'arreter sur une case
        occupee (sauf celle de l'unite elle-meme).
        """
        occupied = {(u.row, u.col): u for u in units if u.alive and u is not unit}
        start = (unit.row, unit.col)
        # Cout cumule pour atteindre chaque case.
        best = {start: 0}
        frontier = deque([start])
        while frontier:
            r, c = frontier.popleft()
            cost = best[(r, c)]
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nr, nc = r + dr, c + dc
                if not self.passable(nr, nc):
                    continue
                blocker = occupied.get((nr, nc))
                # On ne traverse pas un ennemi.
                if blocker and blocker.team != unit.team:
                    continue
                step = self.terrain(nr, nc)["cost"]
                ncost = cost + step
                if ncost <= unit.move and ncost < best.get((nr, nc), 1e9):
                    best[(nr, nc)] = ncost
                    frontier.append((nr, nc))
        # On ne peut pas finir son mouvement sur une case occupee par un allie.
        result = {pos for pos in best if pos not in occupied}
        result.add(start)
        return result
