"""Definition des unites : stats, inventaire, XP et montee de niveau."""

import random

from . import data

STATS = ["hp", "str", "mag", "skl", "spd", "lck", "def", "res"]


class Unit:
    """Une unite controlable ou ennemie sur le champ de bataille."""

    def __init__(self, name, cls_id, team, level=1):
        cls = data.CLASSES[cls_id]
        self.name = name
        self.cls_id = cls_id
        self.team = team  # "player" ou "enemy"
        self.level = 1

        # Stats de base copiees depuis la classe.
        base = cls["base"]
        self.maxhp = base["hp"]
        self.str_ = base["str"]
        self.mag = base["mag"]
        self.skl = base["skl"]
        self.spd = base["spd"]
        self.lck = base["lck"]
        self.def_ = base["def"]
        self.res = base["res"]
        self.move = cls["move"]

        self.hp = self.maxhp
        self.xp = 0
        self.skills = set()

        # Position sur la grille.
        self.row = 0
        self.col = 0

        # Etat de tour.
        self.has_acted = False

        # Inventaire (rempli plus tard) et arme equipee.
        self.inventory = []
        self.equipped = 0

        # Monte au niveau demande (apprend les competences correspondantes).
        for _ in range(level - 1):
            self._level_up(silent=True)

    # ------------------------------------------------------------------
    # Inventaire / armes
    # ------------------------------------------------------------------
    def give(self, *weapon_ids):
        """Ajoute des armes a l'inventaire."""
        self.inventory.extend(weapon_ids)
        # Equipe la premiere arme utilisable.
        for i, wid in enumerate(self.inventory):
            if self.can_use(wid):
                self.equipped = i
                break
        return self

    @property
    def cls_name(self):
        return data.CLASSES[self.cls_id]["name"]

    @property
    def usable_weapon_types(self):
        return data.CLASSES[self.cls_id]["weapons"]

    def can_use(self, weapon_id):
        return data.WEAPONS[weapon_id]["type"] in self.usable_weapon_types

    @property
    def weapon(self):
        """L'arme actuellement equipee, ou None."""
        if not self.inventory:
            return None
        wid = self.inventory[self.equipped]
        if not self.can_use(wid):
            return None
        return data.WEAPONS[wid]

    def equip(self, index):
        if 0 <= index < len(self.inventory) and self.can_use(self.inventory[index]):
            self.equipped = index
            return True
        return False

    @property
    def is_healer(self):
        w = self.weapon
        return bool(w and w.get("heal"))

    @property
    def attack_range(self):
        """(min, max) de portee de l'arme equipee, ou None."""
        w = self.weapon
        return w["rng"] if w else None

    # ------------------------------------------------------------------
    # Valeurs derivees
    # ------------------------------------------------------------------
    @property
    def alive(self):
        return self.hp > 0

    def attack_power(self):
        """Puissance offensive selon que l'arme est physique ou magique."""
        w = self.weapon
        if not w:
            return 0
        base = self.mag if w.get("magic") else self.str_
        bonus = 5 if ("berserk" in self.skills and self.hp * 2 < self.maxhp) else 0
        return base + bonus

    def defense_vs(self, magic):
        """Defense pertinente face a une attaque physique ou magique."""
        return self.res if magic else self.def_

    @property
    def avoid(self):
        return self.spd * 2 + self.lck

    def take_damage(self, amount):
        self.hp = max(0, self.hp - amount)

    def heal(self, amount):
        self.hp = min(self.maxhp, self.hp + amount)

    # ------------------------------------------------------------------
    # XP et montee de niveau
    # ------------------------------------------------------------------
    def gain_xp(self, amount):
        """Ajoute de l'XP et retourne la liste des messages (niveaux/competences)."""
        messages = []
        if self.level >= data.MAX_LEVEL:
            return messages
        self.xp += amount
        messages.append(f"{self.name} gagne {amount} XP.")
        while self.xp >= data.XP_PER_LEVEL and self.level < data.MAX_LEVEL:
            self.xp -= data.XP_PER_LEVEL
            messages.extend(self._level_up())
        if self.level >= data.MAX_LEVEL:
            self.xp = 0
        return messages

    def _level_up(self, silent=False):
        messages = []
        self.level += 1
        growth = data.CLASSES[self.cls_id]["growth"]
        gains = {}
        for stat in STATS:
            if random.randint(1, 100) <= growth.get(stat, 0):
                gains[stat] = 1
        # Applique les gains.
        self.maxhp += gains.get("hp", 0)
        self.str_ += gains.get("str", 0)
        self.mag += gains.get("mag", 0)
        self.skl += gains.get("skl", 0)
        self.spd += gains.get("spd", 0)
        self.lck += gains.get("lck", 0)
        self.def_ += gains.get("def", 0)
        self.res += gains.get("res", 0)
        self.hp = self.maxhp  # rafraichit les PV a la montee de niveau

        if not silent:
            detail = ", ".join(
                f"{s.upper()}+{v}" for s, v in gains.items()
            ) or "aucun gain..."
            messages.append(f"*** {self.name} passe niveau {self.level} ! ({detail})")

        # Apprentissage des competences debloquees a ce niveau.
        unlock = data.CLASSES[self.cls_id]["unlocks"].get(self.level)
        if unlock:
            msg = self.learn_skill(unlock)
            if msg and not silent:
                messages.append(msg)
        return messages

    def learn_skill(self, skill_id):
        if skill_id in self.skills:
            return None
        self.skills.add(skill_id)
        skill = data.SKILLS[skill_id]
        # Les competences de type "stat" donnent un bonus permanent.
        if skill["kind"] == "stat":
            if skill_id == "vivacite":
                self.spd += 3
            elif skill_id == "forteresse":
                self.def_ += 3
            elif skill_id == "vigueur":
                self.maxhp += 5
                self.hp += 5
        return f">>> {self.name} apprend la competence : {skill['name']} ({skill['desc']}) !"

    # ------------------------------------------------------------------
    def status_line(self):
        w = self.weapon
        wname = w["name"] if w else "(aucune arme)"
        return (f"{self.name} [{self.cls_name}] Niv.{self.level} "
                f"PV {self.hp}/{self.maxhp} | Arme: {wname} | XP {self.xp}/100")

    def full_sheet(self):
        skills = ", ".join(data.SKILLS[s]["name"] for s in self.skills) or "aucune"
        return (
            f"{self.name} - {self.cls_name} Niv.{self.level} (XP {self.xp}/100)\n"
            f"  PV {self.hp}/{self.maxhp}  FOR {self.str_}  MAG {self.mag}  "
            f"HAB {self.skl}  VIT {self.spd}  CHA {self.lck}  DEF {self.def_}  RES {self.res}\n"
            f"  Mvt {self.move}  Competences: {skills}"
        )
