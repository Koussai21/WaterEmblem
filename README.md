# PokeGDX

Un petit jeu de rôle façon **Pokémon**, développé en **Java avec [libGDX](https://libgdx.com/)**.
On se déplace sur une carte, on rencontre des monstres sauvages dans les hautes
herbes et on les affronte dans un **combat au tour par tour** : types, efficacité,
dégâts, K.O., gain d'XP, montée de niveau et apprentissage de nouvelles capacités.

> Le jeu est entièrement rendu avec des formes et du texte (pas d'assets externes),
> il se compile et se lance donc sans aucune ressource à télécharger.

## Prérequis

- **JDK 17+** (testé avec OpenJDK 21)
- Aucune installation de Gradle nécessaire : le *wrapper* (`./gradlew`) s'en charge.

## Lancer le jeu

```bash
./gradlew lwjgl3:run
```

(Sous Windows : `gradlew.bat lwjgl3:run`.)

## Compiler

```bash
./gradlew build
```

Un exécutable distribuable est généré dans `lwjgl3/build/distributions/`.

## Commandes

### Sur la carte
| Touche | Action |
|--------|--------|
| Flèches ou Z/Q/S/D | Se déplacer d'une case |

Marcher dans les **hautes herbes** (cases vert clair) peut déclencher la
rencontre d'un monstre sauvage.

### En combat
| Touche | Action |
|--------|--------|
| Flèches | Choisir une capacité (grille 2×2) |
| Entrée / Espace | Confirmer / faire défiler le texte |
| F | Fuir le combat |

## Mécaniques de jeu

- **5 types** : Normal, Feu, Eau, Plante, Électrik, avec une table d'efficacité
  (le Feu est super efficace sur la Plante, l'Eau sur le Feu, etc.).
- **Formule de dégâts** inspirée de Pokémon : niveau, puissance de la capacité,
  Attaque/Défense, bonus de **STAB** (même type que l'attaquant), efficacité de
  type et facteur aléatoire.
- **Ordre des tours** déterminé par la Vitesse.
- **Gain d'XP** et **montée de niveau** : les stats sont recalculées et de
  nouvelles capacités sont apprises selon le *learnset* de l'espèce.
- **Équipe de plusieurs monstres** : si l'un tombe K.O., le suivant entre en jeu.
  En cas de défaite totale, l'équipe est soignée et renvoyée sur la carte.

## Monstres de départ

| Monstre   | Type      |
|-----------|-----------|
| Flaraze   | Feu       |
| Aquoise   | Eau       |
| Florchid  | Plante    |
| Voltibell | Électrik  |
| Ratibelle | Normal    |

## Structure du projet

```
.
├── settings.gradle / build.gradle      # Configuration Gradle multi-modules
├── core/                               # Logique du jeu (indépendante de la plateforme)
│   └── src/main/java/com/pokegdx/
│       ├── PokeGame.java               # Game principal, ressources partagées, équipe
│       ├── model/                      # Type, Move, Moves, Species, Monster, Pokedex
│       └── screens/
│           ├── WorldScreen.java        # Carte et déplacements
│           └── BattleScreen.java       # Combat au tour par tour
└── lwjgl3/                             # Lanceur Desktop (LWJGL3)
    └── src/main/java/com/pokegdx/lwjgl3/Lwjgl3Launcher.java
```

## Idées d'évolution

- Capture de monstres (Poké Balls) et boîte de stockage.
- Dresseurs / PNJ et dialogues.
- Sprites et tilesets à la place des formes.
- Sauvegarde de la progression.
- Sons et musiques.
