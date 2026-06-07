"""star.py — Stella dell'invincibilità."""

from ..base_entity import BaseEntity, AnimationState
from ...core.physics import PhysicsEngine
from ...core.asset_manager import AssetManager
from ...core.audio_manager import AudioManager


class Star(BaseEntity):
    WIDTH  = 14
    HEIGHT = 14

    def __init__(self, x: float, y: float):
        super().__init__(x, y)
        self._physics    = PhysicsEngine()
        self.body.vel[0] = 2.0
        self.body.vel[1] = -6.0
        self._setup_animations()

    def _setup_animations(self):
        a = AssetManager()
        self._animations["spin"] = AnimationState(
            [a.get_sprite("items", f"star_{i}") for i in range(1, 5)], fps=8.0
        )

    def _get_anim_key(self) -> str:
        return "spin"

    def update(self, dt: float, solid_rects=None, **kwargs):
        self._physics.apply_gravity(self.body)
        if solid_rects:
            result = self._physics.move_and_collide(self.body, solid_rects)
            if result.hit_bottom:
                self.body.vel[1] = -5.0
            if result.hit_left or result.hit_right:
                self.body.vel[0] *= -1
        else:
            self.body.pos[0] += self.body.vel[0]
            self.body.pos[1] += self.body.vel[1]
            self.body.update_aabb()
        self._update_animation(dt)

    def collect(self, mario):
        AudioManager().powerup("star")
        mario.get_star(600)
        mario.add_score(1000)
        self.to_remove = True
