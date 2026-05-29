"""Donnees du jeu : armes, classes et competences.

Tout est defini comme de simples dictionnaires pour rester facile a modifier.
"""

# ---------------------------------------------------------------------------
# Triangle des armes : epee > hache > lance > epee
# ---------------------------------------------------------------------------
# Les armes a distance (arc) et magiques (grimoire/baton) sont neutres.
TRIANGLE = {
    "epee": "hache",   # l'epee a l'avantage sur la hache
    "hache": "lance",  # la hache a l'avantage sur la lance
    "lance": "epee",   # la lance a l'avantage sur l'epee
}

# Bonus appliques quand on a l'avantage du triangle (et malus inverse).
TRIANGLE_MIGHT = 1
TRIANGLE_HIT = 15


def triangle_bonus(att_type, def_type):
    """Retourne (bonus_puissance, bonus_precision) pour l'attaquant."""
    if TRIANGLE.get(att_type) == def_type:
        return TRIANGLE_MIGHT, TRIANGLE_HIT
    if TRIANGLE.get(def_type) == att_type:
        return -TRIANGLE_MIGHT, -TRIANGLE_HIT
    return 0, 0


# ---------------------------------------------------------------------------
# Armes
# ---------------------------------------------------------------------------
# might  : puissance ajoutee aux degats
# hit    : precision de base
# crit   : chance de critique de base
# rng    : (min, max) portee en cases (distance de Manhattan)
# magic  : True -> vise la Resistance, utilise la Magie ; sinon la Force/Defense
# heal   : valeur de soin (pour les batons)
WEAPONS = {
    "epee_fer":    {"name": "Epee de fer",   "type": "epee",  "might": 5, "hit": 90, "crit": 0,  "rng": (1, 1)},
    "epee_courte": {"name": "Epee courte",   "type": "epee",  "might": 4, "hit": 95, "crit": 5,  "rng": (1, 1)},
    "tueuse":      {"name": "Epee tueuse",   "type": "epee",  "might": 4, "hit": 85, "crit": 30, "rng": (1, 1)},
    "lance_fer":   {"name": "Lance de fer",  "type": "lance", "might": 6, "hit": 80, "crit": 0,  "rng": (1, 1)},
    "javelot":     {"name": "Javelot",       "type": "lance", "might": 5, "hit": 70, "crit": 0,  "rng": (1, 2)},
    "hache_fer":   {"name": "Hache de fer",  "type": "hache", "might": 7, "hit": 75, "crit": 0,  "rng": (1, 1)},
    "hache_main":  {"name": "Hache a main",  "type": "hache", "might": 6, "hit": 65, "crit": 0,  "rng": (1, 2)},
    "arc_fer":     {"name": "Arc de fer",    "type": "arc",   "might": 5, "hit": 85, "crit": 0,  "rng": (2, 2)},
    "arc_long":    {"name": "Arc long",      "type": "arc",   "might": 6, "hit": 80, "crit": 0,  "rng": (2, 3)},
    "feu":         {"name": "Feu",           "type": "magie", "might": 5, "hit": 90, "crit": 0,  "rng": (1, 2), "magic": True},
    "foudre":      {"name": "Foudre",        "type": "magie", "might": 4, "hit": 95, "crit": 10, "rng": (1, 2), "magic": True},
    "soin":        {"name": "Baton de soin", "type": "baton", "might": 0, "hit": 100, "crit": 0, "rng": (1, 1), "magic": True, "heal": 10},
    "retablir":    {"name": "Retablir",      "type": "baton", "might": 0, "hit": 100, "crit": 0, "rng": (1, 1), "magic": True, "heal": 20},
}


# ---------------------------------------------------------------------------
# Competences
# ---------------------------------------------------------------------------
# kind = "stat"   -> applique un bonus permanent quand la competence est apprise
# kind = "combat" -> verifie pendant le combat
# kind = "soin"   -> affecte les soins
SKILLS = {
    "vivacite":   {"name": "Vivacite",     "kind": "stat",   "desc": "+3 Vitesse"},
    "forteresse": {"name": "Forteresse",   "kind": "stat",   "desc": "+3 Defense"},
    "vigueur":    {"name": "Vigueur",      "kind": "stat",   "desc": "+5 PV max"},
    "tueur":      {"name": "Tueur",        "kind": "combat", "desc": "+15 critique en attaque"},
    "oeil_lynx":  {"name": "Oeil de lynx", "kind": "combat", "desc": "+20 precision"},
    "riposte":    {"name": "Riposte",      "kind": "combat", "desc": "Contre-attaque a n'importe quelle portee"},
    "perceur":    {"name": "Perceur",      "kind": "combat", "desc": "Ignore 50% de la Resistance ennemie"},
    "berserk":    {"name": "Berserk",      "kind": "combat", "desc": "+5 degats quand PV < 50%"},
    "charge":     {"name": "Charge",       "kind": "combat", "desc": "20% de chances d'infliger +50% de degats"},
    "guerison":   {"name": "Guerison+",    "kind": "soin",   "desc": "+50% de soin"},
}


