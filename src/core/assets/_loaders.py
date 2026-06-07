"""
_loaders.py — _LoadersMixin: tutto il caricamento sprite per AssetManager.
"""
import os
import pygame
from typing import Optional, Tuple
from ..debug_logger import dbg
from ...settings import (
    ASSET_PATHS, ASSETS_DIR, TILE_SIZE,
    MARIO_SMALL_SPRITES, MARIO_BIG_SPRITES, MARIO_FIRE_SPRITES,
    GOOMBA_SPRITES, KOOPA_GREEN_SPRITES, KOOPA_RED_SPRITES, PIRANHA_SPRITES,
    BLOCK_SPRITES, ITEM_SPRITES, MISC_SPRITES,
)


class _LoadersMixin:
    """Mixin: metodi di caricamento sprite — PNG individuali, sheet legacy, background."""

    # ------------------------------------------------------------------
    # Helpers interni
    # ------------------------------------------------------------------

    def _load_png(self, path: str,
                  scale_to: Optional[Tuple[int, int]] = None
                  ) -> Optional[pygame.Surface]:
        if not os.path.isfile(path):
            return None
        try:
            surf = pygame.image.load(path).convert_alpha()
            if scale_to and surf.get_size() != scale_to:
                surf = pygame.transform.scale(surf, scale_to)
            return surf
        except Exception as e:
            dbg("AssetMgr", "ERR %s: %s" % (os.path.basename(path), e))
            return None

    def _crop(self, surf: pygame.Surface,
              x: int, y: int, w: int, h: int) -> pygame.Surface:
        out = pygame.Surface((w, h), pygame.SRCALPHA)
        out.blit(surf, (0, 0), (x, y, w, h))
        return out

    def _set(self, group: str, key: str, surf: Optional[pygame.Surface]):
        if surf is None:
            return
        if group not in self._sprites:
            self._sprites[group] = {}
        self._sprites[group][key] = surf

    # ------------------------------------------------------------------
    # Sheet legacy
    # ------------------------------------------------------------------

    def _load_sheet(self, name: str, path: str):
        try:
            surf = pygame.image.load(path).convert_alpha()
        except Exception:
            try:
                surf = pygame.image.load(path).convert()
                surf.set_colorkey(surf.get_at((0, 0)))
            except Exception:
                surf = pygame.Surface((256, 256), pygame.SRCALPHA)
        self._sheets[name] = surf

    def _extract_group(self, group_name: str, sheet_name: str, sprite_map):
        sheet = self._sheets.get(sheet_name)
        if sheet is None:
            return
        if group_name not in self._sprites:
            self._sprites[group_name] = {}
        for key, (x, y, w, h) in sprite_map.items():
            try:
                surf = pygame.Surface((w, h), pygame.SRCALPHA)
                surf.blit(sheet, (0, 0), (x, y, w, h))
                if sheet.get_bitsize() != 32:
                    ck = sheet.get_colorkey()
                    if ck:
                        surf.set_colorkey(ck)
                    else:
                        surf.set_colorkey(surf.get_at((0, 0)))
                if surf.get_at((w // 2, h // 2)).a > 0:
                    self._sprites[group_name][key] = surf
            except Exception:
                pass

    def _generate_flipped(self, group_name: str):
        if group_name not in self._sprites:
            return
        originals = dict(self._sprites[group_name])
        for key, surf in originals.items():
            if key.endswith("_r"):
                left_key = key[:-2] + "_l"
                if left_key not in self._sprites[group_name]:
                    self._sprites[group_name][left_key] = \
                        pygame.transform.flip(surf, True, False)

    # ------------------------------------------------------------------
    # PNG individuali
    # ------------------------------------------------------------------

    def _load_individual_sprites(self):
        """Carica tutti i PNG dalla nuova struttura assets/sprites/."""
        sp = os.path.join(ASSETS_DIR, "sprites")
        T  = TILE_SIZE

        # BLOCCHI
        bk  = os.path.join(sp, "blocks")
        brk = os.path.join(bk, "brick")
        self._set("blocks", "ground_ow",
            self._load_png(os.path.join(brk, "unbreakable", "terrain_block_unbreakable.png"), (T, T)))
        self._set("blocks", "ground_ug",
            self._load_png(os.path.join(brk, "breakable", "underground_breakable_terrain.png"), (T, T)))
        self._set("blocks", "brick_ow",
            self._load_png(os.path.join(brk, "breakable", "normal_breakable_brick.png"), (T, T)))
        self._set("blocks", "brick_ug",
            self._load_png(os.path.join(brk, "breakable", "undergounrd_breakable_brick.png"), (T, T)))
        self._set("blocks", "brick_ow_hit",
            self._load_png(os.path.join(bk, "power_up_block", "powerup-brick-after-being-hit.png"), (T, T)))

        qb = os.path.join(bk, "power_up_block")
        q_sheet = self._load_png(os.path.join(qb, "powerup_sprite_sheet_animation.png"))
        if q_sheet is not None:
            for prefix in ("question_ow", "question_ug"):
                self._set("blocks", f"{prefix}_init", self._crop(q_sheet, 0, 0, T, T))
                self._set("blocks", f"{prefix}_hit",  self._crop(q_sheet, T, 0, T, T))
        q_done = self._load_png(os.path.join(qb, "powerup_ised.png"), (T, T))
        for key in ("question_ow_done", "question_ow_done2", "question_ug_done"):
            self._set("blocks", key, q_done)

        # Castle brick — in ENTRAMBI blocks e misc
        cw = self._load_png(os.path.join(bk, "castle", "wall.png"))
        if cw is not None:
            cw_tile = self._crop(cw, 0, 0, T, T)
            self._set("blocks", "castle_brick", cw_tile)
            self._set("misc",   "castle_brick", cw_tile)
        else:
            fb = pygame.Surface((T, T), pygame.SRCALPHA)
            fb.fill((120, 60, 60, 255))
            self._set("blocks", "castle_brick", fb)
            self._set("misc",   "castle_brick", fb)

        # Ascia
        axe_dir = os.path.join(sp, "environment", "axe_final_level_bowser_castle")
        axe1 = self._load_png(os.path.join(axe_dir, "axe_anim1.png"), (T, T))
        axe2 = self._load_png(os.path.join(axe_dir, "axe_anim_2.png"), (T, T))
        if axe1:
            self._set("misc", "axe",   axe1)
            self._set("misc", "axe_2", axe2 or axe1)
        else:
            fa = pygame.Surface((T, T), pygame.SRCALPHA)
            fa.fill((220, 80, 0, 230))
            self._set("misc", "axe",   fa)
            self._set("misc", "axe_2", fa)

        # Bridge
        bridge = self._load_png(os.path.join(bk, "terrain", "bridge_bowser_level.png"), (T, T))
        if bridge:
            self._set("misc", "bridge_tile", bridge)
        else:
            fb2 = pygame.Surface((T, T), pygame.SRCALPHA)
            fb2.fill((139, 90, 43, 255))
            self._set("misc", "bridge_tile", fb2)

        # Flagpole
        fp = self._load_png(
            os.path.join(sp, "environment", "flagpole_component", "flagpole.png"), (T, T))
        if fp:
            self._set("misc", "flagpole", fp)

        # Tubi
        pipe = self._load_png(os.path.join(sp, "pipes", "green_pipes", "short_pipe_up.png"))
        if pipe is not None:
            self._set("misc", "pipe_top_l",  self._crop(pipe, 0, 0, T, T))
            self._set("misc", "pipe_top_r",  self._crop(pipe, T, 0, T, T))
            self._set("misc", "pipe_body_l", self._crop(pipe, 0, T, T, T))
            self._set("misc", "pipe_body_r", self._crop(pipe, T, T, T, T))

        # Items
        coin_dir = os.path.join(sp, "items", "coin")
        for i, fn in enumerate(["coin_anim1.png","coin_anim2.png",
                                 "coin_anim3.png","coin_anim4.png"], 1):
            self._set("items", f"coin_{i}",
                self._load_png(os.path.join(coin_dir, fn), (T, T)))

        pw = os.path.join(sp, "items", "powerup")
        self._set("items", "mushroom_red",
            self._load_png(os.path.join(pw, "grow_mushroom", "mushroom_grow_anim_1.png"), (T, T)))
        self._set("items", "mushroom_1up",
            self._load_png(os.path.join(pw, "1up", "mushroom_1up_anim_1.png"), (T, T)))
        for i in range(1, 5):
            self._set("items", f"fire_flower_{i}",
                self._load_png(os.path.join(pw, "fire_flower", f"fire_flower_{i}.png"), (T, T)))
            self._set("items", f"star_{i}",
                self._load_png(os.path.join(pw, "star", f"star_{i}.png"), (T, T)))

        # Goomba
        gm = os.path.join(sp, "enemies", "goomba", "normal")
        self._set("goomba", "walk1",
            self._load_png(os.path.join(gm, "goomba_animation_1.png"), (T, T)))
        self._set("goomba", "walk2",
            self._load_png(os.path.join(gm, "goomba_animation_2.png"), (T, T)))
        sq_raw = self._load_png(os.path.join(gm, "goomba_squished.png"))
        if sq_raw is not None:
            sq_s = pygame.transform.scale(sq_raw, (T, T // 2))
            sq   = pygame.Surface((T, T), pygame.SRCALPHA)
            sq.blit(sq_s, (0, T // 2))
            self._set("goomba", "squished", sq)

        # Koopa verde
        kg = os.path.join(sp, "enemies", "koopa", "ground", "green_koopa")
        kg_sheet = self._load_png(os.path.join(kg, "green_koopa_idle_spritesheet.png"))
        if kg_sheet is not None:
            f1 = pygame.transform.scale(self._crop(kg_sheet, 0,  0, 16, 15), (T, T * 2))
            f2 = pygame.transform.scale(self._crop(kg_sheet, 16, 0, 16, 15), (T, T * 2))
            self._set("koopa_green", "walk1",   f1)
            self._set("koopa_green", "walk2",   f2)
            self._set("koopa_green", "walk1_r", pygame.transform.flip(f1, True, False))
            self._set("koopa_green", "walk2_r", pygame.transform.flip(f2, True, False))
        kg_emerge = self._load_png(os.path.join(kg, "green_koopa_about_to_emerge.png"), (T, T))
        for key in ("shell", "shell_spin1", "shell_spin2"):
            self._set("koopa_green", key, kg_emerge)

        # Koopa rosso
        kr = os.path.join(sp, "enemies", "koopa", "ground", "red_koopa")
        kr1 = self._load_png(os.path.join(kr, "right", "red_koopa_anim_1_right.png"), (T, T * 2))
        kr2 = self._load_png(os.path.join(kr, "right", "red_koopa_anim_2_right.png"), (T, T * 2))
        if kr1:
            self._set("koopa_red", "walk1",   pygame.transform.flip(kr1, True, False))
            self._set("koopa_red", "walk2",   pygame.transform.flip(kr2 or kr1, True, False))
            self._set("koopa_red", "walk1_r", kr1)
            self._set("koopa_red", "walk2_r", kr2 or kr1)
        kr_shell = self._load_png(os.path.join(kr, "right", "red_koopa_anim_1_right.png"), (T, T))
        for key in ("shell", "shell_spin1", "shell_spin2"):
            self._set("koopa_red", key, kr_shell)

        # Piranha
        pp = os.path.join(sp, "enemies", "pianta_piranha", "piranha_plant_green")
        self._set("piranha", "open",
            self._load_png(os.path.join(pp, "green_plant_anim_1.png"), (T, T)))
        self._set("piranha", "closed",
            self._load_png(os.path.join(pp, "green_plant_anim_2.png"), (T, T)))

        # Decorazioni menu
        env = os.path.join(sp, "environment")
        for key, fname in [
                ("bush_l",  "bush/bush-small.png"),
                ("bush_m",  "bush/bush-medium.png"),
                ("bush_r",  "bush/bush-small.png"),
                ("cloud_l", "cloud/cloud-small.png"),
                ("cloud_m", "cloud/cloud-large.png"),
                ("cloud_r", "cloud/cloud-small.png")]:
            self._set("misc", key, self._load_png(os.path.join(env, fname)))

        # Mario stand_r per HUD/menu
        mario = os.path.join(sp, "mario")
        self._set("mario_small", "stand_r",
            self._load_png(os.path.join(mario, "small_mario", "small_walking", "right",
                "small_mario_walking_anim1_and_stop_right.png")))
        self._set("mario_big", "stand_r",
            self._load_png(os.path.join(mario, "big_mario", "walking", "walking_right",
                "big_mario_walkin_animation_1_and_stop_right.png")))

        dbg("AssetMgr", "Sprite individuali caricati da nuova struttura.")

    def _load_backgrounds(self):
        bg_dir = ASSET_PATHS["bg_dir"]
        for world in range(1, 9):
            for level in range(1, 5):
                path = os.path.join(bg_dir, f"{world}-{level}.png")
                if os.path.exists(path):
                    try:
                        surf   = pygame.image.load(path).convert()
                        sample = surf.get_at((surf.get_width() // 2,
                                              surf.get_height() // 2))
                        if not (sample[0] == 0 and sample[1] == 0 and sample[2] == 0):
                            self._backgrounds[f"{world}-{level}"] = surf
                    except Exception:
                        pass
