"""Boucle de jeu, gestion des entrees clavier et mise en place du niveau."""

import os

from . import ai, combat, render
from .data import WEAPONS
from .grid import Grid
from .unit import Unit


def clear():
    os.system("cls" if os.name == "nt" else "clear")


def build_level():
    """Cree la carte et les unites de la bataille."""
    layout = [
        "............",
        "..ff....nn..",
        "..ff..#.nn..",
        "......#.....",
        "..nn..#..ff.",
        "..nn.....ff.",
        "............",
    ]
    grid = Grid(layout)

    # --- Equipe du joueur ---
    players = []
    p = Unit("Lyra", "epeiste", "player", level=2).give("epee_fer", "tueuse")
    p.row, p.col = 6, 1
    players.append(p)

    p = Unit("Garron", "chevalier", "player", level=2).give("lance_fer", "javelot")
    p.row, p.col = 6, 2
    players.append(p)

    p = Unit("Selene", "mage", "player", level=2).give("feu", "foudre")
    p.row, p.col = 5, 1
    players.append(p)

    p = Unit("Tobin", "archer", "player", level=2).give("arc_fer", "arc_long")
    p.row, p.col = 5, 0
    players.append(p)

    p = Unit("Mira", "guerisseur", "player", level=2).give("soin", "retablir")
    p.row, p.col = 6, 0
    players.append(p)

    # --- Ennemis ---
    enemies = []
    specs = [
        ("Brute", "brigand", 2, 0, 6, "hache_fer"),
        ("Rok", "brigand", 2, 0, 9, "hache_main"),
        ("Vance", "mercenaire", 3, 1, 8, "epee_fer"),
        ("Drel", "archer_ennemi", 2, 0, 10, "arc_fer"),
        ("Gorm", "brigand", 3, 2, 11, "hache_fer"),
    ]
    for name, cls, lvl, r, c, weapon in specs:
        e = Unit(name, cls, "enemy", level=lvl).give(weapon)
        e.row, e.col = r, c
        enemies.append(e)

    return grid, players + enemies


