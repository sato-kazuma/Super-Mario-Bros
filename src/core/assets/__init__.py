"""
assets/__init__.py — AssetManager: singleton per tutti gli sprite del gioco.
"""
import pygame
from typing import Dict, Optional
from ..debug_logger import dbg
from ...settings import ASSET_PATHS, TILE_SIZE, MARIO_SMALL_SPRITES, MARIO_BIG_SPRITES, \
    MARIO_FIRE_SPRITES, GOOMBA_SPRITES, KOOPA_GREEN_SPRITES, KOOPA_RED_SPRITES, \
    PIRANHA_SPRITES, BLOCK_SPRITES, ITEM_SPRITES, MISC_SPRITES
from ._loaders import _LoadersMixin


class AssetManager(_LoadersMixin):
    """Singleton: carica e memorizza tutti gli sprite del gioco."""

    _instance: Optional["AssetManager"] = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        self._initialized  = True
        self._sheets:      Dict[str, pygame.Surface] = {}
        self._sprites:     Dict[str, Dict[str, pygame.Surface]] = {}
        self._ui:          Dict[str, pygame.Surface] = {}
        self._backgrounds: Dict[str, pygame.Surface] = {}

    def load_all(self):
        dbg("AssetMgr", "Caricamento asset...")

        # 1. Spritesheet legacy (opzionali)
        self._load_sheet("characters", ASSET_PATHS["characters"])
        self._load_sheet("blocks",     ASSET_PATHS["blocks"])
        self._load_sheet("items",      ASSET_PATHS["items"])
        self._load_sheet("misc",       ASSET_PATHS["misc"])
        self._load_sheet("tiles",      ASSET_PATHS["tiles"])

        # 2. Estrai sprite dagli sheet legacy
        self._extract_group("mario_small", "characters", MARIO_SMALL_SPRITES)
        self._extract_group("mario_big",   "characters", MARIO_BIG_SPRITES)
        self._extract_group("mario_fire",  "characters", MARIO_FIRE_SPRITES)
        self._extract_group("goomba",      "characters", GOOMBA_SPRITES)
        self._extract_group("koopa_green", "characters", KOOPA_GREEN_SPRITES)
        self._extract_group("koopa_red",   "characters", KOOPA_RED_SPRITES)
        self._extract_group("piranha",     "characters", PIRANHA_SPRITES)
        self._extract_group("blocks",      "blocks",     BLOCK_SPRITES)
        self._extract_group("items",       "items",      ITEM_SPRITES)
        self._extract_group("misc",        "misc",       MISC_SPRITES)

        # 3. PNG individuali (sovrascrivono sheet)
        self._load_individual_sprites()

        # 4. Versioni speculari
        for group in ("mario_small", "mario_big", "mario_fire",
                      "goomba", "koopa_green", "koopa_red", "piranha"):
            self._generate_flipped(group)

        # 5. UI
        for key, path_key in [("gameover", "gameover")]:
            try:
                self._ui[key] = pygame.image.load(ASSET_PATHS[path_key]).convert_alpha()
            except Exception:
                self._ui[key] = None

        # 6. Sfondi
        self._load_backgrounds()
        dbg("AssetMgr", "Pronto. Gruppi caricati: %s" % list(self._sprites.keys()))

    # ------------------------------------------------------------------
    # API pubblica
    # ------------------------------------------------------------------

    def get_sprite(self, group: str, key: str, scale: float = 1.0):
        sprite = self._sprites.get(group, {}).get(key)
        if sprite is None:
            if not hasattr(self, "_pink_warned"):
                self._pink_warned = set()
            tag = "%s/%s" % (group, key)
            if tag not in self._pink_warned:
                self._pink_warned.add(tag)
                dbg("AssetMgr", "FALLBACK ROSA: %s/%s non trovato" % (group, key))
            fallback = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
            fallback.fill((255, 0, 255, 200))
            return fallback
        if scale != 1.0:
            w = int(sprite.get_width()  * scale)
            h = int(sprite.get_height() * scale)
            return pygame.transform.scale(sprite, (w, h))
        return sprite

    def get_background(self, world: int, level: int):
        return self._backgrounds.get(f"{world}-{level}")

    def get_ui(self, key: str):
        return self._ui.get(key)

    def get_sheet(self, name: str):
        return self._sheets.get(name)

    def extract_tile(self, sheet_name: str, x: int, y: int,
                     w: int = TILE_SIZE, h: int = TILE_SIZE,
                     colorkey=None):
        sheet = self._sheets.get(sheet_name)
        if sheet is None:
            s = pygame.Surface((w, h), pygame.SRCALPHA)
            s.fill((255, 0, 255, 200))
            return s
        surf = pygame.Surface((w, h), pygame.SRCALPHA)
        surf.blit(sheet, (0, 0), (x, y, w, h))
        if colorkey:
            surf.set_colorkey(colorkey)
        elif sheet.get_bitsize() != 32:
            surf.set_colorkey(surf.get_at((0, 0)))
        return surf
