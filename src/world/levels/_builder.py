"""
_builder.py — Utility per costruire livelli: make_level, _make_simple_world.
"""
from ...settings import EntityType

LEVEL_HEIGHT = 15
GROUND_ROW   = 13


def make_level(tile_rows, entities=None, specials=None, warp_pipes=None,
               bg_key=None, music="theme_overworld",
               time=400, world=1, level=1):
    max_width = max(len(r) for r in tile_rows)
    rows      = [list(r.ljust(max_width)) for r in tile_rows]

    warps = []
    for wp in (warp_pipes or []):
        pipe_col = wp["col"]
        entry = {"col": pipe_col}
        if "world" in wp:
            entry["world"]    = wp["world"]
            entry["level"]    = wp["level"]
            entry["dest_col"] = wp.get("dest_col", 2)
        else:
            entry["dest_col"] = wp["dest_col"]
            entry["dest_row"] = wp.get("dest_row", GROUND_ROW - 1)
        warps.append(entry)

    return {
        "world":       world,
        "level":       level,
        "bg_key":      bg_key or f"{world}-{level}",
        "music":       music,
        "time":        time,
        "tiles":       rows,
        "width":       max_width,
        "height":      len(rows),
        "entities":    entities or [],
        "specials":    specials or [],
        "warp_pipes":  warps,
        "mario_start": (2, GROUND_ROW - 2),
    }


def _make_simple_world(world, level, theme, entities_count=4, time=400):
    """Genera un livello procedurale semplice (fallback senza dati encoded)."""
    width = 150 + world * 10 + level * 5
    rows = [' ' * width] * 13 + ['G' * width, 'G' * width]

    rows[4]  = ' ' * 14 + '????' + ' ' * 10 + 'BBB?BB' + ' ' * (width - 34)
    rows[6]  = ' ' * 30 + 'BBBB' + ' ' * (width - 34)
    rows[11] = ' ' * 18 + 'P' + ' ' * 20 + 'P  P' + ' ' * (width - 43)
    rows[12] = ' ' * 18 + 'P' + ' ' * 20 + 'P  P' + ' ' * (width - 43)

    fp_col = width - 4
    r0 = list(rows[0]); r0[fp_col] = 'F'; rows[0] = ''.join(r0)
    for r in range(1, 13):
        rl = list(rows[r]); rl[fp_col] = '|'; rows[r] = ''.join(rl)

    _FLYING_ENEMIES = {EntityType.PARATROOPA_GREEN, EntityType.PARATROOPA_RED}
    _FLY_ROW = 6

    _ENEMY_POOL = {
        "theme_overworld":   [EntityType.GOOMBA, EntityType.KOOPA_GREEN,
                              EntityType.PARATROOPA_GREEN, EntityType.SPINY],
        "theme_underground": [EntityType.GOOMBA, EntityType.KOOPA_RED,
                              EntityType.SPINY],
        "theme_castle":      [EntityType.GOOMBA, EntityType.SPINY,
                              EntityType.KOOPA_RED, EntityType.BOWSER],
        "theme_underwater":  [EntityType.CHEEP_CHEEP, EntityType.BLOOPER,
                              EntityType.CHEEP_CHEEP_GREEN],
    }
    pool       = _ENEMY_POOL.get(theme, [EntityType.GOOMBA, EntityType.KOOPA_GREEN])
    has_bowser = EntityType.BOWSER in pool and level == 4
    safe_pool  = [e for e in pool if e != EntityType.BOWSER]

    entities = []
    step = width // (entities_count + 1)
    for i in range(entities_count):
        col   = step * (i + 1)
        etype = safe_pool[i % len(safe_pool)]
        if theme == "theme_underwater":
            row = 8
        elif etype in _FLYING_ENEMIES:
            row = _FLY_ROW
        else:
            row = GROUND_ROW - 1
        entities.append({"type": etype, "col": col, "row": row})

    if has_bowser:
        entities.append({
            "type": EntityType.BOWSER,
            "col": width - 10,
            "row": GROUND_ROW - 2,
            "direction": -1,
        })

    specials = [
        {"col": 15, "row": 4, "contains": EntityType.MUSHROOM},
        {"col": 16, "row": 4, "contains": EntityType.COIN},
        {"col": 35, "row": 4, "contains": EntityType.STAR},
    ]

    return make_level(
        world=world, level=level,
        tile_rows=rows,
        entities=entities,
        specials=specials,
        music=theme,
        time=time,
    )
