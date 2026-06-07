"""fireball.py — Palla di fuoco sparata da Fire Mario."""

import os
import pygame
from ..base_entity import BaseEntity, AnimationState
from ...core.physics import PhysicsEngine
from ...settings import ASSETS_DIR, TILE_SIZE


def _load_droplet_frames():
    """Carica i 4 frame da small_fire_droplet/."""
    d = os.path.join(ASSETS_DIR, "sprites", "enemies", "small_fire_droplet")
    frames = []
    for i in range(1, 5):
        p = os.path.join(d, f"fire_droplet_anim{i}.png")
        if os.path.isfile(p):
            try:
                frames.append(pygame.image.load(p).convert_alpha())
            except Exception:
                pass
    return frames


class Fireball(BaseEntity):
    WIDTH   = 8
    HEIGHT  = 8
    MAX_BOUNCES = 3

    def __init__(self, x: float, y: float, direction: int):
        super().__init__(x, y)
        self._physics    = PhysicsEngine()
        self.direction   = direction
        self.facing_right = direction > 0
        self.body.vel[0] = 5.5 * direction
        self.body.vel[1] = 1.5
        self._bounces    = 0
        self._setup_animations()

    def _setup_animations(self):
        frames = _load_droplet_frames()
        if frames:
            self._animations["roll"] = AnimationState(frames, fps=10)
        else:
            # fallback quadrato arancione
            fb = pygame.Surface((8, 8), pygame.SRCALPHA)
            fb.fill((255, 140, 0, 220))
            self._animations["roll"] = AnimationState([fb], fps=1)

    def _get_anim_key(self) -> str:
        return "roll"

    def update(self, dt: float, solid_rects=None, **kwargs):
        self._physics.apply_gravity(self.body)

        if solid_rects:
            result = self._physics.move_and_collide(self.body, solid_rects)
            if result.hit_bottom:
                self._bounces += 1
                if self._bounces >= self.MAX_BOUNCES:
                    self.to_remove = True
                else:
                    self.body.vel[1] = -4.0
            if result.hit_left or result.hit_right:
                self.to_remove = True
        else:
            self.body.pos[0] += self.body.vel[0]
            self.body.pos[1] += self.body.vel[1]
            self.body.update_aabb()

        if self.body.y > 400:
            self.to_remove = True

        self._update_animation(dt)

    def draw(self, surface: pygame.Surface, camera):
        sprite = self.current_sprite
        if sprite is None:
            return
        sx, sy = camera.world_to_screen(self.body.pos[0], self.body.pos[1])
        off_x = (sprite.get_width()  - self.body.aabb.w) // 2
        off_y =  sprite.get_height() - self.body.aabb.h
        surface.blit(sprite, (int(sx) - off_x, int(sy) - off_y))
