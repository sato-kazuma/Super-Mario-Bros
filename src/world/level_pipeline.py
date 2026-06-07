"""
level_pipeline.py - LevelPipeline: converte GIF NES in moduli Python
e li salva in src/world/levels/encoded/.

Usa tools/level_generator/sprite_matcher.py (SpriteMatcher) - il metodo
piu preciso basato sulla palette NES reale a 16 colori.

Uso da codice:
    from src.world.level_pipeline import LevelPipeline
    LevelPipeline().ensure_encoded()   # no-op se gia aggiornato

Uso da terminale (forza rigenerazione):
    python -m src.world.level_pipeline --force
"""

from __future__ import annotations

import os
import sys
from typing import Optional

_THIS_DIR  = os.path.dirname(os.path.abspath(__file__))
_PROJECT   = os.path.abspath(os.path.join(_THIS_DIR, "..", ".."))
_GIF_DIR   = os.path.join(_PROJECT, "assets", "levels")
_ENCODED   = os.path.join(_THIS_DIR, "levels", "encoded")
_TOOLS_DIR = os.path.join(_PROJECT, "tools")

# Metadati per ogni livello (tema musicale, tempo)
_LEVEL_META: dict = {}
for _w in range(1, 9):
    for _l in range(1, 5):
        if _l == 2:
            _theme, _ug = "theme_underground", True
        elif _l == 4:
            _theme, _ug = "theme_castle", True
        elif _w == 8:
            _theme, _ug = "theme_castle", True
        else:
            _theme, _ug = "theme_overworld", False
        _LEVEL_META[(_w, _l)] = {"music": _theme, "time": 400 - _w * 20, "underground": _ug}


def _default_entities(world: int, level: int, width: int) -> list:
    """Genera entita di default per livelli senza dati manuali."""
    try:
        from .levels._builder import GROUND_ROW
        from ..settings import EntityType
    except ImportError:
        return []

    meta  = _LEVEL_META.get((world, level), {})
    theme = meta.get("music", "theme_overworld")

    _POOL = {
        "theme_overworld":   [EntityType.GOOMBA, EntityType.KOOPA_GREEN, EntityType.PARATROOPA_GREEN],
        "theme_underground": [EntityType.GOOMBA, EntityType.KOOPA_RED, EntityType.SPINY],
        "theme_castle":      [EntityType.GOOMBA, EntityType.SPINY, EntityType.KOOPA_RED],
        "theme_underwater":  [EntityType.CHEEP_CHEEP, EntityType.BLOOPER],
    }
    _FLY = {EntityType.PARATROOPA_GREEN, EntityType.PARATROOPA_RED}

    pool  = _POOL.get(theme, [EntityType.GOOMBA])
    count = 4 + world
    step  = width // (count + 1)

    entities = []
    for i in range(count):
        col   = step * (i + 1)
        etype = pool[i % len(pool)]
        if theme == "theme_underwater":
            row = 8
        elif etype in _FLY:
            row = 6
        else:
            row = GROUND_ROW - 1
        entities.append({"type": etype, "col": col, "row": row})

    if level == 4 and theme == "theme_castle":
        try:
            entities.append({
                "type": EntityType.BOWSER, "col": width - 10,
                "row": GROUND_ROW - 2, "direction": -1,
            })
        except Exception:
            pass

    return entities


def _load_sprite_matcher():
    """Importa SpriteMatcher da tools/level_generator/ (il migliore encoder)."""
    if _TOOLS_DIR not in sys.path:
        sys.path.insert(0, _TOOLS_DIR)
    from level_generator.sprite_matcher import SpriteMatcher
    return SpriteMatcher()


