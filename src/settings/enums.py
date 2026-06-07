"""
enums.py — Enumerazioni di gioco: GameState, TileType, EntityType.
"""


class GameState:
    MENU         = "menu"
    PLAYING      = "playing"
    PAUSED       = "paused"
    GAME_OVER    = "game_over"
    WORLD_CLEAR  = "world_clear"
    TIME_UP      = "time_up"
    TRANSITION   = "transition"
    LEVEL_SELECT = "level_select"
    OPTIONS      = "options"


class TileType:
    EMPTY          = 0
    GROUND         = 1
    BRICK          = 2
    QUESTION       = 3
    PIPE_TOP_L     = 4
    PIPE_TOP_R     = 5
    PIPE_BODY_L    = 6
    PIPE_BODY_R    = 7
    SOLID          = 8
    COIN_BLOCK     = 9
    MUSHROOM_BLOCK = 10
    CASTLE         = 11
    FLAGPOLE       = 12


class EntityType:
    # Powerup / collezionabili
    COIN             = "coin"
    MUSHROOM         = "mushroom"
    MUSHROOM_1UP     = "mushroom_1up"
    FIRE_FLOWER      = "fire_flower"
    STAR             = "star"
    # Nemici base
    GOOMBA           = "goomba"
    KOOPA_GREEN      = "koopa_green"
    KOOPA_RED        = "koopa_red"
    PIRANHA          = "piranha"
    # Nemici avanzati
    SPINY            = "spiny"
    CHEEP_CHEEP      = "cheep_cheep"
    CHEEP_CHEEP_GREEN = "cheep_cheep_green"
    BLOOPER          = "blooper"
    PARATROOPA_GREEN = "paratroopa_green"
    PARATROOPA_RED   = "paratroopa_red"
    BULLET_BILL      = "bullet_bill"
    BOWSER           = "bowser"
    CANNON           = "cannon"
