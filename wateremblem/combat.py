"""Resolution des combats : precision, degats, critiques, double-attaque, XP."""

import random

from . import data


def _clamp(value, lo=0, hi=100):
    return max(lo, min(hi, value))


def can_reach(attacker, target):
    """L'attaquant peut-il toucher la cible avec son arme equipee ?"""
    w = attacker.weapon
    if not w:
        return False
    dist = abs(attacker.row - target.row) + abs(attacker.col - target.col)
    lo, hi = w["rng"]
    return lo <= dist <= hi


def _hit_chance(att, dfn, grid):
    w = att.weapon
    bonus_might, bonus_hit = data.triangle_bonus(w["type"], _dfn_weapon_type(dfn))
    acc = w["hit"] + att.skl * 2 + att.lck + bonus_hit
    if "oeil_lynx" in att.skills:
        acc += 20
    terrain_avoid = grid.terrain(dfn.row, dfn.col)["avoid"]
    avo = dfn.avoid + terrain_avoid
    return _clamp(acc - avo)


def _crit_chance(att, dfn):
    w = att.weapon
    crit = w["crit"] + att.skl // 2
    if "tueur" in att.skills:
        crit += 15
    return _clamp(crit - dfn.lck)


def _dfn_weapon_type(dfn):
    w = dfn.weapon
    return w["type"] if w else None


def _damage(att, dfn):
    w = att.weapon
    magic = bool(w.get("magic"))
    bonus_might, _ = data.triangle_bonus(w["type"], _dfn_weapon_type(dfn))
    atk = att.attack_power() + w["might"] + bonus_might
    defense = dfn.defense_vs(magic)
    if "perceur" in att.skills and magic:
        defense = defense // 2
    return max(0, atk - defense)


def forecast(att, dfn, grid):
    """Previsions de combat (sans les calculer reellement)."""
    dmg = _damage(att, dfn)
    return {
        "dmg": dmg,
        "hit": _hit_chance(att, dfn, grid),
        "crit": _crit_chance(att, dfn),
        "doubles": _doubles(att, dfn),
    }


def _doubles(att, dfn):
    return att.spd - dfn.spd >= data.DOUBLE_ATTACK_THRESHOLD


def _single_strike(att, dfn, grid, log):
    """Une frappe. Retourne l'XP gagnee par l'attaquant."""
    hit = _hit_chance(att, dfn, grid)
    roll = random.randint(1, 100)
    if roll > hit:
        log.append(f"  {att.name} attaque... mais rate ! ({hit}% de toucher)")
        return 1  # un peu d'XP meme en cas d'echec

    dmg = _damage(att, dfn)
    crit = _crit_chance(att, dfn)
    is_crit = random.randint(1, 100) <= crit
    if is_crit:
        dmg *= 3
    # Competence Charge : 20% de chances de +50% de degats.
    elif "charge" in att.skills and random.randint(1, 100) <= 20:
        dmg = int(dmg * 1.5)
        log.append("  >> Charge ! Degats augmentes.")

    dfn.take_damage(dmg)
    crit_txt = " COUP CRITIQUE !" if is_crit else ""
    log.append(f"  {att.name} touche {dfn.name} pour {dmg} degats.{crit_txt} "
               f"(PV {dfn.hp}/{dfn.maxhp})")

    if not dfn.alive:
        log.append(f"  *** {dfn.name} est vaincu !")
        return 30  # bonus d'XP pour une elimination
    return 10


def resolve_combat(attacker, defender, grid):
    """Echange complet d'attaques. Retourne (log, messages_xp)."""
    log = [f"--- {attacker.name} attaque {defender.name} ---"]
    att_xp = 0

    # 1) Attaque de l'attaquant.
    att_xp += _single_strike(attacker, defender, grid, log)

    # 2) Contre-attaque du defenseur s'il est encore en vie et a portee.
    def_can_counter = (
        defender.alive
        and defender.weapon is not None
        and not defender.is_healer
        and (can_reach(defender, attacker) or "riposte" in defender.skills)
    )
    def_xp = 0
    if def_can_counter:
        def_xp += _single_strike(defender, attacker, grid, log)

    # 3) Double-attaque selon la vitesse.
    if attacker.alive and defender.alive and _doubles(attacker, defender) and can_reach(attacker, defender):
        log.append(f"  {attacker.name} est assez rapide pour attaquer de nouveau !")
        att_xp += _single_strike(attacker, defender, grid, log)
    elif (attacker.alive and defender.alive and def_can_counter
          and _doubles(defender, attacker)):
        log.append(f"  {defender.name} est assez rapide pour contre-attaquer de nouveau !")
        def_xp += _single_strike(defender, attacker, grid, log)

    # Attribution de l'XP.
    xp_messages = []
    if attacker.alive:
        xp_messages.extend(attacker.gain_xp(att_xp))
    if defender.alive and def_xp:
        xp_messages.extend(defender.gain_xp(def_xp))

    return log, xp_messages


def resolve_heal(healer, target):
    """Soigne une cible avec un baton. Retourne (log, messages_xp)."""
    w = healer.weapon
    amount = w.get("heal", 0) + healer.mag
    if "guerison" in healer.skills:
        amount = int(amount * 1.5)
    before = target.hp
    target.heal(amount)
    healed = target.hp - before
    log = [f"--- {healer.name} soigne {target.name} de {healed} PV "
           f"(PV {target.hp}/{target.maxhp}) ---"]
    xp_messages = healer.gain_xp(15 if healed > 0 else 1)
    return log, xp_messages