class LevelPipeline:
    """
    Converte GIF NES in tile_rows Python, output in levels/encoded/.

    Usa SpriteMatcher (tools/level_generator/sprite_matcher.py) che implementa
    la palette NES reale a 16 colori con campionamento pesato a 9 punti.
    Aggiunge automaticamente la bandiera F in base alla geometria del livello.
    """

    def __init__(self, gif_dir: str = _GIF_DIR, out_dir: str = _ENCODED):
        self.gif_dir = gif_dir
        self.out_dir = out_dir

    def ensure_encoded(self) -> bool:
        """No-op se encoded/__init__.py esiste. Altrimenti esegue run()."""
        init_path = os.path.join(self.out_dir, "__init__.py")
        if os.path.isfile(init_path):
            return False
        print("[LevelPipeline] Prima esecuzione: encoding GIF livelli NES...")
        self.run()
        return True

    def run(self, force: bool = False) -> list:
        """Genera (o rigenera) tutti i moduli encoded. Restituisce lista (world, level) scritti."""
        os.makedirs(self.out_dir, exist_ok=True)

        try:
            matcher = _load_sprite_matcher()
        except ImportError as e:
            print("[LevelPipeline] SpriteMatcher non disponibile (%s), skip." % e)
            self._write_init([])
            return []

        written: list = []

        for world in range(1, 9):
            for level in range(1, 5):
                gif_name = "mario-%d-%d.gif" % (world, level)
                gif_path = os.path.join(self.gif_dir, gif_name)
                if not os.path.isfile(gif_path):
                    continue

                out_name = "w%d_l%d.py" % (world, level)
                out_path = os.path.join(self.out_dir, out_name)

                if os.path.isfile(out_path) and not force:
                    written.append((world, level))
                    continue

                tile_rows = self._encode_gif(matcher, gif_path, world, level)
                if tile_rows is None:
                    continue

                self._write_module(out_path, world, level, tile_rows)
                written.append((world, level))
                print("  [ok] %s -> %s  (%d col x %d righe)" % (
                    gif_name, out_name, len(tile_rows[0]), len(tile_rows)))

        self._write_init(written)
        print("[LevelPipeline] %d livelli encoded -> %s" % (len(written), self.out_dir))
        return written

    # ------------------------------------------------------------------
    # Encoding
    # ------------------------------------------------------------------

    def _encode_gif(self, matcher, gif_path: str, world: int, level: int) -> Optional[list]:
        """Encoda la GIF e aggiunge la riga sky + bandiera F."""
        try:
            data = matcher.encode(gif_path, max_rows=14)
        except Exception as exc:
            print("  [warn] impossibile encodare %s: %s" % (os.path.basename(gif_path), exc))
            return None

        rows = data["tile_rows"]

        # GIF NES: 224px = 14 righe. Il gioco usa 15 righe: aggiungi sky row in cima.
        max_w = max((len(r) for r in rows), default=0)
        rows = [" " * max_w] + list(rows)

        # Assicura 15 righe
        while len(rows) < 15:
            rows.append("")
        rows = rows[:15]

        # Aggiunge la bandiera F (solo livelli non-castello)
        meta = _LEVEL_META.get((world, level), {})
        if meta.get("music") not in ("theme_castle", "theme_underground"):
            rows = self._place_flagpole(rows)

        return rows

    def _place_flagpole(self, rows: list) -> list:
        """
        Posiziona la bandiera F alla colonna corretta.
        Nei livelli NES overworld la bandiera e al penultimo "blocco" di terreno
        prima della fine del livello. Trova la colonna in cui c e solo terreno
        (G) nella parte bassa e spazio vuoto sopra, nelle ultime 20 colonne.
        """
        if not rows or not rows[0]:
            return rows

        width = max(len(r) for r in rows)
        rows  = [r.ljust(width) for r in rows]
        n_rows = len(rows)

        # Cerca la colonna di bandiera: nelle ultime 25 col, trova una col
        # con G in basso e spazio in alto (pattern tipico bandiera)
        _SOLID = {"G", "B", "C"}
        flag_col = None
        for col in range(width - 2, max(width - 30, 0), -1):
            has_ground_bottom = any(
                col < len(rows[r]) and rows[r][col] in _SOLID
                for r in range(n_rows - 2, n_rows)
            )
            has_space_top = (col < len(rows[0]) and rows[0][col] == " " and
                             col < len(rows[1]) and rows[1][col] == " ")
            if has_ground_bottom and has_space_top:
                flag_col = col
                break

        if flag_col is None:
            # Fallback: 5 colonne dal bordo destro con ground
            for col in range(width - 2, max(width - 15, 0), -1):
                if any(col < len(rows[r]) and rows[r][col] == "G" for r in range(12, n_rows)):
                    flag_col = col
                    break

        if flag_col is not None:
            # Piazza F in riga 1 (sky row aggiunta) e | nelle righe seguenti
            r = list(rows[1])
            r[flag_col] = "F"
            rows[1] = "".join(r)

        return rows

    # ------------------------------------------------------------------
    # Output
    # ------------------------------------------------------------------

    def _write_module(self, path: str, world: int, level: int, tile_rows: list) -> None:
        """Scrive il modulo Python con TILE_ROWS."""
        out = [
            "# Auto-generato da LevelPipeline (SpriteMatcher NES) - non modificare.",
            "# Sorgente: assets/levels/mario-%d-%d.gif" % (world, level),
            "TILE_ROWS = [",
        ]
        for r in tile_rows:
            out.append("    " + repr(r) + ",")
        out.append("]")
        out.append("")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(chr(10).join(out))

    def _write_init(self, pairs: list) -> None:
        """Genera encoded/__init__.py che esporta ENCODED_TILES."""
        out = [
            "# Auto-generato da LevelPipeline - non modificare.",
            "from typing import Dict, List, Tuple",
            "",
            "ENCODED_TILES: Dict[Tuple[int, int], List[str]] = {}",
            "",
        ]
        for world, level in sorted(pairs):
            mod = "w%d_l%d" % (world, level)
            out.append("from .%s import TILE_ROWS as _TR_%d_%d" % (mod, world, level))
            out.append("ENCODED_TILES[(%d, %d)] = _TR_%d_%d" % (world, level, world, level))
            out.append("")
        out.append("")
        init_path = os.path.join(self.out_dir, "__init__.py")
        with open(init_path, "w", encoding="utf-8") as fh:
            fh.write(chr(10).join(out))


if __name__ == "__main__":
    force = "--force" in sys.argv
    sys.path.insert(0, _PROJECT)
    LevelPipeline().run(force=force)
