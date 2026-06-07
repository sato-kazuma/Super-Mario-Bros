"""
_animation.py — _AnimMixin: caricamento animazioni e rendering Mario.
"""
import os
import pygame
from ...settings import ASSETS_DIR, MARIO_WALK_SPEED
from ...core.debug_logger import dbg
from ..base_entity import AnimationState
from ._states import MarioState


class _AnimMixin:
    """Mixin: setup animazioni, get_anim_key, draw."""

    _SPRITE_PATH_MAP = {
        "small": {
            "stand": "small_mario/small_walking/right/small_mario_walking_anim1_and_stop_right.png",
            "walk1": "small_mario/small_walking/right/small_mario_walking_anim2_right.png",
            "walk2": "small_mario/small_walking/right/small_mario_walking_anim3_right.png",
            "run":   "small_mario/small_walking/right/small_mario_walking_anim4_right.png",
            "jump":  "small_mario/small_walking/right/small_mario_jumping_right.png",
            "skid":  "small_mario/small_walking/right/small_mario_about_to_stop_right.png",
            "die":   "mario_dead.png",
        },
        "big": {
            "stand":  "big_mario/walking/walking_right/big_mario_walkin_animation_1_and_stop_right.png",
            "walk1":  "big_mario/walking/walking_right/big_mario_walkin_animation_2_right.png",
            "walk2":  "big_mario/walking/walking_right/big_mario_walkin_animation_3_right.png",
            "run":    "big_mario/walking/walking_right/big_mario_walkin_animation_4_right.png",
            "jump":   "big_mario/walking/walking_right/big_mario_jumping_right.png",
            "skid":   "big_mario/walking/walking_right/big_mario_about_to_stop_walking_right.png",
            "duck_r": "big_mario/walking/walking_right/big_mario_pressing_down_right.png",
            "duck_l": "big_mario/walking/walking_left/big_mario_pressing_down_left.png",
        },
        "fire": {
            "stand":  "fire_mario/fire_mario_walking/fire_mario_walking_right/fire_mario_walkin_animation_1_at_Rest_right.png",
            "walk1":  "fire_mario/fire_mario_walking/fire_mario_walking_right/fire_mario_walkin_animation_2_right.png",
            "walk2":  "fire_mario/fire_mario_walking/fire_mario_walking_right/fire_mario_walkin_animation_3_right.png",
            "run":    "fire_mario/fire_mario_walking/fire_mario_walking_right/fire_mario_walkin_animation_4_right.png",
            "jump":   "fire_mario/fire_mario_walking/fire_mario_walking_right/fire_mario_jumping_right.png",
            "skid":   "fire_mario/fire_mario_walking/fire_mario_walking_right/fire_mario_about_to_stop_walking_right.png",
            "duck_r": "fire_mario/fire_mario_walking/fire_mario_walking_right/fire_mario_pressing_down_right.png",
            "duck_l": "fire_mario/fire_mario_walking/fire_mario_walking_left/fire_mario_pressing_down_left.png",
        },
    }

    def _build_anim(self, group, keys, fps=8.0, loop=True):
        frames = [self._assets.get_sprite(group, k) for k in keys]
        return AnimationState(frames, fps, loop)

    def _load_src(self, state, name):
        rel = self._SPRITE_PATH_MAP.get(state, {}).get(name)
        if rel:
            path = os.path.join(ASSETS_DIR, "sprites", "mario", rel)
            if os.path.isfile(path):
                try:
                    return pygame.image.load(path).convert_alpha()
                except Exception as e:
                    dbg("Mario", "load err %s/%s: %s" % (state, name, e))
        gmap = {"small": "mario_small", "big": "mario_big", "fire": "mario_fire"}
        kmap = {"stand": "stand_r", "walk1": "walk1_r", "walk2": "walk2_r",
                "run": "run_r", "jump": "jump_r", "skid": "skid_r", "die": "die"}
        return self._assets.get_sprite(gmap.get(state, "mario_small"),
                                       kmap.get(name, "stand_r"))

    def _src_anim(self, state, names, fps=8.0, loop=True):
        return AnimationState([self._load_src(state, n) for n in names], fps, loop)

    def _mirror(self, anim):
        fps = 60.0 / anim.frame_duration if anim.frame_duration > 0 else 8.0
        return AnimationState(
            [pygame.transform.flip(f, True, False) for f in anim.frames],
            fps, anim.loop)

    def _load_duck_anim(self, state, key):
        rel = self._SPRITE_PATH_MAP.get(state, {}).get(key)
        if rel:
            path = os.path.join(ASSETS_DIR, "sprites", "mario", rel)
            if os.path.isfile(path):
                try:
                    surf = pygame.image.load(path).convert_alpha()
                    return AnimationState([surf], fps=1, loop=False)
                except Exception:
                    pass
        base = self._animations.get(("big" if state == "big" else "fire") + "_stand_r")
        if base:
            return (self._mirror(base) if key.endswith("_l")
                    else AnimationState(list(base.frames), fps=1, loop=False))
        return AnimationState([], fps=1)

    def _setup_animations(self):
        for prefix, fps_w, fps_r in [("small", 20, 28), ("big", 16, 22), ("fire", 16, 22)]:
            self._animations[f"{prefix}_stand_r"] = self._src_anim(prefix, ["stand"])
            self._animations[f"{prefix}_walk_r"]  = self._src_anim(prefix, ["walk1","walk2","stand","walk2"], fps=fps_w)
            self._animations[f"{prefix}_run_r"]   = self._src_anim(prefix, ["run","walk1","walk2","walk1"],   fps=fps_r)
            self._animations[f"{prefix}_jump_r"]  = self._src_anim(prefix, ["jump"],  loop=False)
            self._animations[f"{prefix}_skid_r"]  = self._src_anim(prefix, ["skid"],  loop=False)
            for s in ["stand_r", "walk_r", "run_r", "jump_r", "skid_r"]:
                self._animations[f"{prefix}_{s.replace('_r','_l')}"] = \
                    self._mirror(self._animations[f"{prefix}_{s}"])
        # Die (solo small)
        self._animations["small_die"] = self._src_anim("small", ["die"], loop=False)
        # Duck (big e fire)
        for prefix in ("big", "fire"):
            self._animations[f"{prefix}_duck_r"] = self._load_duck_anim(prefix, "duck_r")
            self._animations[f"{prefix}_duck_l"] = self._load_duck_anim(prefix, "duck_l")

    def _get_anim_key(self):
        prefix = self._visual_state or self.mario_state
        if self.is_dead:
            return "small_die"
        d = "r" if self.facing_right else "l"
        if self._ducking and self.body.on_ground and prefix in (MarioState.BIG, MarioState.FIRE):
            k = f"{prefix}_duck_{d}"
            if k in self._animations:
                return k
        if self._skidding:
            return f"{prefix}_skid_{d}"
        if not self.body.on_ground:
            return f"{prefix}_jump_{d}"
        vx = abs(self.body.vel[0])
        if vx > MARIO_WALK_SPEED + 0.1:
            return f"{prefix}_run_{d}"
        if vx > 0.2:
            return f"{prefix}_walk_{d}"
        return f"{prefix}_stand_{d}"

    def draw(self, surface, camera):
        key   = self._get_anim_key()
        anim  = self._animations.get(key)
        if anim is None or not anim.frames:
            return
        sprite = anim.current_frame
        if sprite is None:
            return
        if self.is_dead:
            sx, sy = camera.world_to_screen(self.body.x, self.body.y)
            surface.blit(sprite, (int(sx), int(sy)))
            return
        if self._invincible_timer > 0 and (self._blink_counter // 3) % 2 == 1:
            return
        sx, sy = camera.world_to_screen(self.body.x, self.body.y)
        off_x  = (sprite.get_width()  - self.body.aabb.w) // 2
        off_y  =  sprite.get_height() - self.body.aabb.h
        dx, dy = int(sx) - off_x, int(sy) - off_y
        if self._star_active:
            cols = [(255,80,80),(255,200,80),(80,255,80),(80,220,255),(180,80,255),(255,255,80)]
            r, g, b = cols[(self._star_timer // 5) % len(cols)]
            tinted = sprite.copy()
            tinted.fill((r, g, b, 0), special_flags=pygame.BLEND_RGBA_ADD)
            surface.blit(tinted, (dx, dy))
        else:
            surface.blit(sprite, (dx, dy))
