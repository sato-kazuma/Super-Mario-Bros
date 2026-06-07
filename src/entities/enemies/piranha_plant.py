"""
piranha_plant.py — Piranha Plant: emerge dal tubo a intervalli regolari.
Non può essere eliminata con lo stomp; solo il fuoco la ferma.
"""

import pygame
from ..base_entity import BaseEntity, AnimationState
from ...core.asset_manager import AssetManager
from ...settings import TILE_SIZE


class PiranhaPlant(BaseEntity):
    """
    Piranha Plant: emerge/si ritira dal tubo ciclicamente.
    Danneggia Mario se visibile. Non reagisce allo stomp.
    """

    WIDTH  = 16
    HEIGHT = 24

    EMERGE_DURATION = 120   # frame fuori dal tubo
    HIDE_DURATION   = 80    # frame dentro al tubo
    ANIM_FPS        = 3.0

    def __init__(self, x: float, y: float, pipe_top_y: float,
                 initial_delay: int = 60):
        super().__init__(x, y)
        self.body.affected_by_gravity = False
        self.body.vel = [0.0, 0.0]

        self._pipe_top_y = pipe_top_y
        self._emerge_y   = pipe_top_y - self.HEIGHT + TILE_SIZE
        self._hide_y     = pipe_top_y + TILE_SIZE

        self.body.pos[1] = self._hide_y
        self.body.update_aabb()

        self._phase       = "hiding"
        self._phase_timer = initial_delay
        self._visible     = False
        self.score_value  = 0
        self._setup_animations()

    def _setup_animations(self):
        a = AssetManager()
        self._animations["open"]   = AnimationState([a.get_sprite("piranha", "open")],  fps=2)
        self._animations["closed"] = AnimationState([a.get_sprite("piranha", "closed")], fps=1)
        self._animations["bite"]   = AnimationState(
            [a.get_sprite("piranha", "open"), a.get_sprite("piranha", "closed")],
            fps=self.ANIM_FPS
        )

    def _get_anim_key(self) -> str:
        return "bite" if self._phase == "out" else "closed"

    def update(self, dt: float, solid_rects=None, **kwargs):
        self._phase_timer -= 1

        if self._phase == "hiding":
            self._visible = False
            if self._phase_timer <= 0:
                self._phase, self._phase_timer = "emerging", 20

        elif self._phase == "emerging":
            self._visible = True
            progress = 1.0 - (self._phase_timer / 20.0)
            self.body.pos[1] = self._hide_y + (self._emerge_y - self._hide_y) * progress
            if self._phase_timer <= 0:
                self.body.pos[1] = self._emerge_y
                self._phase, self._phase_timer = "out", self.EMERGE_DURATION

        elif self._phase == "out":
            if self._phase_timer <= 0:
                self._phase, self._phase_timer = "retreating", 20

        elif self._phase == "retreating":
            progress = 1.0 - (self._phase_timer / 20.0)
            self.body.pos[1] = self._emerge_y + (self._hide_y - self._emerge_y) * progress
            if self._phase_timer <= 0:
                self.body.pos[1] = self._hide_y
                self._phase, self._phase_timer = "hiding", self.HIDE_DURATION

        self.body.update_aabb()
        self._update_animation(dt)

    def draw(self, surface: pygame.Surface, camera):
        if self._visible:
            super().draw(surface, camera)

    def hit_by_fireball(self):
        self._visible  = False
        self.alive     = False
        self.to_remove = True

    @property
    def can_damage(self) -> bool:
        return self._visible and self._phase in ("out", "emerging", "retreating")
