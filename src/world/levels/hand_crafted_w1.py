"""
world_1.py — Dati dei livelli del Mondo 1 (hand-crafted).
"""
from ...settings import EntityType
from ._builder import make_level, GROUND_ROW

WORLD_1_1 = make_level(
    world=1, level=1,
    tile_rows=[
        "                                                                                                                                                                                                 ",  # 0
        "                                                                                                                                                                                                 ",  # 1
        "                                                                                                                                                                                              F  ",  # 2
        "                                                                                                                                                                                                 ",  # 3
        "              ????                                        B?BB?                      ????                                  BB?BB                                                                 ",  # 4
        "                                           ?                                                                                                                                                     ",  # 5
        "                                                                                                         BBBB                    ?         BBBB                                              G   ",  # 6
        "                                                                                                                                                                                            GG   ",  # 7
        "                                                                                                                                                                                           GGG   ",  # 8
        "                                                                                                                                                                                          GGGG   ",  # 9
        "                                                                                                                                                                                         GGGGG   ",  # 10
        "                  P                              P  P                           PP                                P                         PP                                       P  GGGGGG   ",  # 11
        "                  P                              P  P                           PP                                P                         PP                                       P GGGGGGG   ",  # 12
        "GGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGG  GGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGG  ",  # 13
        "GGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGG  GGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGG  ",  # 14
    ],
    entities=[
        {"type": EntityType.GOOMBA,      "col": 22,  "row": GROUND_ROW - 1},
        {"type": EntityType.GOOMBA,      "col": 24,  "row": GROUND_ROW - 1},
        {"type": EntityType.GOOMBA,      "col": 55,  "row": GROUND_ROW - 1},
        {"type": EntityType.GOOMBA,      "col": 57,  "row": GROUND_ROW - 1},
        {"type": EntityType.KOOPA_GREEN, "col": 35,  "row": GROUND_ROW - 1},
        {"type": EntityType.GOOMBA,      "col": 78,  "row": GROUND_ROW - 1},
        {"type": EntityType.GOOMBA,      "col": 80,  "row": GROUND_ROW - 1},
        {"type": EntityType.KOOPA_GREEN, "col": 100, "row": GROUND_ROW - 1},
        {"type": EntityType.GOOMBA,      "col": 120, "row": GROUND_ROW - 1},
        {"type": EntityType.GOOMBA,      "col": 122, "row": GROUND_ROW - 1},
        {"type": EntityType.PIRANHA,     "col": 46,  "row": GROUND_ROW - 2, "pipe_y": GROUND_ROW - 2},
        {"type": EntityType.PIRANHA,     "col": 88,  "row": GROUND_ROW - 2, "pipe_y": GROUND_ROW - 2},
        {"type": EntityType.COIN,        "col": 93,  "row": 8},
    ],
    specials=[
        {"col": 14, "row": 4, "contains": EntityType.COIN},
        {"col": 15, "row": 4, "contains": EntityType.MUSHROOM},
        {"col": 16, "row": 4, "contains": EntityType.COIN},
        {"col": 17, "row": 4, "contains": EntityType.COIN},
        {"col": 22, "row": 5, "contains": EntityType.MUSHROOM},
        {"col": 57, "row": 4, "contains": EntityType.COIN},
        {"col": 79, "row": 4, "contains": EntityType.STAR},
    ],
    warp_pipes=[
        {"col": 18, "world": 1, "level": 2, "dest_col": 2},
    ],
    music="theme_overworld",
)

