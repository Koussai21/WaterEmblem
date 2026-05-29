package com.pokegdx;

import com.badlogic.gdx.Game;
import com.badlogic.gdx.graphics.g2d.BitmapFont;
import com.badlogic.gdx.graphics.g2d.SpriteBatch;
import com.badlogic.gdx.graphics.glutils.ShapeRenderer;
import com.pokegdx.model.Monster;
import com.pokegdx.model.Pokedex;
import com.pokegdx.screens.BattleScreen;
import com.pokegdx.screens.WorldScreen;

import java.util.ArrayList;
import java.util.List;

/** Point d'entree du jeu. Detient les ressources partagees et l'equipe du joueur. */
public class PokeGame extends Game {

    public SpriteBatch batch;
    public ShapeRenderer shapes;
    public BitmapFont font;

    public final List<Monster> party = new ArrayList<>();
    private WorldScreen worldScreen;

    @Override
    public void create() {
        batch = new SpriteBatch();
        shapes = new ShapeRenderer();
        font = new BitmapFont();
        font.getData().setScale(1.1f);

        // Equipe de depart.
        party.add(new Monster(Pokedex.FLARAZE, 5));
        party.add(new Monster(Pokedex.AQUOISE, 5));

        worldScreen = new WorldScreen(this);
        setScreen(worldScreen);
    }

    /** Premier monstre encore en etat de combattre, ou null. */
    public Monster firstHealthy() {
        for (Monster m : party) {
            if (!m.isFainted()) {
                return m;
            }
        }
        return null;
    }

    public void startBattle(Monster wild) {
        setScreen(new BattleScreen(this, wild));
    }

    /** Retour a la carte ; si defaite, toute l'equipe est soignee. */
    public void endBattle(boolean defeated) {
        if (defeated) {
            for (Monster m : party) {
                m.fullHeal();
            }
        }
        setScreen(worldScreen);
    }

    @Override
    public void dispose() {
        if (getScreen() != null) {
            getScreen().hide();
        }
        if (worldScreen != null) {
            worldScreen.dispose();
        }
        batch.dispose();
        shapes.dispose();
        font.dispose();
    }
}
