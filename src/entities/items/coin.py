"""coin.py — Moneta animata nel mondo."""

from ..base_entity import BaseEntity, AnimationState
from ...core.physics import PhysicsEngine
from ...core.asset_manager import AssetManager
from ...core.audio_manager import AudioManager


class Coin(BaseEntity):
    WIDTH  = 10
    HEIGHT = 14

    def __init__(self, x: float, y: float, from_block: bool = False):
        super().__init__(x, y)
        self.body.affected_by_gravity = True
        self.collected = False
        self._physics  = PhysicsEngine()

        if from_block:
            self.body.vel[1] = -6.0
            self._bouncing   = True
            self._bounce_timer = 40
        else:
            self.body.affected_by_gravity = False   # rimane fissa in posizione
            self._bouncing     = False
            self._bounce_timer = 0

        self._setup_animations()

    def _setup_animations(self):
        a = AssetManager()
        self._animations["spin"] = AnimationState(
            [a.get_sprite("items", "coin_1"), a.get_sprite("items", "coin_2"),
             a.get_sprite("items", "coin_3"), a.get_sprite("items", "coin_2")],
            fps=8.0
        )

    def _get_anim_key(self) -> str:
        return "spin"

    def update(self, dt: float, solid_rects=None, **kwargs):
        if self._bouncing:
            self._physics.apply_gravity(self.body)
            self.body.pos[1] += self.body.vel[1]
            self.body.update_aabb()
            self._bounce_timer -= 1
            if self._bounce_timer <= 0:
                self.to_remove = True
        self._update_animation(dt)

    def collect(self, mario):
        if not self.collected:
            self.collected = True
            AudioManager().coin()
            mario.add_coin()
            mario.add_score(100)   # ogni moneta raccolta da terra vale 100 punti
            self.to_remove = True
