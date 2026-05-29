"""IA ennemie simple : avancer vers l'ennemi le plus proche et attaquer."""

from . import combat


def _attack_tiles(unit, target, reachable):
    """Cases atteignables d'ou `unit` peut frapper `target`."""
    w = unit.weapon
    if not w:
        return []
    lo, hi = w["rng"]
    tiles = []
    for (r, c) in reachable:
        dist = abs(r - target.row) + abs(c - target.col)
        if lo <= dist <= hi:
            tiles.append((r, c))
    return tiles


def take_enemy_turn(enemy, all_units, grid):
    """Joue le tour d'une unite ennemie. Retourne les logs produits."""
    logs = []
    players = [u for u in all_units if u.team == "player" and u.alive]
    if not players or enemy.weapon is None:
        return logs

    reachable = grid.reachable(enemy, all_units)

    # Cherche une cible attaquable ce tour-ci (priorite a un kill, sinon degats max).
    best = None  # (cible, case_de_tir, score)
    for target in players:
        tiles = _attack_tiles(enemy, target, reachable)
        if not tiles:
            continue
        # Case la plus proche de la position actuelle de l'ennemi.
        tile = min(tiles, key=lambda t: abs(t[0] - enemy.row) + abs(t[1] - enemy.col))
        # La prevision ne depend pas de la case de l'attaquant, seulement de la cible.
        fc = combat.forecast(enemy, target, grid)
        score = fc["dmg"] * (3 if fc["dmg"] >= target.hp else 1)
        if best is None or score > best[2]:
            best = (target, tile, score)

    if best:
        target, tile, _ = best
        enemy.row, enemy.col = tile
        log, xp = combat.resolve_combat(enemy, target, grid)
        logs.extend(log)
        logs.extend(xp)
        return logs

    # Sinon, avance vers le joueur le plus proche.
    nearest = min(players, key=lambda p: grid.manhattan((enemy.row, enemy.col), (p.row, p.col)))
    if reachable:
        dest = min(reachable, key=lambda t: grid.manhattan(t, (nearest.row, nearest.col)))
        if dest != (enemy.row, enemy.col):
            enemy.row, enemy.col = dest
            logs.append(f"{enemy.name} avance.")
    return logs