class Game:
    def __init__(self):
        self.grid, self.units = build_level()
        self.turn = 1
        self.message = "Bienvenue dans WaterEmblem ! Eliminez tous les ennemis."

    # ------------------------------------------------------------------
    @property
    def players(self):
        return [u for u in self.units if u.team == "player" and u.alive]

    @property
    def enemies(self):
        return [u for u in self.units if u.team == "enemy" and u.alive]

    def occupied(self, exclude=None):
        return {(u.row, u.col): u for u in self.units if u.alive and u is not exclude}

    def unit_at(self, r, c):
        for u in self.units:
            if u.alive and u.row == r and u.col == c:
                return u
        return None

    # ------------------------------------------------------------------
    def show(self, highlight=None, reach=None, extra=""):
        clear()
        print(render.BOLD + f"=== WaterEmblem - Tour {self.turn} ===" + render.RESET)
        print(render.legend())
        print()
        render.render(self.grid, self.units, highlight=highlight,
                      reach=reach, message=self.message)
        if extra:
            print()
            print(extra)

    def flush_log(self, log_lines):
        if not log_lines:
            return
        print()
        for line in log_lines:
            print(line)
        input("\n(Entree pour continuer)")

    # ------------------------------------------------------------------
    def play(self):
        while True:
            self.player_phase()
            if not self.enemies:
                self.show()
                print(render.GREEN + render.BOLD + "\nVICTOIRE ! Tous les ennemis sont vaincus." + render.RESET)
                return
            self.enemy_phase()
            if not self.players:
                self.show()
                print(render.RED + render.BOLD + "\nDEFAITE... Toutes vos unites sont tombees." + render.RESET)
                return
            self.turn += 1
            for u in self.units:
                u.has_acted = False

    # ------------------------------------------------------------------
    def player_phase(self):
        self.message = "Phase du joueur. Choisissez une unite a deplacer."
        while True:
            ready = [u for u in self.players if not u.has_acted]
            if not ready:
                return
            self.show()
            print("\nUnites disponibles : " +
                  ", ".join(f"[{self.players.index(u) + 1}] {u.name}" for u in ready))
            choice = input("Numero d'unite, (i)nfos, (f)in de tour > ").strip().lower()

            if choice == "f":
                return
            if choice == "i":
                self._show_info()
                continue
            if not choice.isdigit():
                self.message = "Entree invalide."
                continue
            idx = int(choice) - 1
            if idx < 0 or idx >= len(self.players):
                self.message = "Numero d'unite invalide."
                continue
            unit = self.players[idx]
            if unit.has_acted:
                self.message = f"{unit.name} a deja agi ce tour-ci."
                continue
            self.control_unit(unit)

    def _show_info(self):
        print()
        for u in self.units:
            if u.alive:
                tag = render.BLUE if u.team == "player" else render.RED
                print(tag + u.full_sheet() + render.RESET)
        input("\n(Entree pour continuer)")

    # ------------------------------------------------------------------
    def control_unit(self, unit):
        reach = self.grid.reachable(unit, self.units)
        origin = (unit.row, unit.col)
        self.message = f"Deplacer {unit.name} (Mvt {unit.move}). Cases vertes accessibles."
        self.show(highlight=origin, reach=reach)
        print(f"\n{unit.full_sheet()}")
        dest = input("Destination 'ligne colonne' (Entree = rester, x = annuler) > ").strip().lower()

        if dest == "x":
            self.message = "Action annulee."
            return
        if dest:
            parts = dest.split()
            if len(parts) != 2 or not all(p.lstrip("-").isdigit() for p in parts):
                self.message = "Format invalide (ex: 3 5)."
                return
            r, c = int(parts[0]), int(parts[1])
            if (r, c) not in reach:
                self.message = "Case inaccessible."
                return
            unit.row, unit.col = r, c

        # Menu d'action apres deplacement.
        self.action_menu(unit, origin)

    def action_menu(self, unit, origin):
        while True:
            targets = self._attack_targets(unit)
            heal_targets = self._heal_targets(unit) if unit.is_healer else []

            options = []
            if targets:
                options.append(("a", "Attaquer"))
            if heal_targets:
                options.append(("s", "Soigner"))
            if len(unit.inventory) > 1:
                options.append(("c", "Changer d'arme"))
            options.append(("w", "Attendre (terminer)"))
            options.append(("x", "Annuler le deplacement"))

            self.show(highlight=(unit.row, unit.col))
            print(f"\n{unit.name} - que faire ?")
            for key, lbl in options:
                print(f"  ({key}) {lbl}")
            choice = input("> ").strip().lower()
            valid = {k for k, _ in options}
            if choice not in valid:
                self.message = "Choix invalide."
                continue

            if choice == "x":
                unit.row, unit.col = origin
                self.message = "Deplacement annule."
                return
            if choice == "w":
                unit.has_acted = True
                self.message = f"{unit.name} attend."
                return
            if choice == "c":
                self._change_weapon(unit)
                continue
            if choice == "a":
                if self._do_attack(unit, targets):
                    unit.has_acted = True
                    return
                continue
            if choice == "s":
                if self._do_heal(unit, heal_targets):
                    unit.has_acted = True
                    return
                continue

    # ------------------------------------------------------------------
    def _attack_targets(self, unit):
        if unit.weapon is None or unit.is_healer:
            return []
        return [u for u in self.enemies if combat.can_reach(unit, u)]

    def _heal_targets(self, unit):
        allies = [u for u in self.players if u is not unit and u.hp < u.maxhp]
        return [u for u in allies if combat.can_reach(unit, u)]

    def _change_weapon(self, unit):
        print("\nInventaire :")
        for i, wid in enumerate(unit.inventory):
            w = WEAPONS[wid]
            usable = "" if unit.can_use(wid) else " (inutilisable)"
            eq = " [equipee]" if i == unit.equipped else ""
            rng = f"{w['rng'][0]}-{w['rng'][1]}"
            print(f"  ({i + 1}) {w['name']} - Pui {w['might']} Pre {w['hit']} "
                  f"Crit {w['crit']} Portee {rng}{eq}{usable}")
        sel = input("Arme a equiper > ").strip()
        if sel.isdigit() and unit.equip(int(sel) - 1):
            self.message = f"{unit.name} equipe {unit.weapon['name']}."
        else:
            self.message = "Changement d'arme annule."

    def _do_attack(self, unit, targets):
        print("\nCibles :")
        for i, t in enumerate(targets):
            fc = combat.forecast(unit, t, self.grid)
            dbl = " x2" if fc["doubles"] else ""
            print(f"  ({i + 1}) {t.name} [{t.cls_name}] PV {t.hp}/{t.maxhp} | "
                  f"degats {fc['dmg']}{dbl}, toucher {fc['hit']}%, crit {fc['crit']}%")
        sel = input("Cible (x = retour) > ").strip().lower()
        if sel == "x" or not sel.isdigit():
            return False
        i = int(sel) - 1
        if i < 0 or i >= len(targets):
            return False
        log, xp = combat.resolve_combat(unit, targets[i], self.grid)
        self.flush_log(log + xp)
        self.message = f"{unit.name} a combattu."
        return True

    def _do_heal(self, unit, targets):
        print("\nAllies a soigner :")
        for i, t in enumerate(targets):
            print(f"  ({i + 1}) {t.name} PV {t.hp}/{t.maxhp}")
        sel = input("Cible (x = retour) > ").strip().lower()
        if sel == "x" or not sel.isdigit():
            return False
        i = int(sel) - 1
        if i < 0 or i >= len(targets):
            return False
        log, xp = combat.resolve_heal(unit, targets[i])
        self.flush_log(log + xp)
        self.message = f"{unit.name} a soigne un allie."
        return True

    # ------------------------------------------------------------------
    def enemy_phase(self):
        self.message = "Phase ennemie..."
        self.show()
        input("\n(Entree pour lancer le tour ennemi)")
        for enemy in list(self.enemies):
            if not enemy.alive:
                continue
            logs = ai.take_enemy_turn(enemy, self.units, self.grid)
            if logs:
                self.show()
                self.flush_log(logs)
            if not self.players:
                return
