"""
_fireball.py — BowserFireball: proiettile lanciato da Bowser.
"""
import os
import pygame
from ...base_entity import BaseEntity, AnimationState
from ....settings import ASSETS_DIR


class BowserFireball(BaseEntity):
    """Palla di fuoco di Bowser: vola orizzontalmente con leggera traiettoria."""

    WIDTH  = 10
    HEIGHT = 10
    SPEED  = 3.0

    def __init__(self, x: float, y: float, direction: int = -1):
        super().__init__(x, y)
        self.body.affected_by_gravity = False
        self.direction    = direction
        self.body.vel[0]  = self.SPEED * direction
        self.body.vel[1]  = 0.5
        self.score_value  = 0
        self.facing_right = direction > 0
        self._life        = 180
        self._setup_animations()

    def _load_frames_dir(self, sub: str) -> list:
        d = os.path.join(ASSETS_DIR, "sprites", "enemies", "bowser",
                         "bowser_fireball", sub)
        frames = []
        if os.path.isdir(d):
            for fn in sorted(f for f in os.listdir(d)
                             if f.endswith(".png") and "spritesheet" not in f):
                try:
                    frames.append(pygame.image.load(
                        os.path.join(d, fn)).convert_alpha())
                except Exception:
                    pass
        return frames

    def _setup_animations(self):
        r_frames = self._load_frames_dir("right")
        if not r_frames:
            fb = pygame.Surface((12, 12), pygame.SRCALPHA)
            fb.fill((255, 120, 0, 220))
            r_frames = [fb]
        l_frames = self._load_frames_dir("left") or [
            pygame.transform.flip(f, True, False) for f in r_frames]
        self._animations["fly_r"] = AnimationState(r_frames, fps=8)
        self._animations["fly_l"] = AnimationState(l_frames, fps=8)

    def _get_anim_key(self) -> str:
        return "fly_r" if self.facing_right else "fly_l"

    def update(self, dt: float, solid_rects=None, **kwargs):
        self._life -= 1
        if self._life <= 0:
            self.to_remove = True
            return
        self.body.pos[0] += self.body.vel[0]
        self.body.pos[1] += self.body.vel[1]
        self.body.update_aabb()
        self._update_animation(dt)

    def stomp(self):
        self.to_remove = True

    def hit_by_fireball(self):
        self.to_remove = True

    def draw(self, surface: pygame.Surface, camera):
        sprite = self.current_sprite
        if sprite is None:
            return
        sx, sy = camera.world_to_screen(self.body.x, self.body.y)
        if not self.facing_right:
            sprite = pygame.transform.flip(sprite, True, False)
        surface.blit(sprite, (int(sx), int(sy)))
