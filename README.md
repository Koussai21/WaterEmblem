# WaterEmblem

Un petit **jeu de tactique au tour par tour** inspire de *Fire Emblem*, jouable
directement dans le terminal. Aucune dependance externe : Python 3.8+ suffit.

```
=== WaterEmblem - Tour 1 ===
       0  1  2  3  4  5  6  7  8  9 10 11
  0    .  .  .  .  .  .  .  .  .  .  .  .
  1    .  .  f  f  .  .  .  .  n  n  .  .
  ...
  6    5  1  2  .  .  .  .  .  .  .  .  .
```

## Lancer le jeu

```bash
cd WaterEmblem
python main.py
```

## But du jeu

Vous controlez une escouade de 5 unites. **Eliminez tous les ennemis** avant
qu'ils n'aient raison de votre equipe.

## Fonctionnalites

- **Combat au tour par tour** sur une grille, avec phases joueur / ennemi.
- **Deplacement tactique** : chaque classe a une portee de mouvement, le terrain
  influe sur le cout de deplacement, l'esquive et la defense (plaine, foret,
  colline, mur).
- **Triangle des armes** facon Fire Emblem : epee > hache > lance > epee.
  L'avantage donne un bonus de puissance et de precision.
- **Plusieurs types d'armes** : epees, lances, haches, arcs (a distance),
  grimoires magiques et batons de soin. Chaque arme a sa puissance, precision,
  taux de critique et portee.
- **Changement d'arme** en plein combat (ex: javelot pour attaquer a distance,
  lance pour le corps a corps).
- **Attaques, contre-attaques, coups critiques et double-attaques** (selon la
  difference de vitesse).
- **Gain d'XP** a chaque action ; **montee de niveau** avec gains de stats
  aleatoires selon la classe.
- **Apprentissage de competences** automatique a certains niveaux
  (Tueur, Vivacite, Forteresse, Perceur, Riposte, Charge, Guerison+, etc.).
- **Soin** : le Guerisseur peut soigner ses allies avec un baton.
- **IA ennemie** : les adversaires avancent vers vos unites et frappent les
  cibles les plus vulnerables.

## Classes jouables

| Classe       | Arme        | Points forts                          |
|--------------|-------------|---------------------------------------|
| Epeiste      | Epee        | Vitesse, habilete, critiques          |
| Chevalier    | Lance/Hache | Defense et PV eleves                   |
| Mage         | Grimoire    | Degats magiques (vise la Resistance)   |
| Archer       | Arc         | Attaque a distance (portee 2-3)        |
| Guerisseur   | Baton       | Soigne les allies                      |

## Comment jouer

A votre tour :

1. Choisissez le **numero d'une unite** (ou `i` pour les fiches detaillees,
   `f` pour finir le tour).
2. Saisissez une **destination** au format `ligne colonne` (les cases vertes
   sont accessibles), ou Entree pour rester sur place.
3. Choisissez une **action** : Attaquer, Soigner, Changer d'arme, ou Attendre.
   Avant d'attaquer, les previsions de combat (degats, % de toucher, % de
   critique) sont affichees.

## Structure du projet

```
WaterEmblem/
├── main.py                 # Point d'entree
├── wateremblem/
│   ├── data.py             # Armes, classes, competences, triangle des armes
│   ├── unit.py             # Unites : stats, inventaire, XP, montee de niveau
│   ├── grid.py             # Carte, terrains, recherche de chemin
│   ├── combat.py           # Resolution des combats et des soins
│   ├── ai.py               # IA ennemie
│   ├── render.py           # Affichage terminal (couleurs ANSI)
│   └── game.py             # Boucle de jeu et gestion des entrees
└── tests/
    └── test_smoke.py       # Tests de la logique du jeu
```

## Tests

```bash
python tests/test_smoke.py
```

## Idees d'evolution

- Plus de cartes / objectifs (defendre une zone, atteindre une sortie).
- Objets consommables (potions, cles).
- Promotion de classe a haut niveau.
- Sauvegarde / chargement de partie.
