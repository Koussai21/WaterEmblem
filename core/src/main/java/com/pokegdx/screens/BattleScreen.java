package com.pokegdx.screens;

import com.badlogic.gdx.Gdx;
import com.badlogic.gdx.Input;
import com.badlogic.gdx.Screen;
import com.badlogic.gdx.graphics.Color;
import com.badlogic.gdx.graphics.OrthographicCamera;
import com.badlogic.gdx.graphics.glutils.ShapeRenderer;
import com.badlogic.gdx.utils.ScreenUtils;
import com.badlogic.gdx.utils.viewport.FitViewport;
import com.badlogic.gdx.utils.viewport.Viewport;
import com.pokegdx.PokeGame;
import com.pokegdx.model.Monster;
import com.pokegdx.model.Move;

import java.util.ArrayDeque;
import java.util.List;
import java.util.Queue;
import java.util.Random;

/** Combat au tour par tour entre l'equipe du joueur et un monstre sauvage. */
public class BattleScreen implements Screen {

    private static final float W = 800;
    private static final float H = 480;

    private enum Phase { MESSAGE, MENU }

    private final PokeGame game;
    private final Viewport viewport;
    private final OrthographicCamera camera;
    private final Random rng = new Random();

    private Monster player;        // monstre actif du joueur
    private final Monster enemy;   // monstre sauvage

    private Phase phase = Phase.MESSAGE;
    private int menuIndex = 0;

    // File de messages a afficher (avance avec Entree/Espace).
    private final Queue<String> messageQueue = new ArrayDeque<>();
    private String currentMessage;
    private Runnable onMessagesDone;

    public BattleScreen(PokeGame game, Monster wild) {
        this.game = game;
        this.enemy = wild;
        this.player = game.firstHealthy();
        this.camera = new OrthographicCamera();
        this.viewport = new FitViewport(W, H, camera);

        startMessages(() -> phase = Phase.MENU,
                "Un " + enemy.name() + " sauvage apparait !",
                "Go ! " + player.name() + " !");
    }

    // ------------------------------------------------------------------
    // Gestion des messages
    // ------------------------------------------------------------------
    private void startMessages(Runnable after, String... msgs) {
        messageQueue.clear();
        for (String m : msgs) {
            messageQueue.add(m);
        }
        onMessagesDone = after;
        phase = Phase.MESSAGE;
        currentMessage = messageQueue.poll();
    }

    private void advanceMessage() {
        if (!messageQueue.isEmpty()) {
            currentMessage = messageQueue.poll();
        } else {
            currentMessage = null;
            Runnable r = onMessagesDone;
            onMessagesDone = null;
            if (r != null) {
                r.run();
            }
        }
    }

    // ------------------------------------------------------------------
    // Entrees
    // ------------------------------------------------------------------
    private void handleInput() {
        if (phase == Phase.MESSAGE) {
            if (Gdx.input.isKeyJustPressed(Input.Keys.ENTER)
                    || Gdx.input.isKeyJustPressed(Input.Keys.SPACE)) {
                advanceMessage();
            }
        } else if (phase == Phase.MENU) {
            int count = player.moves.size();
            if (Gdx.input.isKeyJustPressed(Input.Keys.RIGHT)) {
                menuIndex = (menuIndex + 1) % count;
            } else if (Gdx.input.isKeyJustPressed(Input.Keys.LEFT)) {
                menuIndex = (menuIndex - 1 + count) % count;
            } else if (Gdx.input.isKeyJustPressed(Input.Keys.DOWN)) {
                menuIndex = (menuIndex + 2) % count;
            } else if (Gdx.input.isKeyJustPressed(Input.Keys.UP)) {
                menuIndex = (menuIndex - 2 + count) % count;
            } else if (Gdx.input.isKeyJustPressed(Input.Keys.ENTER)
                    || Gdx.input.isKeyJustPressed(Input.Keys.SPACE)) {
                executeTurn(player.moves.get(menuIndex));
            } else if (Gdx.input.isKeyJustPressed(Input.Keys.F)) {
                startMessages(() -> game.endBattle(false), "Vous prenez la fuite !");
            }
        }
    }

    // ------------------------------------------------------------------
    // Logique de combat
    // ------------------------------------------------------------------
    private void executeTurn(Move playerMove) {
        java.util.List<String> log = new java.util.ArrayList<>();
        Move enemyMove = enemy.randomMove();

        boolean playerFirst = player.spd >= enemy.spd;
        Monster firstA, firstD, secondA, secondD;
        Move firstM, secondM;
        if (playerFirst) {
            firstA = player; firstD = enemy; firstM = playerMove;
            secondA = enemy; secondD = player; secondM = enemyMove;
        } else {
            firstA = enemy; firstD = player; firstM = enemyMove;
            secondA = player; secondD = enemy; secondM = playerMove;
        }

        performMove(firstA, firstD, firstM, log);
        if (!firstD.isFainted()) {
            performMove(secondA, secondD, secondM, log);
        }

        resolveOutcome(log);
    }

    private void performMove(Monster att, Monster def, Move move, List<String> log) {
        log.add(label(att) + " utilise " + move.name + " !");
        // Verification de la precision.
        if (rng.nextInt(100) >= move.accuracy) {
            log.add("Mais l'attaque echoue !");
            return;
        }
        int dmg = computeDamage(att, def, move);
        def.damage(dmg);

        double eff = move.type.effectivenessAgainst(def.type());
        if (eff > 1.0) {
            log.add("C'est super efficace !");
        } else if (eff < 1.0) {
            log.add("Ce n'est pas tres efficace...");
        }
        if (def.isFainted()) {
            log.add(label(def) + " est K.O. !");
        }
    }

