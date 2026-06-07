"""
bullet_bill.py — Bullet Bill: proiettile sparato dai cannoni.

Si muove orizzontalmente a velocità costante.
Può essere schiacciato (stomp) o colpito da fuoco.
Il Cannon che lo genera è gestito come tile separato in tiles.py.
"""

import os
import pygame
from ..base_entity import BaseEntity, AnimationState
from ...settings import ASSETS_DIR


class BulletBill(BaseEntity):
    """
    Bullet Bill: vola orizzontale a velocità fissa.
    - Stomp: ucciso (Mario rimbalza)
    - Fireball / stella: ucciso
    - Muri solidi: rimbalza (cambia direzione)
    """

    WIDTH    = 14
    HEIGHT   = 12
    SPEED    = 2.8
    DEATH_DURATION = 20

    def __init__(self, x: float, y: float, direction: int = -1):
        super().__init__(x, y)
        self.body.affected_by_gravity = False
        self.direction    = direction
        self.body.vel[0]  = self.SPEED * direction
        self.facing_right = direction > 0
        self.score_value  = 200
        self._dying       = False
        self._death_timer = 0
        self._setup_animations()

    def _load_sprite(self, fname: str) -> pygame.Surface:
        # Prima cerca in assets/sprites/misc/cannon/
        for base in ("sprites/misc/cannon", "sprites/enemies/cannon"):
            path = os.path.join(ASSETS_DIR, base, fname)
            try:
                return pygame.image.load(path).convert_alpha()
            except Exception:
                pass
        s = pygame.Surface((16, 12), pygame.SRCALPHA)
        s.fill((40, 40, 40, 220))
        return s

    def _setup_animations(self):
        r = self._load_sprite("cannon-bullet-right.png")
        l = self._load_sprite("cannon-bullet-left.png")
        self._animations["fly_r"] = AnimationState([r], fps=1)
        self._animations["fly_l"] = AnimationState([l], fps=1)
        self._animations["die"]   = AnimationState([r], fps=1, loop=False)

    def _get_anim_key(self) -> str:
        if self._dying:
            return "die"
        return "fly_r" if self.direction > 0 else "fly_l"

    def update(self, dt: float, solid_rects=None, **kwargs):
        if self._dying:
            self._death_timer -= 1
            if self._death_timer <= 0:
                self.to_remove = True
            self._update_animation(dt)
            return

        self.body.pos[0] += self.body.vel[0]
        self.body.update_aabb()
        self._update_animation(dt)

    def stomp(self):
        self._start_death()

    def hit_by_fireball(self):
        self._start_death()

    def _start_death(self):
        if not self._dying:
            self._dying       = True
            self.alive        = False
            self._death_timer = self.DEATH_DURATION

    def draw(self, surface: pygame.Surface, camera):
        sprite = self.current_sprite
        if sprite is None:
            return
        sx, sy = camera.world_to_screen(self.body.x, self.body.y)
        off_x = (sprite.get_width()  - self.body.aabb.w) // 2
        off_y =  sprite.get_height() - self.body.aabb.h
        surface.blit(sprite, (int(sx) - off_x, int(sy) - off_y))
