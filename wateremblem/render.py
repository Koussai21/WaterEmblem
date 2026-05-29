"""Affichage du champ de bataille dans le terminal (avec couleurs ANSI)."""

from .grid import TERRAIN

# Couleurs ANSI
RESET = "\033[0m"
BLUE = "\033[94m"
RED = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
DIM = "\033[90m"
BOLD = "\033[1m"


def label_for(unit, players, enemies):
    """Etiquette courte d'une unite : 1-9 pour le joueur, a-z pour l'ennemi."""
    if unit.team == "player":
        return str(players.index(unit) + 1)
    return chr(ord("a") + enemies.index(unit))


def render(grid, units, highlight=None, reach=None, message=""):
    """Dessine la carte, la legende et un eventuel message.

    highlight : (row, col) du curseur/unite selectionnee
    reach     : ensemble de cases a mettre en evidence (deplacement possible)
    """
    players = [u for u in units if u.team == "player" and u.alive]
    enemies = [u for u in units if u.team == "enemy" and u.alive]
    pos = {(u.row, u.col): u for u in units if u.alive}
    reach = reach or set()

    lines = []
    # En-tete avec numeros de colonnes.
    header = "    " + "".join(f"{c:>3}" for c in range(grid.width))
    lines.append(BOLD + header + RESET)

    for r in range(grid.height):
        cells = []
        for c in range(grid.width):
            unit = pos.get((r, c))
            if unit:
                lbl = label_for(unit, players, enemies)
                color = BLUE if unit.team == "player" else RED
                cell = f"{color}{BOLD}{lbl:>2}{RESET}"
            else:
                t = grid.terrain(r, c)
                sym = t["symbol"]
                if (r, c) in reach:
                    cell = f"{GREEN}{sym:>2}{RESET}"
                elif sym == "#":
                    cell = f"{DIM}{sym:>2}{RESET}"
                else:
                    cell = f"{DIM}{sym:>2}{RESET}"
            # Marque la case mise en evidence.
            prefix = ">" if highlight == (r, c) else " "
            cells.append(prefix + cell)
        lines.append(f"{r:>3} " + "".join(cells))

    lines.append("")
    lines.append(f"{BLUE}{BOLD}Vos unites :{RESET}")
    for u in players:
        lbl = label_for(u, players, enemies)
        flag = "" if not u.has_acted else f" {DIM}(a agi){RESET}"
        lines.append(f"  {BLUE}{lbl}{RESET} {u.status_line()}{flag}")

    lines.append(f"{RED}{BOLD}Ennemis :{RESET}")
    for u in enemies:
        lbl = label_for(u, players, enemies)
        lines.append(f"  {RED}{lbl}{RESET} {u.status_line()}")

    if message:
        lines.append("")
        lines.append(YELLOW + message + RESET)

    print("\n".join(lines))


def legend():
    parts = ["Terrains :"]
    for name, t in TERRAIN.items():
        parts.append(f"{t['symbol']}={name}")
    return DIM + "  ".join(parts) + RESET
