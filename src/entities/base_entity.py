"""
base_entity.py — Classe base per tutte le entità di gioco.

Fornisce:
- Corpo fisico (PhysicsBody)
- Sistema di animazione a frame
- Ciclo di vita (alive, dead, to_remove)
- Interfaccia update/draw
"""

import pygame
from typing import Dict, List, Optional
from ..core.physics import PhysicsBody
from ..core.camera import Camera


class AnimationState:
    """Sequenza di frame con timing per un'animazione."""

    def __init__(self, frames: List[pygame.Surface], fps: float = 8.0,
                 loop: bool = True):
        self.frames   = frames
        self.frame_duration = 60.0 / fps   # game-frames per animation-frame (dt=1.0/frame)
        self.loop     = loop
        self._timer   = 0.0
        self._index   = 0
        self.finished = False

    def update(self, dt: float):
        """Avanza l'animazione."""
        if self.finished and not self.loop:
            return
        self._timer += dt
        if self._timer >= self.frame_duration:
            self._timer -= self.frame_duration
            self._index += 1
            if self._index >= len(self.frames):
                if self.loop:
                    self._index = 0
                else:
                    self._index = len(self.frames) - 1
                    self.finished = True

    def reset(self):
        self._timer   = 0.0
        self._index   = 0
        self.finished = False

    @property
    def current_frame(self) -> pygame.Surface:
        return self.frames[self._index]


class BaseEntity:
    """
    Classe base per Mario, nemici e item.

    Sottoclassi devono implementare:
        _setup_animations()  → popola self._animations
        _get_anim_key()      → restituisce la chiave animazione corrente
        update(dt)           → logica di gioco
    """

    # Dimensioni default (overridabili nelle sottoclassi)
    WIDTH  = 16
    HEIGHT = 16

    def __init__(self, x: float, y: float):
        self.body = PhysicsBody(x, y, self.WIDTH, self.HEIGHT)
        self.facing_right = True
        self.alive   = True
        self.active  = True    # False = entità fuori schermo (update saltato)
        self.to_remove = False # True = rimuovere dalla lista la prossima iterazione

        self._animations: Dict[str, AnimationState] = {}
        self._current_anim: Optional[AnimationState] = None
        self._anim_key = ""

        # Timer generico per effetti temporanei
        self._state_timer = 0

        self._setup_animations()

    # ------------------------------------------------------------------
    # Override nelle sottoclassi
    # ------------------------------------------------------------------

    def _setup_animations(self):
        """Popola self._animations con AnimationState. Override obbligatorio."""
        pass

    def _get_anim_key(self) -> str:
        """Restituisce la chiave dell'animazione corrente. Override obbligatorio."""
        return ""

    # ------------------------------------------------------------------
    # Animazioni
    # ------------------------------------------------------------------

    def _play_animation(self, key: str):
        """Imposta l'animazione attiva, resettandola se cambia."""
        if key == self._anim_key:
            return
        anim = self._animations.get(key)
        if anim is None:
            return
        self._anim_key = key
        self._current_anim = anim
        anim.reset()

    def _update_animation(self, dt: float):
        """Aggiorna il frame corrente dell'animazione."""
        key = self._get_anim_key()
        self._play_animation(key)
        if self._current_anim:
            self._current_anim.update(dt)

    @property
    def current_sprite(self) -> Optional[pygame.Surface]:
        if self._current_anim:
            return self._current_anim.current_frame
        return None

    # ------------------------------------------------------------------
    # Update / Draw
    # ------------------------------------------------------------------

    def update(self, dt: float, **kwargs):
        """Aggiorna logica e animazione. Override nelle sottoclassi."""
        self._update_animation(dt)
        self._state_timer = max(0, self._state_timer - 1)

    def draw(self, surface: pygame.Surface, camera: Camera):
        """Disegna lo sprite centrato sull'hitbox (bottom-align)."""
        sprite = self.current_sprite
        if sprite is None:
            return
        sx, sy = camera.world_to_screen(self.body.x, self.body.y)
        if not self.facing_right:
            sprite = pygame.transform.flip(sprite, True, False)
        # Centra orizzontalmente e allinea il fondo dello sprite al fondo dell'hitbox
        off_x = (sprite.get_width()  - self.body.aabb.w) // 2
        off_y =  sprite.get_height() - self.body.aabb.h
        surface.blit(sprite, (int(sx) - off_x, int(sy) - off_y))

    # ------------------------------------------------------------------
    # Proprietà di comodo
    # ------------------------------------------------------------------

    @property
    def rect(self) -> pygame.Rect:
        """pygame.Rect comodo per colliderect()."""
        return self.body.aabb.as_rect()

    @property
    def x(self) -> float:
        return self.body.x

    @property
    def y(self) -> float:
        return self.body.y

    @x.setter
    def x(self, value: float):
        self.body.pos[0] = value
        self.body.update_aabb()

    @y.setter
    def y(self, value: float):
        self.body.pos[1] = value
        self.body.update_aabb()
