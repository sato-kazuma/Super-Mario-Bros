# Super Mario Bros — Python Edition

Remake in Python/Pygame del classico Super Mario Bros per NES.

## Avvio

```bash
python main.py
---

## Struttura del progetto

```
SuperMario/
├── main.py                          ← Entry point
├── run.bat                          ← Avvio rapido su Windows
├── requirements.txt
├── assets/
│   ├── audio/
│   │   ├── music/                   ← BGM (.ogg)
│   │   └── sfx/                     ← Sound effects divisi per categoria
│   │       ├── enemies/             ← stomp, shell, bowser
│   │       ├── player/              ← jump, die, damage, gameover
│   │       ├── powerups/            ← mushroom, coin, 1up, star, spring, vine
│   │       └── world/               ← brick, pipe, flag, powerup-emerge, pausa
│   ├── backgrounds/                 ← Sfondi per livello
│   ├── fonts/                       ← PressStartK.ttf
│   ├── levels/                      ← GIF NES originali (usate da gif_to_level.py)
│   ├── source/                      ← PNG sorgente (menu/options)
│   ├── sprites/                     ← Spritesheet (characters, blocks, items, misc)
│   └── ui/                          ← Banner titolo, gameover
├── src/
│   ├── settings.py                  ← Costanti globali + coordinate sprite
│   ├── core/
│   │   ├── game.py                  ← GameManager: macchina a stati principale
│   │   ├── screen_manager.py        ← Scaling letterbox, fullscreen
│   │   ├── asset_manager.py         ← Singleton: carica e cachea sprite
│   │   ├── audio_manager.py         ← Singleton: musica BGM e SFX
│   │   ├── physics.py               ← Gravità, collisioni AABB
│   │   ├── camera.py                ← Camera che segue Mario
│   │   ├── input_handler.py         ← Input tastiera astratto
│   │   └── debug_logger.py          ← Log su console e debug.log
│   ├── entities/
│   │   ├── base_entity.py           ← BaseEntity + AnimationState
│   │   ├── mario.py                 ← Mario: stati, combo score, fisica
│   │   ├── enemies/
│   │   │   ├── goomba.py
│   │   │   ├── koopa_troopa.py      ← verde/rosso + guscio
│   │   │   └── piranha_plant.py
│   │   └── items/
│   │       ├── coin.py
│   │       ├── mushroom.py          ← Mushroom + Mushroom1UP
│   │       ├── fire_flower.py
│   │       ├── star.py
│   │       ├── fireball.py
│   │       ├── floating_text.py     ← Testo punteggio galleggiante
│   │       └── star_burst.py        ← Esplosione alla morte nemico
│   ├── world/
│   │   ├── level_data.py            ← Tilemap + entità di tutti i livelli
│   │   ├── level_manager.py         ← Carica, aggiorna, disegna il livello
│   │   ├── level_encoder.py         ← Converte GIF NES → tile_rows[]
│   │   └── tiles.py                 ← Ground, Brick, Question, Pipe, FlagPole
│   └── ui/
│       ├── hud.py                   ← HUD in-game (punteggio, vite, tempo)
│       └── screens.py               ← Menu, Options, LevelSelect, Pausa
└── tools/
    └── gif_to_level.py              ← CLI per convertire GIF NES in codice livello
