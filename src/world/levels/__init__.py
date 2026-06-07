"""
levels/__init__.py -- Registro di tutti i livelli + API pubblica.

Priorita dei dati:
  1. Hand-crafted (world 1, hand_crafted_w1.py)
  2. Encoded da GIF (levels/encoded/, generati da LevelPipeline)
  3. Procedurali semplici (_make_simple_world) - fallback
"""
from ._builder import make_level, LEVEL_HEIGHT, GROUND_ROW, _make_simple_world
from .hand_crafted_w1 import WORLD_1_1, WORLD_1_2, WORLD_1_3, WORLD_1_4
from ..level_pipeline import _LEVEL_META, _default_entities

ALL_LEVELS: dict = {
    (1, 1): WORLD_1_1,
    (1, 2): WORLD_1_2,
    (1, 3): WORLD_1_3,
    (1, 4): WORLD_1_4,
}

try:
    from .encoded import ENCODED_TILES as _ENC
except ImportError:
    _ENC = {}

for _w in range(1, 9):
    for _l in range(1, 5):
        if (_w, _l) in ALL_LEVELS:
            continue
        _meta  = _LEVEL_META.get((_w, _l), {})
        _music = _meta.get("music", "theme_overworld")
        _time  = _meta.get("time", 400)
        if (_w, _l) in _ENC:
            _tile_rows = _ENC[(_w, _l)]
            _width     = max(len(r) for r in _tile_rows) if _tile_rows else 150
            _entities  = _default_entities(_w, _l, _width)
            ALL_LEVELS[(_w, _l)] = make_level(
                world=_w, level=_l,
                tile_rows=_tile_rows,
                entities=_entities,
                music=_music,
                time=_time,
            )
        else:
            ALL_LEVELS[(_w, _l)] = _make_simple_world(
                world=_w, level=_l,
                theme=_music,
                entities_count=4 + _w,
                time=_time,
            )


def get_level(world: int, level: int) -> dict:
    return ALL_LEVELS.get((world, level)) or _make_simple_world(world, level, "theme_overworld")


def get_next_level(world: int, level: int):
    if level < 4:
        return (world, level + 1)
    elif world < 8:
        return (world + 1, 1)
    else:
        return (1, 1)


__all__ = [
    "make_level", "LEVEL_HEIGHT", "GROUND_ROW",
    "ALL_LEVELS",
    "get_level", "get_next_level",
]
