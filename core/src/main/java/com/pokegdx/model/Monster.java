package com.pokegdx.model;

import java.util.ArrayList;
import java.util.List;
import java.util.Random;

/** Instance jouable d'un monstre : stats calculees selon le niveau, PV, XP, capacites. */
public class Monster {

    private static final Random RNG = new Random();
    private static final int MAX_LEVEL = 50;

    public final Species species;
    public int level;
    public int xp;

    public int maxHp;
    public int hp;
    public int atk;
    public int def;
    public int spd;

    public final List<Move> moves = new ArrayList<>();

    public Monster(Species species, int level) {
        this.species = species;
        this.level = level;
        recalcStats(true);
        learnInitialMoves();
    }

    public String name() {
        return species.name;
    }

    public Type type() {
        return species.type;
    }

    public boolean isFainted() {
        return hp <= 0;
    }

    public void fullHeal() {
        recalcStats(false);
        hp = maxHp;
        for (Move m : moves) {
            m.pp = m.maxPp;
        }
    }

    public int xpToNext() {
        return 12 + level * 8;
    }

    /** Inflige des degats (borne a 0). */
    public void damage(int amount) {
        hp = Math.max(0, hp - amount);
    }

    /** Choisit une capacite au hasard (utilise par l'IA et les sauvages). */
    public Move randomMove() {
        if (moves.isEmpty()) {
            return Moves.CHARGE.copy();
        }
        return moves.get(RNG.nextInt(moves.size()));
    }

    /**
     * Ajoute de l'XP et retourne les messages produits (niveaux gagnes, capacites apprises).
     */
    public List<String> gainXp(int amount) {
        List<String> log = new ArrayList<>();
        if (level >= MAX_LEVEL) {
            return log;
        }
        xp += amount;
        log.add(name() + " gagne " + amount + " XP.");
        while (xp >= xpToNext() && level < MAX_LEVEL) {
            xp -= xpToNext();
            levelUp(log);
        }
        if (level >= MAX_LEVEL) {
            xp = 0;
        }
        return log;
    }

    private void levelUp(List<String> log) {
        int oldMax = maxHp;
        level++;
        recalcStats(false);
        // Les PV courants augmentent du meme gain que les PV max.
        hp += (maxHp - oldMax);
        log.add("*** " + name() + " passe au niveau " + level + " !");
        // Apprentissage des nouvelles capacites de ce niveau.
        for (Species.LevelMove lm : species.learnset) {
            if (lm.level == level) {
                learnMove(lm.move, log);
            }
        }
    }

    private void learnMove(Move template, List<String> log) {
        for (Move m : moves) {
            if (m.name.equals(template.name)) {
                return; // deja connue
            }
        }
        if (moves.size() >= 4) {
            Move forgotten = moves.remove(0);
            log.add(name() + " oublie " + forgotten.name + "...");
        }
        moves.add(template.copy());
        log.add(">>> " + name() + " apprend " + template.name + " !");
    }

    private void learnInitialMoves() {
        moves.clear();
        // Garde les 4 dernieres capacites disponibles a ce niveau.
        List<Move> available = new ArrayList<>();
        for (Species.LevelMove lm : species.learnset) {
            if (lm.level <= level) {
                available.add(lm.move);
            }
        }
        int start = Math.max(0, available.size() - 4);
        for (int i = start; i < available.size(); i++) {
            moves.add(available.get(i).copy());
        }
        if (moves.isEmpty()) {
            moves.add(Moves.CHARGE.copy());
        }
    }

    private void recalcStats(boolean fullHp) {
        maxHp = species.baseHp * 2 * level / 100 + level + 10;
        atk = species.baseAtk * 2 * level / 100 + 5;
        def = species.baseDef * 2 * level / 100 + 5;
        spd = species.baseSpd * 2 * level / 100 + 5;
        if (fullHp) {
            hp = maxHp;
        } else {
            hp = Math.min(hp, maxHp);
        }
    }
}
