"""
encoder.py — LevelEncoder: converte GIF NES in tile_rows[] pixel per pixel.

Logica separata dalla codebase del gioco — nessun import da src/.
"""

import os
from typing import List, Dict, Optional, Tuple

from .palette import (
    OVERWORLD, UNDERGROUND, CASTLE,
    CHAR_MAP_OVERWORLD, CHAR_MAP_UNDERGROUND, CHAR_MAP_CASTLE,
)

TILE_SIZE = 16  # px per tile nelle GIF originali NES


def _dist(a: tuple, b: tuple) -> float:
    return sum((x - y) ** 2 for x, y in zip(a[:3], b[:3])) ** 0.5


def _nearest(px: tuple, palette: Dict[str, tuple]) -> str:
    return min(palette, key=lambda k: _dist(px[:3], palette[k]))


def _detect_theme(img) -> str:
    """Auto-detect del tema dal colore del cielo (pixel in alto a sinistra)."""
    sky_px = img.getpixel((8, 8))[:3]
    if _dist(sky_px, (92, 148, 252)) < 50:
        return "overworld"
    if _dist(sky_px, (0, 168, 0)) < 60 or _dist(sky_px, (128, 208, 16)) < 60:
        return "overworld"   # probabilmente castle con pipe prominenti
    # Cielo nero → underground o castle
    castle_px = img.getpixel((img.width - 16, 8))[:3]
    if _dist(castle_px, (188, 188, 188)) < 60 or _dist(castle_px, (104, 104, 104)) < 60:
        return "castle"
    return "underground"


class LevelEncoder:
    """
    Converte GIF di livello NES in tile_rows[].

    Uso:
        enc = LevelEncoder()
        result = enc.encode("mario-1-1.gif")
        print(result["tile_rows"])
    """

    def __init__(self, tile_size: int = TILE_SIZE, threshold: float = 45.0):
        self.tile_size = tile_size
        self.threshold = threshold

    def encode(self,
               gif_path: str,
               col_start: int = 0,
               col_end: Optional[int] = None,
               max_rows: int = 15,
               theme: Optional[str] = None) -> dict:
        """
        Converte una GIF in dati livello.

        Returns dict:
            tile_rows: List[str]
            width:     int
            height:    int
            theme:     str
            info:      str
        """
        try:
            from PIL import Image
        except ImportError:
            raise ImportError("Installa Pillow: pip install Pillow --break-system-packages")

        img = Image.open(gif_path).convert("RGB")
        w, h = img.size
        total_cols = w // self.tile_size
        total_rows = min(h // self.tile_size, max_rows)

        if col_end is None or col_end > total_cols:
            col_end = total_cols
        if col_start < 0:
            col_start = 0

        # Rilevamento automatico del tema
        detected_theme = theme or _detect_theme(img)
        palette, char_map = self._get_palette(detected_theme)

        tile_rows: List[str] = []
        stats: Dict[str, int] = {}

        for row in range(total_rows):
            line = []
            for col in range(col_start, col_end):
                ch = self._classify_tile(img, col, row, palette, char_map, detected_theme)
                line.append(ch)
                stats[ch] = stats.get(ch, 0) + 1
            tile_rows.append("".join(line).rstrip())

        info = (
            "GIF: %s | Theme: %s | Size: %dx%d px → %dx%d tile | "
            "Range: col %d-%d | Tile counts: %s"
        ) % (
            os.path.basename(gif_path), detected_theme,
            w, h, total_cols, total_rows,
            col_start, col_end - 1,
            ", ".join("%s=%d" % (k, v) for k, v in sorted(stats.items())),
        )

        return {
            "tile_rows": tile_rows,
            "width":     col_end - col_start,
            "height":    total_rows,
            "theme":     detected_theme,
            "info":      info,
        }

    def encode_to_python(self, gif_path: str, **kwargs) -> str:
        """Restituisce tile_rows come stringa Python pronta per il copia-incolla."""
        data = self.encode(gif_path, **kwargs)
        lines = []
        lines.append("# " + data["info"])
        lines.append("# Theme: %s" % data["theme"])
        lines.append("tile_rows=[")
        for i, row in enumerate(data["tile_rows"]):
            lines.append('    "%s",  # r%02d' % (row, i))
        lines.append("]")
        lines.append("# Aggiungi manualmente: entities=[], specials=[], warp_pipes=[]")
        lines.append("# Segna la bandiera con 'F' nell'ultima colonna non vuota di riga ~2")
        return "\n".join(lines)

    def _get_palette(self, theme: str) -> Tuple[dict, dict]:
        if theme == "underground":
            return UNDERGROUND, CHAR_MAP_UNDERGROUND
        if theme == "castle":
            return CASTLE, CHAR_MAP_CASTLE
        return OVERWORLD, CHAR_MAP_OVERWORLD

    def _classify_tile(self, img, col: int, row: int,
                        palette: dict, char_map: dict, theme: str) -> str:
        ts = self.tile_size
        x0 = col * ts
        y0 = row * ts

        # Campiona 5 punti: centro + 4 angoli interni
        pts = [
            (x0 + ts // 2, y0 + ts // 2),
            (x0 + ts // 4, y0 + ts // 4),
            (x0 + 3 * ts // 4, y0 + ts // 4),
            (x0 + ts // 4, y0 + 3 * ts // 4),
            (x0 + 3 * ts // 4, y0 + 3 * ts // 4),
        ]

        votes: Dict[str, int] = {}
        for px_x, px_y in pts:
            px = img.getpixel((
                min(px_x, img.width  - 1),
                min(px_y, img.height - 1),
            ))
            name = _nearest(px[:3], palette)
            ch   = char_map.get(name, " ")
            votes[ch] = votes.get(ch, 0) + 1

        winner = max(votes, key=votes.get)

        # Regola: suolo sempre 'G' nelle ultime 2 righe se non sky/pipe
        if row >= 13 and winner not in (" ", "P"):
            winner = "G"

        # Check pipe dal verde puro (sovrascrive se necessario)
        center = img.getpixel((min(x0 + ts // 2, img.width - 1),
                                min(y0 + ts // 2, img.height - 1)))[:3]
        if (_dist(center, (128, 208, 16)) < 55 or
                _dist(center, (0, 168, 0)) < 55):
            winner = "P"

        return winner
