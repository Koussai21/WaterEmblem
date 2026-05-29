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
import com.pokegdx.model.Pokedex;

import java.util.Random;

/** La carte du monde : on s'y deplace au clavier et on rencontre des monstres dans les hautes herbes. */
public class WorldScreen implements Screen {

    private static final int TILE = 32;
    private static final int COLS = 25;
    private static final int ROWS = 15;
    private static final float WORLD_W = COLS * TILE;
    private static final float WORLD_H = ROWS * TILE;

    // Types de tuiles.
    private static final int GROUND = 0;
    private static final int GRASS = 1;  // hautes herbes : rencontres
    private static final int TREE = 2;   // obstacle
    private static final int WATER = 3;  // obstacle
    private static final int PATH = 4;

    private final PokeGame game;
    private final Viewport viewport;
    private final OrthographicCamera camera;
    private final int[][] map = new int[ROWS][COLS];
    private final Random rng = new Random();

    private int playerCol;
    private int playerRow;

    public WorldScreen(PokeGame game) {
        this.game = game;
        this.camera = new OrthographicCamera();
        this.viewport = new FitViewport(WORLD_W, WORLD_H, camera);
        buildMap();
        playerCol = COLS / 2;
        playerRow = ROWS / 2;
    }

    private void buildMap() {
        for (int r = 0; r < ROWS; r++) {
            for (int c = 0; c < COLS; c++) {
                map[r][c] = GROUND;
            }
        }
        // Bordure d'arbres.
        for (int c = 0; c < COLS; c++) {
            map[0][c] = TREE;
            map[ROWS - 1][c] = TREE;
        }
        for (int r = 0; r < ROWS; r++) {
            map[r][0] = TREE;
            map[r][COLS - 1] = TREE;
        }
        // Zone de hautes herbes en haut a gauche.
        for (int r = 2; r <= 5; r++) {
            for (int c = 2; c <= 8; c++) {
                map[r][c] = GRASS;
            }
        }
        // Etang en bas a droite.
        for (int r = 9; r <= 12; r++) {
            for (int c = 16; c <= 21; c++) {
                map[r][c] = WATER;
            }
        }
        // Petit bosquet.
        map[4][15] = TREE;
        map[5][15] = TREE;
        map[6][15] = TREE;
        // Chemin horizontal.
        for (int c = 1; c < COLS - 1; c++) {
            if (map[ROWS / 2][c] == GROUND) {
                map[ROWS / 2][c] = PATH;
            }
        }
    }

    private boolean passable(int row, int col) {
        if (row < 0 || row >= ROWS || col < 0 || col >= COLS) {
            return false;
        }
        int t = map[row][col];
        return t != TREE && t != WATER;
    }

    private void handleInput() {
        int dr = 0;
        int dc = 0;
        if (Gdx.input.isKeyJustPressed(Input.Keys.UP) || Gdx.input.isKeyJustPressed(Input.Keys.Z)) {
            dr = -1;
        } else if (Gdx.input.isKeyJustPressed(Input.Keys.DOWN) || Gdx.input.isKeyJustPressed(Input.Keys.S)) {
            dr = 1;
        } else if (Gdx.input.isKeyJustPressed(Input.Keys.LEFT) || Gdx.input.isKeyJustPressed(Input.Keys.Q)) {
            dc = -1;
        } else if (Gdx.input.isKeyJustPressed(Input.Keys.RIGHT) || Gdx.input.isKeyJustPressed(Input.Keys.D)) {
            dc = 1;
        }
        if (dr == 0 && dc == 0) {
            return;
        }
        int nr = playerRow + dr;
        int nc = playerCol + dc;
        if (passable(nr, nc)) {
            playerRow = nr;
            playerCol = nc;
            // Rencontre possible dans les hautes herbes.
            if (map[playerRow][playerCol] == GRASS && rng.nextFloat() < 0.22f) {
                game.startBattle(Pokedex.randomWild());
            }
        }
    }

    private float screenX(int col) {
        return col * TILE;
    }

    private float screenY(int row) {
        // La rangee 0 est en haut de l'ecran.
        return (ROWS - 1 - row) * TILE;
    }

    @Override
    public void render(float delta) {
        handleInput();

        ScreenUtils.clear(0.1f, 0.1f, 0.12f, 1f);
        camera.update();

        ShapeRenderer sr = game.shapes;
        sr.setProjectionMatrix(camera.combined);
        sr.begin(ShapeRenderer.ShapeType.Filled);
        for (int r = 0; r < ROWS; r++) {
            for (int c = 0; c < COLS; c++) {
                sr.setColor(tileColor(map[r][c]));
                sr.rect(screenX(c), screenY(r), TILE - 1, TILE - 1);
            }
        }
        // Le joueur (carre rouge).
        sr.setColor(0.9f, 0.2f, 0.2f, 1f);
        sr.rect(screenX(playerCol) + 6, screenY(playerRow) + 6, TILE - 13, TILE - 13);
        sr.end();

        // HUD.
        game.batch.setProjectionMatrix(camera.combined);
        game.batch.begin();
        game.font.setColor(Color.WHITE);
        game.font.draw(game.batch,
                "Fleches/ZQSD : se deplacer   |   Hautes herbes (vert clair) = rencontres",
                10, WORLD_H - 8);
        game.font.draw(game.batch,
                "Equipe : " + teamSummary(), 10, 22);
        game.batch.end();
    }

    private String teamSummary() {
        StringBuilder sb = new StringBuilder();
        for (int i = 0; i < game.party.size(); i++) {
            if (i > 0) {
                sb.append("  ");
            }
            sb.append(game.party.get(i).name())
              .append(" N.").append(game.party.get(i).level)
              .append(" (").append(game.party.get(i).hp)
              .append("/").append(game.party.get(i).maxHp).append(")");
        }
        return sb.toString();
    }

    private Color tileColor(int type) {
        switch (type) {
            case GRASS:
                return new Color(0.45f, 0.85f, 0.40f, 1f);
            case TREE:
                return new Color(0.12f, 0.35f, 0.15f, 1f);
            case WATER:
                return new Color(0.25f, 0.45f, 0.85f, 1f);
            case PATH:
                return new Color(0.80f, 0.72f, 0.50f, 1f);
            case GROUND:
            default:
                return new Color(0.35f, 0.62f, 0.32f, 1f);
        }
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