WORLD_1_2 = make_level(
    world=1, level=2,
    tile_rows=[
        "CCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCC",
        "C                                                                                                                                                                       C",
        "C                                                                                                                                                               F       C",
        "C                  B   BBB                                  B?B                                   ????                                                                  C",
        "C                                                                                                                                                                       C",
        "C        ?                              ?                                                                                                                               C",
        "C                                                                        BBBBBB                                                                                         C",
        "C                                                                                                                                                                       C",
        "C                                                                                                                                                                       C",
        "C  P                              P                    P                                    P                   P                                                   P   C",
        "C  P                              P                    P                                    P                   P                                                   P   C",
        "C  P                              P                    P                                    P                   P                                                   P   C",
        "CGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGC",
        "CGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGC",
        "CCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCC",
    ],
    entities=[
        {"type": EntityType.GOOMBA,      "col": 10, "row": 11},
        {"type": EntityType.GOOMBA,      "col": 15, "row": 11},
        {"type": EntityType.KOOPA_GREEN, "col": 35, "row": 11},
        {"type": EntityType.GOOMBA,      "col": 60, "row": 11},
        {"type": EntityType.GOOMBA,      "col": 62, "row": 11},
        {"type": EntityType.PIRANHA,     "col": 3,  "row": 9, "pipe_y": 9},
        {"type": EntityType.PIRANHA,     "col": 33, "row": 9, "pipe_y": 9},
    ],
    specials=[
        {"col": 18, "row": 3, "contains": EntityType.COIN},
        {"col": 21, "row": 3, "contains": EntityType.MUSHROOM},
        {"col": 22, "row": 3, "contains": EntityType.COIN},
        {"col": 7,  "row": 5, "contains": EntityType.MUSHROOM_1UP},
    ],
    music="theme_underground",
    time=300,
)

WORLD_1_3 = make_level(
    world=1, level=3,
    tile_rows=[
        "                                                                         F  ",
        "                                                                         |  ",
        "                                                                         |  ",
        "                                                                         |  ",
        "        BBB         BBB         BBB                                      |  ",
        "   ?         ?                                                           |  ",
        "                                         BBBBB                          |  ",
        "                                                                         |  ",
        "         GGGGG         GGGGG        GGGGG                               |  ",
        "                                                                         |  ",
        "                                                                         |  ",
        "      GGGGG         GGGGG         GGGGG                                 |  ",
        "                                                                         |  ",
        "GGGGGGG      GGGGGGGG      GGGGGGG      GGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGG",
        "GGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGG",
    ],
    entities=[
        {"type": EntityType.KOOPA_RED, "col": 12, "row": 7},
        {"type": EntityType.KOOPA_RED, "col": 25, "row": 7},
        {"type": EntityType.GOOMBA,    "col": 40, "row": 12},
        {"type": EntityType.GOOMBA,    "col": 42, "row": 12},
    ],
    specials=[
        {"col": 3, "row": 5, "contains": EntityType.MUSHROOM},
        {"col": 7, "row": 5, "contains": EntityType.COIN},
    ],
    music="theme_overworld",
    time=300,
)

WORLD_1_4 = make_level(
    world=1, level=4,
    tile_rows=[
        "CCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCC",
        "C                                                                                C",
        "C                                                                                C",
        "C                                                                                C",
        "C    B?B                       B?B                                               C",
        "C                                                        BBBB    B               C",
        "C                                                                                C",
        "C                                                                                C",
        "C                                                                                C",
        "C                                                                                C",
        "C                                                   GGGGGG      A                C",
        "C  PP                    PP       PP                             NNNNNNNN        C",
        "CGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGC",
        "CGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGC",
        "CCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCC",
    ],
    entities=[
        {"type": EntityType.GOOMBA,    "col": 10, "row": 11},
        {"type": EntityType.GOOMBA,    "col": 12, "row": 11},
        {"type": EntityType.KOOPA_RED, "col": 30, "row": 11},
        {"type": EntityType.SPINY,     "col": 45, "row": 11},
        {"type": EntityType.SPINY,     "col": 47, "row": 11},
        {"type": EntityType.GOOMBA,    "col": 55, "row": 11},
        {"type": EntityType.GOOMBA,    "col": 57, "row": 11},
        {"type": EntityType.PIRANHA,   "col": 3,  "row": 10, "pipe_y": 10},
        {"type": EntityType.PIRANHA,   "col": 27, "row": 10, "pipe_y": 10},
        {"type": EntityType.BOWSER,    "col": 72, "row": 11, "direction": -1},
    ],
    specials=[
        {"col": 4,  "row": 4, "contains": EntityType.MUSHROOM},
        {"col": 5,  "row": 4, "contains": EntityType.COIN},
        {"col": 6,  "row": 4, "contains": EntityType.FIRE_FLOWER},
        {"col": 22, "row": 4, "contains": EntityType.STAR},
    ],
    music="theme_castle",
    time=300,
)
