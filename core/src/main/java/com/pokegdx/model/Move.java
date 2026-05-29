package com.pokegdx.model;

/** Une capacite (attaque) avec son type, sa puissance, sa precision et ses PP. */
public class Move {
    public final String name;
    public final Type type;
    public final int power;
    public final int accuracy; // sur 100
    public final int maxPp;
    public int pp;

    public Move(String name, Type type, int power, int accuracy, int maxPp) {
        this.name = name;
        this.type = type;
        this.power = power;
        this.accuracy = accuracy;
        this.maxPp = maxPp;
        this.pp = maxPp;
    }

    /** Chaque monstre possede sa propre instance (PP independants). */
    public Move copy() {
        return new Move(name, type, power, accuracy, maxPp);
    }
}
