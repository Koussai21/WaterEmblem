package com.pokegdx.model;

import com.badlogic.gdx.graphics.Color;

import java.util.List;

/** Une espece de monstre : stats de base, type, couleur et capacites apprises. */
public class Species {
    public final String name;
    public final Type type;
    public final int baseHp;
    public final int baseAtk;
    public final int baseDef;
    public final int baseSpd;
    public final Color color;
    public final List<LevelMove> learnset;

    public Species(String name, Type type, int baseHp, int baseAtk, int baseDef,
                   int baseSpd, Color color, List<LevelMove> learnset) {
        this.name = name;
        this.type = type;
        this.baseHp = baseHp;
        this.baseAtk = baseAtk;
        this.baseDef = baseDef;
        this.baseSpd = baseSpd;
        this.color = color;
        this.learnset = learnset;
    }

    /** Capacite apprise a un niveau donne. */
    public static class LevelMove {
        public final int level;
        public final Move move;

        public LevelMove(int level, Move move) {
            this.level = level;
            this.move = move;
        }
    }
}
