"""Tests rapides de la logique du jeu (sans interface interactive)."""

import random
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from wateremblem import ai, combat
from wateremblem.game import build_level
from wateremblem.grid import Grid
from wateremblem.unit import Unit


def test_unit_creation_and_equip():
    u = Unit("Test", "epeiste", "player", level=1).give("epee_fer", "tueuse")
    assert u.alive
    assert u.weapon["name"] == "Epee de fer"
    assert u.equip(1)
    assert u.weapon["name"] == "Epee tueuse"
    # Une lance n'est pas utilisable par un epeiste.
    u.give("lance_fer")
    assert not u.can_use("lance_fer")


def test_levelup_and_skills():
    random.seed(1)
    u = Unit("Test", "epeiste", "player", level=1)
    msgs = u.gain_xp(300)  # 3 niveaux
    assert u.level == 4
    # L'epeiste apprend "tueur" au niveau 3.
    assert "tueur" in u.skills
    assert any("niveau" in m.lower() for m in msgs)


def test_stat_skill_bonus():
    u = Unit("Test", "soldat", "player", level=1)
    spd = u.spd
    u.learn_skill("vivacite")
    assert u.spd == spd + 3


def test_triangle():
    from wateremblem.data import triangle_bonus
    might, hit = triangle_bonus("epee", "hache")
    assert might > 0 and hit > 0
    might, hit = triangle_bonus("hache", "epee")
    assert might < 0 and hit < 0
    assert triangle_bonus("arc", "epee") == (0, 0)


def test_combat_resolves():
    random.seed(0)
    grid = Grid(["....", "....", "...."])
    att = Unit("A", "brigand", "enemy", level=5).give("hache_fer")
    dfn = Unit("B", "mage", "player", level=1).give("feu")
    att.row, att.col = 1, 1
    dfn.row, dfn.col = 1, 2  # adjacents
    assert combat.can_reach(att, dfn)
    log, xp = combat.resolve_combat(att, dfn, grid)
    assert log
    # Du combat decoule des degats ou un rate, mais l'historique existe.
    assert isinstance(xp, list)


def test_pathfinding_blocked_by_wall():
    grid = Grid(["....", "####", "...."])
    u = Unit("A", "epeiste", "player").give("epee_fer")
    u.row, u.col = 0, 0
    reach = grid.reachable(u, [u])
    # La rangee du bas est inaccessible (mur au milieu).
    assert (2, 0) not in reach
    assert (0, 3) in reach


def test_heal():
    grid = Grid(["...."])
    healer = Unit("H", "guerisseur", "player", level=3).give("soin")
    ally = Unit("F", "soldat", "player").give("lance_fer")
    ally.take_damage(10)
    healer.row, healer.col = 0, 0
    ally.row, ally.col = 0, 1
    before = ally.hp
    log, xp = combat.resolve_heal(healer, ally)
    assert ally.hp > before


def test_ai_takes_action():
    grid, units = build_level()
    enemy = next(u for u in units if u.team == "enemy")
    logs = ai.take_enemy_turn(enemy, units, grid)
    assert isinstance(logs, list)


def test_full_level_builds():
    grid, units = build_level()
    assert grid.width == 12 and grid.height == 7
    players = [u for u in units if u.team == "player"]
    enemies = [u for u in units if u.team == "enemy"]
    assert len(players) == 5 and len(enemies) == 5


def run():
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    failed = 0
    for t in tests:
        try:
            t()
            print(f"PASS {t.__name__}")
        except AssertionError as e:
            failed += 1
            print(f"FAIL {t.__name__}: {e}")
        except Exception as e:  # noqa
            failed += 1
            print(f"ERROR {t.__name__}: {type(e).__name__}: {e}")
    print(f"\n{len(tests) - failed}/{len(tests)} tests reussis.")
    return failed


if __name__ == "__main__":
    sys.exit(1 if run() else 0)
