"""
cheep_cheep.py — Cheep-Cheep: pesce dei livelli acquatici.

Nuota orizzontalmente con leggera oscillazione verticale sinusoidale.
Può essere schiacciato o colpito da palla di fuoco.
"""

import os
import math
import pygame
from ..base_entity import BaseEntity, AnimationState
from ...core.physics import PhysicsEngine
from ...settings import ASSETS_DIR, ENEMY_WALK_SPEED


class CheepCheep(BaseEntity):
    """
    Cheep-Cheep: nuota in acqua, si muove in orizzontale con oscillazione verticale.
    Varianti: 'red' (aggressive, veloce), 'green' (lenta).
    """

    WIDTH  = 14
    HEIGHT = 12

    SWIM_SPEED = {
        "red":   1.8,
        "green": 1.0,
        "grey":  1.3,
    }
    WAVE_AMPLITUDE = {
        "red":   2.5,
        "green": 1.5,
        "grey":  2.0,
    }
    WAVE_FREQ = 0.06   # radianti/frame

    DEATH_DURATION = 30

    def __init__(self, x: float, y: float, color: str = "red", direction: int = -1):
        self.color     = color
        super().__init__(x, y)
        self.direction = direction
        self.body.affected_by_gravity = False
        spd = self.SWIM_SPEED.get(color, 1.5)
        self.body.vel[0] = spd * direction
        self.facing_right = direction > 0
        self.score_value  = 200
        self._wave_tick   = 0.0
        self._base_y      = float(y)
        self._dying       = False
        self._death_timer = 0
        self._setup_animations()

    def _load_sprite(self, rel_path: str) -> pygame.Surface:
        path = os.path.join(ASSETS_DIR, "sprites", "enemies", "fish", rel_path)
        try:
            return pygame.image.load(path).convert_alpha()
        except Exception:
            s = pygame.Surface((16, 14), pygame.SRCALPHA)
            s.fill((220, 60, 60, 220))
            return s

    def _setup_animations(self):
        # Sprite sorgente per colore
        color_map = {
            "red":   ("red_fish/right/red_fish_anim1_right.png",
                      "red_fish/right/red_fish_anim2_right.png"),
            "green": ("green_fish/right/green_fish_anim1_right.png",
                      "green_fish/right/green_fish_anim2_right.png"),
            "grey":  ("grey_fish/right/grey_fish_anim1_right.png",
                      "grey_fish/right/grey_fish_anim2_right.png"),
        }
        paths = color_map.get(self.color, color_map["red"])
        f1 = self._load_sprite(paths[0])
        f2 = self._load_sprite(paths[1])
        self._animations["swim_r"] = AnimationState([f1, f2], fps=5)
        self._animations["swim_l"] = AnimationState(
            [pygame.transform.flip(f1, True, False),
             pygame.transform.flip(f2, True, False)], fps=5)

    def _get_anim_key(self) -> str:
        return "swim_r" if self.facing_right else "swim_l"

    def update(self, dt: float, solid_rects=None, **kwargs):
        if self._dying:
            self._death_timer -= 1
            if self._death_timer <= 0:
                self.to_remove = True
            self._update_animation(dt)
            return

        # Oscillazione verticale sinusoidale
        self._wave_tick += self.WAVE_FREQ
        amp = self.WAVE_AMPLITUDE.get(self.color, 2.0)
        self.body.pos[1] = self._base_y + math.sin(self._wave_tick) * amp
        self.body.update_aabb()

        # Movimento orizzontale semplice (no collisioni tile in acqua)
        self.body.pos[0] += self.body.vel[0]
        self.body.update_aabb()

        self._update_animation(dt)

    def stomp(self):
        """Schiacciato da Mario (anche in acqua, salto sopra)."""
        if not self._dying:
            self.alive        = False
            self._dying       = True
            self._death_timer = self.DEATH_DURATION
            self.body.vel     = [0.0, 0.0]

    def hit_by_fireball(self):
        self.stomp()

    def draw(self, surface: pygame.Surface, camera):
        sprite = self.current_sprite
        if sprite is None:
            return
        sx, sy = camera.world_to_screen(self.body.x, self.body.y)
        off_x = (sprite.get_width()  - self.body.aabb.w) // 2
        off_y =  sprite.get_height() - self.body.aabb.h
        surface.blit(sprite, (int(sx) - off_x, int(sy) - off_y))