    private int computeDamage(Monster att, Monster def, Move move) {
        double eff = move.type.effectivenessAgainst(def.type());
        double stab = (move.type == att.type()) ? 1.5 : 1.0;
        int base = (((2 * att.level / 5 + 2) * move.power * att.atk / Math.max(1, def.def)) / 50) + 2;
        double rand = 0.85 + rng.nextDouble() * 0.15;
        int dmg = (int) (base * eff * stab * rand);
        return Math.max(1, dmg);
    }

    private void resolveOutcome(List<String> log) {
        if (enemy.isFainted()) {
            int xp = enemy.level * 10 + 5;
            log.addAll(player.gainXp(xp));
            startMessagesList(log, () -> game.endBattle(false));
            return;
        }
        if (player.isFainted()) {
            Monster next = game.firstHealthy();
            if (next == null) {
                log.add("Vous n'avez plus de monstre en etat de combattre...");
                startMessagesList(log, () -> game.endBattle(true));
            } else {
                player = next;
                menuIndex = 0;
                log.add("Go ! " + player.name() + " !");
                startMessagesList(log, () -> phase = Phase.MENU);
            }
            return;
        }
        startMessagesList(log, () -> phase = Phase.MENU);
    }

    private void startMessagesList(List<String> msgs, Runnable after) {
        startMessages(after, msgs.toArray(new String[0]));
    }

    private String label(Monster m) {
        return (m == enemy) ? (m.name() + " sauvage") : m.name();
    }

    // ------------------------------------------------------------------
    // Rendu
    // ------------------------------------------------------------------
    @Override
    public void render(float delta) {
        handleInput();
        ScreenUtils.clear(0.85f, 0.90f, 0.95f, 1f);
        camera.update();

        ShapeRenderer sr = game.shapes;
        sr.setProjectionMatrix(camera.combined);
        sr.begin(ShapeRenderer.ShapeType.Filled);

        // Plateformes.
        sr.setColor(0.7f, 0.78f, 0.55f, 1f);
        sr.rect(470, 300, 230, 40);
        sr.rect(100, 110, 230, 40);

        // Monstre ennemi (haut droite).
        sr.setColor(enemy.species.color);
        sr.rect(520, 330, 120, 90);
        // Monstre du joueur (bas gauche).
        sr.setColor(player.species.color);
        sr.rect(150, 140, 120, 90);

        // Barres de PV.
        drawHpBar(sr, 60, 400, enemy);
        drawHpBar(sr, 460, 210, player);

        // Boite de message / menu en bas.
        sr.setColor(0.15f, 0.18f, 0.25f, 1f);
        sr.rect(0, 0, W, 140);
        sr.setColor(0.95f, 0.95f, 0.98f, 1f);
        sr.rect(8, 8, W - 16, 124);
        sr.setColor(0.15f, 0.18f, 0.25f, 1f);
        sr.rect(14, 14, W - 28, 112);
        sr.end();

        // Textes.
        game.batch.setProjectionMatrix(camera.combined);
        game.batch.begin();

        // Etiquettes des monstres.
        game.font.setColor(Color.BLACK);
        game.font.draw(game.batch, enemy.name() + "  N." + enemy.level, 60, 440);
        game.font.draw(game.batch, player.name() + "  N." + player.level, 460, 250);
        game.font.draw(game.batch, "PV " + enemy.hp + "/" + enemy.maxHp, 200, 418);
        game.font.draw(game.batch, "PV " + player.hp + "/" + player.maxHp, 600, 228);

        game.font.setColor(Color.WHITE);
        if (phase == Phase.MENU) {
            drawMenu();
        } else if (currentMessage != null) {
            game.font.draw(game.batch, currentMessage, 30, 90);
            game.font.draw(game.batch, "[Entree]", W - 110, 34);
        }
        game.batch.end();
    }

    private void drawMenu() {
        game.font.draw(game.batch, "Que doit faire " + player.name() + " ?", 30, 118);
        float[] xs = {40, 320};
        float[] ys = {78, 48};
        for (int i = 0; i < player.moves.size(); i++) {
            Move m = player.moves.get(i);
            float x = xs[i % 2];
            float y = ys[i / 2];
            String prefix = (i == menuIndex) ? "> " : "  ";
            game.font.setColor(i == menuIndex ? Color.YELLOW : Color.WHITE);
            game.font.draw(game.batch,
                    prefix + m.name + " (" + m.type + ")  PP " + m.pp + "/" + m.maxPp,
                    x, y);
        }
        game.font.setColor(Color.WHITE);
        game.font.draw(game.batch, "F : Fuir", W - 150, 118);
    }

    private void drawHpBar(ShapeRenderer sr, float x, float y, Monster m) {
        float width = 180;
        float ratio = Math.max(0f, (float) m.hp / m.maxHp);
        sr.setColor(0.2f, 0.2f, 0.2f, 1f);
        sr.rect(x - 2, y - 2, width + 4, 16);
        sr.setColor(0.8f, 0.8f, 0.8f, 1f);
        sr.rect(x, y, width, 12);
        if (ratio > 0.5f) {
            sr.setColor(0.2f, 0.8f, 0.2f, 1f);
        } else if (ratio > 0.2f) {
            sr.setColor(0.9f, 0.8f, 0.1f, 1f);
        } else {
            sr.setColor(0.9f, 0.2f, 0.2f, 1f);
        }
        sr.rect(x, y, width * ratio, 12);
    }

    @Override
    public void resize(int width, int height) {
        viewport.update(width, height, true);
    }

    @Override public void show() { }
    @Override public void hide() { }
    @Override public void pause() { }
    @Override public void resume() { }
    @Override public void dispose() { }
}
