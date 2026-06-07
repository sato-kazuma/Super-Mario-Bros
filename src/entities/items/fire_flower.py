"""fire_flower.py — Fiore di fuoco: dà il potere Fire."""

import os
import pygame
from ..base_entity import BaseEntity, AnimationState
from ...core.asset_manager import AssetManager
from ...core.audio_manager import AudioManager
from ...settings import TILE_SIZE, ASSETS_DIR

# Caricamento lazy dei 4 frame PNG
_flower_frames = None

def _get_flower_frames():
    global _flower_frames
    if _flower_frames is None:
        items_dir = os.path.join(ASSETS_DIR, "sprites", "items")
        frames = []
        for i in range(1, 5):
            p = os.path.join(items_dir, f"fire_flower_{i}.png")
            try:
                frames.append(pygame.image.load(p).convert_alpha())
            except Exception:
                frames.append(None)
        # Fallback: usa sprites dallo sheet se i PNG mancano
        if all(f is None for f in frames):
            _flower_frames = False
        else:
            _flower_frames = [f for f in frames if f is not None]
    return _flower_frames if _flower_frames else None


class FireFlower(BaseEntity):
    WIDTH  = 14
    HEIGHT = 14

    def __init__(self, x: float, y: float):
        super().__init__(x, y)
        self.body.affected_by_gravity = False
        self._emerged  = False
        self._emerge_y = y - TILE_SIZE
        self._frame_idx   = 0
        self._frame_timer = 0.0
        self._FPS         = 8.0
        self._png_frames  = _get_flower_frames()
        if self._png_frames is None:
            self._setup_fallback()

    def _setup_fallback(self):
        a = AssetManager()
        self._animations["bloom"] = AnimationState(
            [a.get_sprite("items", "fire_flower_1"),
             a.get_sprite("items", "fire_flower_2"),
             a.get_sprite("items", "fire_flower_1"),
             a.get_sprite("items", "fire_flower_2")],
            fps=self._FPS
        )

    def _get_anim_key(self) -> str:
        return "bloom"

    def update(self, dt: float, solid_rects=None, **kwargs):
        if not self._emerged:
            self.body.pos[1] -= 1.0
            self.body.update_aabb()
            if self.body.y <= self._emerge_y:
                self.body.pos[1] = self._emerge_y
                self._emerged = True
        if self._png_frames:
            self._frame_timer += dt
            if self._frame_timer >= 1.0 / self._FPS:
                self._frame_timer -= 1.0 / self._FPS
                self._frame_idx = (self._frame_idx + 1) % len(self._png_frames)
        else:
            self._update_animation(dt)

    def draw(self, surface: pygame.Surface, camera):
        if self._png_frames:
            sx, sy = camera.world_to_screen(self.body.pos[0], self.body.pos[1])
            spr = self._png_frames[self._frame_idx]
            surface.blit(spr, (int(sx), int(sy)))
        else:
            super().draw(surface, camera)

    def collect(self, mario):
        from ..mario import MarioState
        AudioManager().powerup("flower")
        if mario.mario_state == MarioState.FIRE:
            mario.combo_hit()
        else:
            mario.get_fire_power()
            mario.add_score(1000)
        self.to_remove = True