```

---

## Controlli

| Tasto | Azione |
|-------|--------|
| ← → | Muovi Mario |
| Z / Spazio | Salta (tieni premuto = salto più alto) |
| Shift | Corri |
| X | Spara (solo Fire Mario, max 2 sfere attive) |
| ESC | Pausa |
| M | Muto audio |
| F5 | Reset globale → Menu |

---

## Meccaniche di gioco

### Stati di Mario

| Stato | Ottenuto con | Perso con |
|-------|-------------|-----------|
| Small | Inizio / morte | — |
| Big | Fungo rosso | Colpo nemico |
| Fire | Fiore di fuoco | Colpo nemico |

### Combo Score

Ogni kill (stomp, fireball, guscio), moneta raccolta o powerup già attivo avanza la combo:

```
Hit 1  → +100
Hit 2  → +200
Hit 3  → +400
Hit 4  → +600
Hit 5  → +800
Hit 6  → +1000 → 1UP! → ricomincia da +100
```

La combo si azzera se passano ~1.5 secondi senza un nuovo hit.

### Flagpole (fine livello)

Toccare il palo completa il livello con punti proporzionali all'altezza di Mario. Toccare la pallina in cima (ultimo 10%) dà anche +1 vita.

### Koopa e guscio

1. **Stomp 1**: il Koopa si ritira nel guscio (fermo).
2. **Stomp 2 / avvicinarsi**: il guscio scivola a velocità.
3. Il guscio in moto uccide altri nemici (attiva la combo).

### Vite e ripartenza

- Si parte con 3 vite.
- Alla morte si riparte dal livello 1 del mondo corrente (es. muori in 3-3 → riparti da 3-1).
- A 0 vite: Game Over → menu.
- F5: reset globale immediato.

---

## Audio

### Come funziona l'AudioManager

`src/core/audio_manager.py` è un **singleton** — una sola istanza per tutta la sessione.

Al boot (`game.py` chiama `audio_manager.initialize()`):
1. Pygame mixer viene inizializzato (44100 Hz, stereo, buffer 256).
2. Tutti gli sfx in `AUDIO_PATHS` vengono caricati in `self._sounds{}`.
3. La musica BGM viene gestita separatamente con `pygame.mixer.music` (stream, non caricata in RAM).

### Cartelle audio

```
assets/audio/
├── music/          ← BGM: riprodotte in loop con pygame.mixer.music
└── sfx/
    ├── enemies/    ← stomp, shell, bowser fire, bowser dead
    ├── player/     ← jump small/big, die, damage, gameover
    ├── powerups/   ← grow, coin, 1up, star, spring, vine  ← PREVIEW OPZIONI
    └── world/      ← brick, pipe, flag, powerup-emerge, pausa
