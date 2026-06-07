#!/usr/bin/env python3
"""
gif_to_level.py - Converte una GIF di livello NES in tile_rows[] per level_data.py.

Uso:
    python tools/gif_to_level.py assets/levels/mario-1-1.gif
    python tools/gif_to_level.py assets/levels/mario-1-1.gif --cols 50 80

Come usare l'output:
  1. Copia le righe generate in make_level(tile_rows=[...]) in level_data.py
  2. Il riconoscimento e' approssimativo: raffina manualmente dopo l'import
  3. Aggiungi le entity spawns (nemici, item) a mano guardando la GIF
  4. Segna i blocchi ? speciali in specials=[{"col":X, "row":Y, "contains":...}]

Legenda caratteri:
  G = Ground (terreno marrone)
  B = Brick (mattone arancio)
  ? = Question block (giallo)
  P = Pipe (tubo verde)
  C = Castle brick (castello)
    = vuoto (cielo)
  F = Flagpole (aggiunto manualmente, di solito all'ultima colonna non vuota)

NOTA IMPORTANTE sulla scala:
  Le GIF NES originali sono 1 tile = 16px.
  Ogni colonna della GIF = 1 colonna in level_data.py.
  Il livello ha 15 righe (0-14), ma solo 14 visibili nella GIF (0-13).
  La riga 13 e' sempre il suolo principale (GROUND_ROW).
  La riga 14 e' sotto il suolo (opzionale, stessa texture).
"""

import sys
import os

try:
    from PIL import Image
except ImportError:
    print("Installa Pillow: pip install Pillow")
    sys.exit(1)

TILE = 16

# Palette NES 1-1 reale (campionata direttamente dalle GIF)
SKY_BLUE   = (92,  148, 252)   # cielo
CLOUD_WHT  = (252, 252, 252)   # nuvola bianca NES (non solida)
GROUND_TAN = (252, 188, 176)   # terreno / mattone base (pinkish NES)
DARK_ONG   = (200,  76,  12)   # mattone scuro / dettaglio
LIGHT_ONG  = (252, 152,  56)   # mattone chiaro / dettaglio ?
PIPE_LT    = (128, 208,  16)   # tubo verde chiaro
PIPE_DK    = (  0, 168,   0)   # tubo verde scuro
CASTLE_LT  = (188, 188, 188)   # castello grigio chiaro
CASTLE_DK  = (104, 104, 104)   # castello grigio scuro
BLACK      = (  0,   0,   0)

def dist(a, b):
    return sum((x-y)**2 for x,y in zip(a,b)) ** 0.5

def nearest(px, palette):
    return min(palette, key=lambda c: dist(px, c))

def classify_tile(img, col, row):
    """Determina il tipo di tile campionando 5 punti nel tile."""
    x0, y0 = col * TILE, row * TILE
    samples = [
        img.getpixel((x0 + 8, y0 + 8)),   # centro
        img.getpixel((x0 + 4, y0 + 4)),   # angolo alto-sx
        img.getpixel((x0 +12, y0 + 4)),   # angolo alto-dx
        img.getpixel((x0 + 4, y0 +12)),   # angolo basso-sx
        img.getpixel((x0 +12, y0 +12)),   # angolo basso-dx
    ]
    # Conta i voti per ciascun tipo
    votes = {' ':0, 'G':0, 'B':0, '?':0, 'P':0, 'C':0}
    for px in samples:
        if dist(px, SKY_BLUE) < 35 or dist(px, CLOUD_WHT) < 30:
            votes[' '] += 1
        elif dist(px, PIPE_LT) < 35 or dist(px, PIPE_DK) < 35:
            votes['P'] += 1
        elif dist(px, CASTLE_LT) < 40 or dist(px, CASTLE_DK) < 40:
            votes['C'] += 1
        elif dist(px, GROUND_TAN) < 40 or dist(px, DARK_ONG) < 50 or dist(px, LIGHT_ONG) < 50:
            # Distingue G da B da ? per posizione nella riga
            if row >= 13:
                votes['G'] += 1
            else:
                # ? block: la riga superiore del tile e' piu' luminosa (giallo)
                top_px = img.getpixel((x0+8, y0+1))
                if dist(top_px, LIGHT_ONG) < 60:
                    votes['?'] += 1
                else:
                    votes['B'] += 1
        else:
            votes[' '] += 1
    return max(votes, key=votes.get)

def convert(path, col_start=0, col_end=None, show_ruler=True):
    img = Image.open(path).convert('RGB')
    w, h = img.size
    total_cols = w // TILE
    rows = min(h // TILE, 15)
    if col_end is None:
        col_end = total_cols

    print("# === %s ===" % os.path.basename(path))
    print("# Totale: %d colonne x %d righe  |  Mostrate: col %d-%d" % (
        total_cols, rows, col_start, col_end))
    print("# Copia e incolla in make_level(tile_rows=[")
    print()

    if show_ruler:
        ruler_tens = "".join(str((col_start+i)//10 % 10) for i in range(col_end-col_start))
        ruler_ones = "".join(str((col_start+i) % 10)     for i in range(col_end-col_start))
        print("#col  " + ruler_tens)
        print("#     " + ruler_ones)

    grid = []
    for row in range(rows):
        line = []
        for col in range(col_start, col_end):
            if col < total_cols:
                line.append(classify_tile(img, col, row))
            else:
                line.append(' ')
        grid.append(''.join(line))

    for i, row_str in enumerate(grid):
        print('    "%s",  # r%02d' % (row_str.rstrip(), i))

    print("])")
    print()
    print("# Aggiungi manualmente entities=[ ] con i nemici e items")
    print("# Aggiungi 'F' all'ultima colonna non vuota della riga 2 per la bandiera")

if __name__ == "__main__":
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        sys.exit(0)

    # Setup path
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    sys.path.insert(0, root)

    try:
        from src.world.level_encoder import LevelEncoder
        enc = LevelEncoder()
    except ImportError:
        enc = None

    gif_path = args[0]
    col_start = int(args[1]) if len(args) > 1 else 0
    col_end   = int(args[2]) if len(args) > 2 else None

    if not os.path.exists(gif_path):
        alt = os.path.join(root, gif_path)
        if os.path.exists(alt):
            gif_path = alt

    if enc:
        result = enc.encode_to_string(gif_path, col_start=col_start,
                                      col_end=col_end)
        print(result)
    else:
        # Fallback al vecchio convert()
        convert(gif_path, col_start, col_end)
