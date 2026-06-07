"""
paths.py — Percorsi asset e directory di gioco.
"""
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def _find_assets_dir():
    for candidate in ("assets_new", "assets"):
        path = os.path.join(BASE_DIR, candidate)
        if os.path.isdir(os.path.join(path, "sprites", "sheets")):
            return path
    return os.path.join(BASE_DIR, "assets")


ASSETS_DIR      = _find_assets_dir()
SPRITES_DIR     = os.path.join(ASSETS_DIR, "sprites", "sheets")
BACKGROUNDS_DIR = os.path.join(ASSETS_DIR, "backgrounds")
FONTS_DIR       = os.path.join(ASSETS_DIR, "fonts")
AUDIO_DIR       = os.path.join(ASSETS_DIR, "audio")
UI_DIR          = os.path.join(ASSETS_DIR, "ui")
SCENARY_DIR     = os.path.join(ASSETS_DIR, "sprites", "scenary")

ASSET_PATHS = {
    "characters":   os.path.join(SPRITES_DIR, "characters.png"),
    "blocks":       os.path.join(SPRITES_DIR, "blocks.png"),
    "items":        os.path.join(SPRITES_DIR, "items.png"),
    "misc":         os.path.join(SPRITES_DIR, "misc.png"),
    "tiles":        os.path.join(SPRITES_DIR, "tiles.png"),
    "font_ttf":     os.path.join(FONTS_DIR,   "PressStartK.ttf"),
    "gameover":     os.path.join(UI_DIR,       "gameover.png"),
    "title_banner": os.path.join(UI_DIR,       "title_banner.png"),
    "bg_dir":       BACKGROUNDS_DIR,
    "audio_dir":    AUDIO_DIR,
    "scenary_dir":  SCENARY_DIR,
}