```

### BGM (musica di sottofondo)

| Chiave | File | Quando |
|--------|------|--------|
| `theme_overworld` | `main_theme.ogg` | Overworld standard |
| `theme_underground` | `underground_level.ogg` | Underground / Underwater |
| `theme_castle` | `bowser_castle.ogg` | Castello |
| `theme_hurry` | `hurry.ogg` | Timer sotto 100 |
| `theme_gameover` | `mario_game_over.mp3` | Game Over |
| `theme_title` | `menu_theme.ogg` | Menu principale |
| `theme_bowser` | `bowser_bossfight_theme.ogg` | Boss Bowser |
| `theme_star` | `bowser_is_defetead.ogg` | Stella invincibilità |
| `theme_win` | `goal_flag_reached.ogg` | Fine livello |

### SFX — tutte le chiavi

| Chiave | File | Cartella |
|--------|------|----------|
| `sfx_jump` | `mario_jump_when_small.ogg` | player/ |
| `sfx_jump_big` | `mario_jump_when_big.mp3` | player/ |
| `sfx_die` | `death_in_a_level.ogg` | player/ |
| `sfx_shrink` | `mario_takes_damage.mp3` | player/ |
| `sfx_fireball` | `fireball_thrown_by_mario.ogg` | player/ |
| `sfx_gameover` | `mario_game_over.mp3` | player/ |
| `sfx_grow` | `mario_takes_mushroom_that_makes_grow.mp3` | **powerups/** |
| `sfx_coin` | `coin_is_picked.ogg` | **powerups/** |
| `sfx_1up` | `1up.ogg` | **powerups/** |
| `sfx_powerup_mushroom` | `mario_takes_mushroom_that_makes_grow.mp3` | **powerups/** |
| `sfx_powerup_flower` | `mario_takes_mushroom_that_makes_grow.mp3` | **powerups/** |
| `sfx_powerup_star` | `star_power_picked_up.mp3` | **powerups/** |
| `sfx_spring` | `spring_sound.mp3` | **powerups/** |
| `sfx_vine` | `vine_grow.mp3` | **powerups/** |
| `sfx_stomp` | `stomp_on_enemy.mp3` | enemies/ |
| `sfx_kick` | `stomp_on_enemy.mp3` | enemies/ |
| `sfx_bowser_dead` | `bowser_is_dead.mp3` | enemies/ |
| `sfx_shell_wall` | `shell_hit_wall.mp3` | enemies/ |
| `sfx_bowser_fire` | `fireball_bowser_when_spitted.mp3` | enemies/ |
| `sfx_brick_bump` | `brick_being_broken.wav` | world/ |
| `sfx_block_destroyed` | `brick_being_broken.wav` | world/ |
| `sfx_pause` | `pause.wav` | world/ |
| `sfx_pipe` | `inside_and_out_of_pipe.ogg` | world/ |
| `sfx_goal_flag` | `goal_flag_reached.ogg` | world/ |
| `sfx_powerup_emerge` | `power_up_emerge_from_block.mp3` | world/ |
| `sfx_princess` | `princess_is_rescued.mp3` | world/ |

### Schermata Opzioni — preview SFX

Quando regoli il volume SFX nelle opzioni (tasto ← / →), viene suonato un suono
di anteprima. Questo suono è scelto casualmente **solo tra i file nella cartella
`assets/audio/sfx/powerups/`** — cioè suoni "positivi" (grow, coin, 1up, star,
spring, vine). Il metodo responsabile è `audio_manager.play_random_sfx()`.

Per aggiungere suoni alla preview: metti il file `.ogg` o `.mp3` in `assets/audio/sfx/powerups/`,
aggiungi una chiave in `AUDIO_PATHS` (es. `"sfx_mio_suono": _s("powerups/mio.ogg")`)
e una voce in `CHARS` dentro `LevelEncoder` se necessario.

---

## Aggiungere un livello

In `src/world/level_data.py`:

```python
WORLD_X_Y = make_level(
    world=X, level=Y,
    tile_rows=[
        "                    F",    # F = flagpole (riga 2 consigliata)
        "              ????     ",
        "GGGGGGGGGGGGGGGGGGGGGGG",  # suolo riga 13
        "GGGGGGGGGGGGGGGGGGGGGGG",  # suolo riga 14
    ],
    entities=[
        {"type": EntityType.GOOMBA,       "col": 5,  "row": 12},
        {"type": EntityType.KOOPA_GREEN,  "col": 10, "row": 12},
    ],
    specials=[
        {"col": 14, "row": 4, "contains": EntityType.MUSHROOM},
    ],
    music="theme_overworld",
    time=400,
)
```

Poi aggiungere `WORLD_X_Y` in `get_level()` in fondo allo stesso file.

**Caratteri tilemap:**

| Char | Tile |
|------|---------------------------------------|
| `G`  | Terreno solido                        |
| `B`  | Mattone (rompibile da Big/Fire Mario) |
| `?`  | Blocco ? con contenuto                |
| `P`  | Tubo (altezza automatica)             |
| `F`  | Flagpole (posizionare a riga 2)       |
| `C`  | Mattone castello                      |
| ` `  | Vuoto / cielo                         |

### Convertire una GIF NES in tilemap

```bash
# Tutto il livello
python tools/gif_to_level.py assets/levels/mario-1-1.gif

# Solo colonne 30-80
python tools/gif_to_level.py assets/levels/mario-1-1.gif 30 80
```

Il tool campiona 5 punti per tile e classifica il colore confrontandolo con la palette NES reale. L'output è pronto per il copia-incolla in `level_data.py`. Nemici, blocchi ? speciali e la bandiera vanno aggiunti a mano.

**Classificazione colori NES usata dal tool:**

| Colore RGB        |              Tile            |
|-------------------|------------------------------|
| `(92, 148, 252)`  | Cielo → spazio vuoto         |
| `(252, 252, 252)` | Nuvola bianca → spazio vuoto |
| `(252, 188, 176)` | Terreno/mattone base         |
| `(200, 76, 12)`   | Mattone scuro                |
| `(252, 152, 56)`  | Mattone chiaro / dettaglio ? |
| `(128, 208, 16)`  | Tubo verde chiaro            |
| `(0, 168, 0)`     | Tubo verde scuro             |
| `(188, 188, 188)` | Castello grigio chiaro       |
| `(104, 104, 104)` | Castello grigio scuro        |

---

## Debug in console

```
[AssetManager] Asset caricati.
[AudioManager] SFX caricati: 25, mancanti: []
[Screen] win=1920x1080 scale=4.50 scaled=1152x1080 offset=(384,0)
[Game] Mario reset → 32,176 lives=2 world=3-1
[Fullscreen] → 1920x1080 (monitor: 1920x1080)
```

Il file `debug.log` nella root viene aggiornato a ogni sessione con gli stessi messaggi.
