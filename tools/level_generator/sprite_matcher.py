"""
sprite_matcher.py — Classifica tile GIF NES tramite palette colore diretta.

Le GIF NES originali usano una palette di soli 16 colori.
Mappa i colori NES noti direttamente ai caratteri di tile_rows.

Palette rilevata da mario-1-1.gif:
    (92,  148, 252) → ' '  cielo overworld
    (0,   80,  152) → ' '  cielo underwater
    (0,   0,   0)   → ' '  cielo underground / ombra decorativa
    (252, 252, 252) → ' '  nuvole / decorazioni bianche (non solide)
    (252, 188, 176) → 'B'  corpo mattone / blocco (tan/pinkish)
    (200, 76,  12)  → 'B'  dettaglio scuro mattone / bordo
    (252, 152, 56)  → 'B'  mattone arancio puro
    (252, 216, 0)   → '?'  blocco ? (giallo)
    (128, 208, 16)  → 'P'  tubo verde chiaro
    (0,   168, 0)   → 'P'  tubo verde scuro
    (160, 208, 64)  → 'P'  tubo verde variante
    (188, 188, 188) → 'C'  castello grigio chiaro
    (104, 104, 104) → 'C'  castello grigio scuro
    (248, 56,  0)   → 'B'  underground brick reddish

NOTA: 'B' nelle ultime 2 righe viene automaticamente convertito in 'G' (suolo).
"""

import os
from typing import Dict, List, Optional, Tuple

try:
    from PIL import Image
except ImportError:
    raise ImportError("Installa Pillow: pip install Pillow --break-system-packages")

TILE = 16

# ---------------------------------------------------------------------------
# Palette NES
# ---------------------------------------------------------------------------

NES_PALETTE = [
    # R    G    B    char  descrizione
    (92,  148, 252, " ", "sky overworld"),
    (0,   80,  152, " ", "sky underwater"),
    (0,   0,   0,   " ", "sky underground / shadow"),
    (252, 252, 252, " ", "cloud / white decoration (non-solid)"),
    (248, 248, 248, " ", "cloud variant"),
    (252, 188, 176, "B", "brick body / ground face"),
    (200, 76,  12,  "B", "brick dark detail"),
    (252, 152, 56,  "B", "brick orange"),
    (252, 116, 96,  "B", "brick lighter variant"),
    (252, 216, 0,   "?", "question block yellow"),
    (128, 208, 16,  "P", "pipe green light"),
    (0,   168, 0,   "P", "pipe green dark"),
    (160, 208, 64,  "P", "pipe green variant"),
    (188, 188, 188, "C", "castle grey light"),
    (104, 104, 104, "C", "castle grey dark"),
    (255, 255, 255, "C", "castle white accent"),
    (248, 56,  0,   "B", "underground brick reddish"),
]

_DIST_SURE = 20.0      # distanza: colore certo
_DIST_MAX  = 55.0      # distanza massima per classificare (oltre = sky)


def _dist(p1, p2):
    return ((p1[0]-p2[0])**2 + (p1[1]-p2[1])**2 + (p1[2]-p2[2])**2) ** 0.5


def _nearest(rgb: tuple) -> Tuple[str, float]:
    best_ch = " "
    best_d  = float("inf")
    for r, g, b, ch, _ in NES_PALETTE:
        d = _dist(rgb[:3], (r, g, b))
        if d < best_d:
            best_d = d
            best_ch = ch
    return best_ch, best_d


# ---------------------------------------------------------------------------
# SpriteMatcher
# ---------------------------------------------------------------------------

class SpriteMatcher:
    """
    Classifica tile GIF NES usando la palette colore reale (16 colori).
    
    assets_root: mantenuto per compatibilità con main.py, non usato qui.
    """

    def __init__(self, assets_root: str = None, sky_threshold: float = None):
        self.assets_root = assets_root
        print("[SpriteMatcher] Modalità: palette NES diretta (%d colori)" % len(NES_PALETTE))

    def classify_tile(self, tile_img: Image.Image, row: int = 0, total_rows: int = 14) -> str:
        """
        Classifica una tile 16x16 (PIL.Image in RGB).
        Campiona 9 punti e vota a maggioranza pesata.
        row/total_rows: usati per la regola suolo nelle ultime righe.
        """
        rgb = tile_img.convert("RGB").resize((TILE, TILE), Image.NEAREST)

        half    = TILE // 2
        quarter = TILE // 4

        sample_pts = [
            (half,         half),         # centro (peso 3)
            (quarter,      quarter),
            (TILE-quarter, quarter),
            (quarter,      TILE-quarter),
            (TILE-quarter, TILE-quarter),
            (half,         quarter),
            (half,         TILE-quarter),
            (quarter,      half),
            (TILE-quarter, half),
        ]
        weights = [3, 1, 1, 1, 1, 1, 1, 1, 1]

        votes: Dict[str, int] = {}
        for (px, py), w in zip(sample_pts, weights):
            col_rgb = rgb.getpixel((min(px, TILE-1), min(py, TILE-1)))
            ch, dist = _nearest(col_rgb[:3])
            if dist > _DIST_MAX:
                ch = " "   # troppo lontano da palette nota → cielo
            votes[ch] = votes.get(ch, 0) + w

        winner = max(votes, key=votes.get)

        # Se è 'B' nelle ultime 2 righe → suolo
        if winner == "B" and row >= total_rows - 2:
            winner = "G"

        return winner

    def encode(self,
               gif_path: str,
               col_start: int = 0,
               col_end: Optional[int] = None,
               max_rows: int = 15) -> dict:
        """Converte una GIF NES in tile_rows[] usando palette diretta."""
        # IMPORTANTE: convert("RGB") non RGBA per GIF palette
        img = Image.open(gif_path).convert("RGB")
        w, h = img.size
        total_cols = w  // TILE
        total_rows = min(h // TILE, max_rows)

        if col_end is None or col_end > total_cols:
            col_end = total_cols
        col_start = max(0, col_start)

        tile_rows = []
        stats: Dict[str, int] = {}

        for row in range(total_rows):
            line = []
            for col in range(col_start, col_end):
                x0, y0 = col * TILE, row * TILE
                tile   = img.crop((x0, y0, x0 + TILE, y0 + TILE))
                ch     = self.classify_tile(tile, row, total_rows)
                line.append(ch)
                stats[ch] = stats.get(ch, 0) + 1

            tile_rows.append("".join(line).rstrip())

        info = (
            "GIF: %s | NES-palette | %dx%d px → %dx%d tile | col %d-%d | %s"
        ) % (
            os.path.basename(gif_path), w, h, total_cols, total_rows,
            col_start, col_end - 1,
            ", ".join("%s=%d" % ("sky" if k == " " else k, v)
                      for k, v in sorted(stats.items())),
        )

        return {
            "tile_rows": tile_rows,
            "width":     col_end - col_start,
            "height":    total_rows,
            "info":      info,
        }

    def encode_to_python(self, gif_path: str, **kwargs) -> str:
        data  = self.encode(gif_path, **kwargs)
        lines = ["# " + data["info"]]
        lines.append("tile_rows=[")
        for i, row in enumerate(data["tile_rows"]):
            lines.append('    "%s",  # r%02d' % (row, i))
        lines.append("]")
        lines.append("# Segna 'F' sull'ultima col non vuota di riga 0-2 per la bandiera")
        lines.append("# Blocchi '?' ambigui → classificati come 'B', aggiungi a specials=[]")
        lines.append("# Aggiungi: entities=[], warp_pipes=[] a mano")
        return "\n".join(lines)
