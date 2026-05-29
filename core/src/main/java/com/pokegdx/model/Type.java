package com.pokegdx.model;

/** Les types elementaires et leur table d'efficacite (facon Pokemon, simplifiee). */
public enum Type {
    NORMAL, FEU, EAU, PLANTE, ELECTRIK;

    /** Multiplicateur de degats de ce type (attaquant) contre un type defenseur. */
    public double effectivenessAgainst(Type def) {
        switch (this) {
            case FEU:
                if (def == PLANTE) return 2.0;
                if (def == EAU || def == FEU) return 0.5;
                return 1.0;
            case EAU:
                if (def == FEU) return 2.0;
                if (def == EAU || def == PLANTE) return 0.5;
                return 1.0;
            case PLANTE:
                if (def == EAU) return 2.0;
                if (def == FEU || def == PLANTE || def == ELECTRIK) return 0.5;
                return 1.0;
            case ELECTRIK:
                if (def == EAU) return 2.0;
                if (def == PLANTE || def == ELECTRIK) return 0.5;
                return 1.0;
            case NORMAL:
            default:
                return 1.0;
        }
    }
}
