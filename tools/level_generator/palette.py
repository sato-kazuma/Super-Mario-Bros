"""
palette.py — Palette NES campionata dalle GIF di livello originali.

Ogni voce è: nome → (R, G, B)
Il classificatore usa la distanza euclidea per trovare il colore più vicino.
"""

# Palette overworld
OVERWORLD = {
    "sky":       (92,  148, 252),
    "ground":    (252, 188, 176),
    "brick_dk":  (200,  76,  12),
    "brick_lt":  (252, 152,  56),
    "pipe_lt":   (128, 208,  16),
    "pipe_dk":   (0,   168,   0),
    "question":  (252, 216,   0),
    "black":     (0,     0,   0),
}

# Palette underground
UNDERGROUND = {
    "sky":       (0,    0,   0),    # nero = sfondo underground
    "ground":    (104, 104, 104),   # grigio scuro
    "brick_dk":  (0,    0,   0),
    "brick_lt":  (104, 104, 104),
    "pipe_lt":   (128, 208,  16),
    "pipe_dk":   (0,   168,   0),
    "question":  (252, 216,   0),
    "black":     (0,     0,   0),
}

# Palette castle
CASTLE = {
    "sky":       (0,    0,   0),
    "castle_lt": (188, 188, 188),
    "castle_dk": (104, 104, 104),
    "pipe_lt":   (128, 208,  16),
    "pipe_dk":   (0,   168,   0),
    "black":     (0,     0,   0),
}

# Mapping colore → carattere tilemap per ogni palette
CHAR_MAP_OVERWORLD = {
    "sky":      " ",
    "ground":   "G",
    "brick_dk": "B",
    "brick_lt": "B",
    "pipe_lt":  "P",
    "pipe_dk":  "P",
    "question": "?",
    "black":    " ",
}

CHAR_MAP_UNDERGROUND = {
    "sky":      " ",
    "ground":   "G",
    "brick_dk": "B",
    "brick_lt": "G",
    "pipe_lt":  "P",
    "pipe_dk":  "P",
    "question": "?",
    "black":    " ",
}

CHAR_MAP_CASTLE = {
    "sky":      " ",
    "castle_lt":"C",
    "castle_dk":"C",
    "pipe_lt":  "P",
    "pipe_dk":  "P",
    "black":    " ",
}
