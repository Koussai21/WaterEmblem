package com.pokegdx.model;

import com.badlogic.gdx.graphics.Color;

import java.util.Arrays;
import java.util.List;
import java.util.Random;

/** Registre des especes et generation de monstres sauvages. */
public final class Pokedex {

    private static final Random RNG = new Random();

    public static final Species FLARAZE = new Species("Flaraze", Type.FEU,
            45, 60, 45, 55, new Color(0.95f, 0.45f, 0.15f, 1f),
            Arrays.asList(
                    lm(1, Moves.CHARGE),
                    lm(1, Moves.FLAMMECHE),
                    lm(7, Moves.LANCE_FLAMMES),
                    lm(10, Moves.VIVE_ATTAQUE)));

    public static final Species AQUOISE = new Species("Aquoise", Type.EAU,
            50, 50, 55, 45, new Color(0.25f, 0.55f, 0.95f, 1f),
            Arrays.asList(
                    lm(1, Moves.CHARGE),
                    lm(1, Moves.PISTOLET_O),
                    lm(8, Moves.HYDROCANON)));

    public static final Species FLORCHID = new Species("Florchid", Type.PLANTE,
            50, 55, 50, 45, new Color(0.30f, 0.75f, 0.35f, 1f),
            Arrays.asList(
                    lm(1, Moves.CHARGE),
                    lm(1, Moves.FOUET_LIANES),
                    lm(8, Moves.TRANCHHERBE)));

    public static final Species VOLTIBELL = new Species("Voltibell", Type.ELECTRIK,
            40, 55, 40, 70, new Color(0.95f, 0.85f, 0.15f, 1f),
            Arrays.asList(
                    lm(1, Moves.CHARGE),
                    lm(1, Moves.ECLAIR),
                    lm(9, Moves.TONNERRE)));

    public static final Species RATIBELLE = new Species("Ratibelle", Type.NORMAL,
            38, 48, 38, 60, new Color(0.65f, 0.55f, 0.45f, 1f),
            Arrays.asList(
                    lm(1, Moves.CHARGE),
                    lm(5, Moves.VIVE_ATTAQUE)));

    /** Especes que l'on peut rencontrer dans les hautes herbes. */
    private static final Species[] WILD_POOL = {
            RATIBELLE, RATIBELLE, RATIBELLE, VOLTIBELL, FLORCHID
    };

    private static Species.LevelMove lm(int level, Move move) {
        return new Species.LevelMove(level, move);
    }

    /** Cree un monstre sauvage aleatoire (niveau 3 a 6). */
    public static Monster randomWild() {
        Species s = WILD_POOL[RNG.nextInt(WILD_POOL.length)];
        int level = 3 + RNG.nextInt(4);
        return new Monster(s, level);
    }

    public static List<Species> starters() {
        return Arrays.asList(FLARAZE, AQUOISE, FLORCHID);
    }

    private Pokedex() {
    }
}