# ---------------------------------------------------------------------------
# Classes (jobs)
# ---------------------------------------------------------------------------
# base    : stats de depart
# growth  : taux de croissance en % par niveau (chance de +1 par stat)
# weapons : types d'armes utilisables
# move    : nombre de cases de deplacement
# unlocks : {niveau: competence} apprises automatiquement en montant de niveau
CLASSES = {
    "soldat": {
        "name": "Soldat",
        "base": {"hp": 18, "str": 6, "mag": 0, "skl": 5, "spd": 6, "lck": 4, "def": 5, "res": 1},
        "growth": {"hp": 70, "str": 45, "mag": 5, "skl": 40, "spd": 40, "lck": 35, "def": 35, "res": 15},
        "weapons": ["lance"], "move": 5,
        "unlocks": {3: "vivacite", 6: "riposte"},
    },
    "chevalier": {
        "name": "Chevalier",
        "base": {"hp": 24, "str": 8, "mag": 0, "skl": 4, "spd": 3, "lck": 2, "def": 9, "res": 2},
        "growth": {"hp": 85, "str": 50, "mag": 5, "skl": 30, "spd": 20, "lck": 25, "def": 55, "res": 15},
        "weapons": ["lance", "hache"], "move": 4,
        "unlocks": {4: "forteresse", 7: "vigueur"},
    },
    "epeiste": {
        "name": "Epeiste",
        "base": {"hp": 18, "str": 5, "mag": 0, "skl": 8, "spd": 9, "lck": 5, "def": 3, "res": 2},
        "growth": {"hp": 65, "str": 40, "mag": 5, "skl": 60, "spd": 65, "lck": 45, "def": 25, "res": 20},
        "weapons": ["epee"], "move": 6,
        "unlocks": {3: "tueur", 6: "vivacite"},
    },
    "archer": {
        "name": "Archer",
        "base": {"hp": 18, "str": 6, "mag": 0, "skl": 7, "spd": 6, "lck": 3, "def": 4, "res": 2},
        "growth": {"hp": 65, "str": 45, "mag": 5, "skl": 55, "spd": 45, "lck": 30, "def": 30, "res": 20},
        "weapons": ["arc"], "move": 5,
        "unlocks": {4: "oeil_lynx", 7: "charge"},
    },
    "mage": {
        "name": "Mage",
        "base": {"hp": 16, "str": 0, "mag": 7, "skl": 6, "spd": 6, "lck": 4, "def": 2, "res": 6},
        "growth": {"hp": 55, "str": 5, "mag": 55, "skl": 45, "spd": 45, "lck": 35, "def": 20, "res": 45},
        "weapons": ["magie"], "move": 5,
        "unlocks": {4: "perceur", 7: "berserk"},
    },
    "guerisseur": {
        "name": "Guerisseur",
        "base": {"hp": 16, "str": 0, "mag": 5, "skl": 5, "spd": 5, "lck": 6, "def": 2, "res": 5},
        "growth": {"hp": 55, "str": 5, "mag": 45, "skl": 40, "spd": 40, "lck": 50, "def": 20, "res": 40},
        "weapons": ["baton"], "move": 5,
        "unlocks": {3: "guerison", 6: "vivacite"},
    },
    # --- Classes ennemies ---
    "brigand": {
        "name": "Brigand",
        "base": {"hp": 21, "str": 7, "mag": 0, "skl": 3, "spd": 4, "lck": 0, "def": 4, "res": 0},
        "growth": {"hp": 70, "str": 50, "mag": 0, "skl": 25, "spd": 30, "lck": 10, "def": 25, "res": 5},
        "weapons": ["hache"], "move": 5, "unlocks": {},
    },
    "mercenaire": {
        "name": "Mercenaire",
        "base": {"hp": 20, "str": 6, "mag": 0, "skl": 6, "spd": 6, "lck": 2, "def": 5, "res": 1},
        "growth": {"hp": 65, "str": 45, "mag": 0, "skl": 45, "spd": 45, "lck": 20, "def": 30, "res": 15},
        "weapons": ["epee"], "move": 5, "unlocks": {},
    },
    "archer_ennemi": {
        "name": "Archer ennemi",
        "base": {"hp": 18, "str": 6, "mag": 0, "skl": 6, "spd": 5, "lck": 1, "def": 4, "res": 2},
        "growth": {"hp": 60, "str": 45, "mag": 0, "skl": 50, "spd": 40, "lck": 15, "def": 25, "res": 15},
        "weapons": ["arc"], "move": 5, "unlocks": {},
    },
}

# Seuil d'XP pour monter d'un niveau, et niveau maximum.
XP_PER_LEVEL = 100
MAX_LEVEL = 20
# Difference de vitesse necessaire pour attaquer deux fois.
DOUBLE_ATTACK_THRESHOLD = 4
