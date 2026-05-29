package com.pokegdx.model;

/** Catalogue des capacites disponibles dans le jeu. */
public final class Moves {
    public static final Move CHARGE        = new Move("Charge",        Type.NORMAL,   40, 100, 35);
    public static final Move VIVE_ATTAQUE  = new Move("Vive-Attaque",  Type.NORMAL,   40, 100, 30);
    public static final Move FLAMMECHE     = new Move("Flammeche",     Type.FEU,      40, 100, 25);
    public static final Move LANCE_FLAMMES = new Move("Lance-Flammes", Type.FEU,      70,  95, 15);
    public static final Move PISTOLET_O    = new Move("Pistolet a O",  Type.EAU,      40, 100, 25);
    public static final Move HYDROCANON    = new Move("Hydrocanon",    Type.EAU,      75,  90, 10);
    public static final Move FOUET_LIANES  = new Move("Fouet Lianes",  Type.PLANTE,   45, 100, 25);
    public static final Move TRANCHHERBE   = new Move("Tranch'Herbe",  Type.PLANTE,   55,  95, 20);
    public static final Move ECLAIR        = new Move("Eclair",        Type.ELECTRIK, 40, 100, 30);
    public static final Move TONNERRE      = new Move("Tonnerre",      Type.ELECTRIK, 75,  90, 10);

    private Moves() {
    }
}
