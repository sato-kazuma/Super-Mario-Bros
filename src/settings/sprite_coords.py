"""
sprite_coords.py — Coordinate sprite sugli spritesheet legacy.
Usate dall'AssetManager come fallback quando i PNG individuali non esistono.
"""

MARIO_SMALL_SPRITES = {
    "stand_r": (0,   0, 16, 16),
    "walk1_r": (16,  0, 16, 16),
    "walk2_r": (32,  0, 16, 16),
    "run_r":   (48,  0, 16, 16),
    "skid_r":  (64,  0, 16, 16),
    "jump_r":  (80,  0, 16, 16),
    "die":     (96,  0, 16, 16),
}

MARIO_BIG_SPRITES = {
    "stand_r": (0,   32, 16, 32),
    "walk1_r": (16,  32, 16, 32),
    "walk2_r": (32,  32, 16, 32),
    "run_r":   (48,  32, 16, 32),
    "skid_r":  (64,  32, 16, 32),
    "jump_r":  (80,  32, 16, 32),
    "duck_r":  (96,  32, 16, 16),
    "trans":   (112, 32, 16, 32),
}

MARIO_FIRE_SPRITES = {
    "stand_r": (0,   64, 16, 32),
    "walk1_r": (16,  64, 16, 32),
    "walk2_r": (32,  64, 16, 32),
    "run_r":   (48,  64, 16, 32),
    "jump_r":  (80,  64, 16, 32),
    "throw_r": (96,  64, 16, 32),
}

GOOMBA_SPRITES = {
    "squished": (11*16, 11*16, 16, 16),
    "walk1":    (12*16, 11*16, 16, 16),
    "walk2":    (13*16, 11*16, 16, 16),
}

KOOPA_GREEN_SPRITES = {
    "shell":       (5*16, 12*16, 16, 16),
    "shell_spin1": (5*16, 12*16, 16, 16),
    "shell_spin2": (8*16, 12*16, 16, 16),
    "walk1":       (6*16, 12*16, 16, 16),
    "walk2":       (7*16, 12*16, 16, 16),
    "walk1_r":     (6*16, 12*16, 16, 16),
    "walk2_r":     (7*16, 12*16, 16, 16),
}

KOOPA_RED_SPRITES = {
    "shell":       (5*16, 13*16, 16, 16),
    "shell_spin1": (5*16, 13*16, 16, 16),
    "shell_spin2": (5*16, 13*16, 16, 16),
    "walk1":       (6*16, 13*16, 16, 16),
    "walk2":       (7*16, 13*16, 16, 16),
}

PIRANHA_SPRITES = {
    "open":   (5*16, 11*16, 16, 16),
    "closed": (6*16, 11*16, 16, 16),
}

BLOCK_SPRITES = {
    "ground_ow":         (0*16, 0, 16, 16),
    "brick_ow":          (1*16, 0, 16, 16),
    "question_ow_init":  (2*16, 0, 16, 16),
    "question_ow_hit":   (3*16, 0, 16, 16),
    "question_ow_done":  (4*16, 0, 16, 16),
    "question_ow_done2": (5*16, 0, 16, 16),
    "ground_ug":         (6*16, 0, 16, 16),
    "brick_ug":          (6*16, 0, 16, 16),
    "question_ug_init":  (7*16, 0, 16, 16),
    "question_ug_hit":   (8*16, 0, 16, 16),
    "question_ug_done":  (5*16, 0, 16, 16),
    "brick_ow_hit":      (1*16, 0, 16, 16),
    "brick_debris_1":    (1*16, 0, 16, 16),
    "brick_debris_2":    (1*16, 0, 16, 16),
}

ITEM_SPRITES = {
    "coin_1":        (0*16, 0,  16, 16),
    "coin_2":        (1*16, 0,  16, 16),
    "coin_3":        (2*16, 0,  16, 16),
    "coin_4":        (3*16, 0,  16, 16),
    "mushroom_red":  (4*16, 0,  16, 16),
    "mushroom_1up":  (6*16, 0,  16, 16),
    "fire_flower_1": (7*16, 0,  16, 16),
    "fire_flower_2": (8*16, 0,  16, 16),
    "star_1":        (0*16, 16, 16, 16),
    "star_2":        (1*16, 16, 16, 16),
    "star_3":        (2*16, 16, 16, 16),
    "star_4":        (3*16, 16, 16, 16),
    "fireball":      (4*16, 16, 16, 16),
}

MISC_SPRITES = {
    "pipe_top_l":  (0,  32, 16, 16),
    "pipe_top_r":  (16, 32, 16, 16),
    "pipe_body_l": (0,  48, 16, 16),
    "pipe_body_r": (16, 48, 16, 16),
    "castle_brick":(0,  80, 16, 16),
    "flagpole":    (0,  96, 16, 16),
    "flag":        (16, 96, 16, 16),
    "bush_l":      (64,  16, 16, 16),
    "bush_m":      (80,  16, 16, 16),
    "bush_r":      (96,  16, 16, 16),
    "cloud_l":     (112, 16, 16, 16),
    "cloud_m":     (128, 16, 16, 16),
    "cloud_r":     (144, 16, 16, 16),
}
