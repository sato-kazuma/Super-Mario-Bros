"""
constants.py — Costanti numeriche: schermo, tile, fisica, gameplay, colori.
"""

# ---------------------------------------------------------------------------
# Schermo
# ---------------------------------------------------------------------------
BASE_WIDTH    = 256
BASE_HEIGHT   = 240
ASPECT_RATIO  = BASE_WIDTH / BASE_HEIGHT
MIN_SCALE     = 1
MAX_SCALE     = 8
DEFAULT_WINDOW_WIDTH  = 1024
DEFAULT_WINDOW_HEIGHT = 768
FPS           = 60
WINDOW_TITLE  = "Super Mario Bros — Python Edition"

# ---------------------------------------------------------------------------
# Tile
# ---------------------------------------------------------------------------
TILE_SIZE    = 16
SPRITE_SIZE  = 16

# ---------------------------------------------------------------------------
# Fisica
# ---------------------------------------------------------------------------
GRAVITY          = 0.5
MAX_FALL_SPEED   = 10.0
JUMP_FORCE       = -9.0
MARIO_WALK_SPEED = 2.0
MARIO_RUN_SPEED  = 3.5
MARIO_FRICTION   = 0.85
ENEMY_WALK_SPEED = 1.0
SHELL_KICK_SPEED = 6.0

# ---------------------------------------------------------------------------
# Gameplay
# ---------------------------------------------------------------------------
MARIO_START_LIVES       = 3
MARIO_INVINCIBLE_FRAMES = 38
LEVEL_TIME              = 400

SCORE_GOOMBA_STOMP  = 100
SCORE_KOOPA_STOMP   = 100
SCORE_KOOPA_SHELL   = 200
SCORE_COIN          = 200
SCORE_MUSHROOM      = 1000
SCORE_STAR          = 1000
SCORE_FLAGPOLE_BASE = 100

# ---------------------------------------------------------------------------
# Colori
# ---------------------------------------------------------------------------
COLOR_SKY         = (92, 148, 252)
COLOR_SKY_NIGHT   = (0,   0,  80)
COLOR_SKY_UNDER   = (0,   0,   0)
COLOR_BLACK       = (0,   0,   0)
COLOR_WHITE       = (255, 255, 255)
COLOR_RED         = (255,   0,   0)
COLOR_MARIO_RED   = (188,   0,   0)
COLOR_HUD_BG      = (0,   0,   0)
COLOR_TRANSPARENT = (255,   0, 255)
