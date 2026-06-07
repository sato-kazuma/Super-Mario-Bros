"""
physics.py — Motore fisico per Super Mario Bros.

Implementa:
- Gravità e integrazione velocità
- Collision detection AABB (Axis-Aligned Bounding Box)
- Risoluzione collisioni con separazione assi (sweep-based approximation)
"""

import pygame
from typing import List, Optional, Tuple
from ..settings import GRAVITY, MAX_FALL_SPEED, TILE_SIZE


class AABB:
    """
    Rettangolo per collision detection.
    Posizione definita dal angolo superiore sinistro (x, y).
    """
    __slots__ = ("x", "y", "w", "h")

    def __init__(self, x: float, y: float, w: int, h: int):
        self.x = x
        self.y = y
        self.w = w
        self.h = h

    @property
    def right(self)  -> float: return self.x + self.w
    @property
    def bottom(self) -> float: return self.y + self.h
    @property
    def cx(self)     -> float: return self.x + self.w / 2
    @property
    def cy(self)     -> float: return self.y + self.h / 2

    def overlaps(self, other: "AABB") -> bool:
        return (self.x < other.right  and self.right > other.x and
                self.y < other.bottom and self.bottom > other.y)

    def as_rect(self) -> pygame.Rect:
        return pygame.Rect(int(self.x), int(self.y), self.w, self.h)

    def __repr__(self):
        return f"AABB({self.x:.1f},{self.y:.1f},{self.w},{self.h})"


class CollisionResult:
    """Risultato di una risoluzione collisione."""
    __slots__ = ("hit_top", "hit_bottom", "hit_left", "hit_right",
                 "tile_type", "block_ref")

    def __init__(self):
        self.hit_top    = False
        self.hit_bottom = False
        self.hit_left   = False
        self.hit_right  = False
        self.tile_type  = None
        self.block_ref  = None   # riferimento al blocco colpito (per attivazioni)

    @property
    def any_hit(self) -> bool:
        return (self.hit_top or self.hit_bottom or
                self.hit_left or self.hit_right)


class PhysicsBody:
    """
    Corpo fisico applicato a ogni entità con fisica.

    Attributi:
        pos       : [x, y]   — posizione angolo superiore sinistro
        vel       : [vx, vy] — velocità in pixel/frame
        on_ground : bool     — a contatto con il suolo
        aabb      : AABB     — bounding box per collision detection
    """

    def __init__(self, x: float, y: float, w: int, h: int):
        self.pos = [x, y]
        self.vel = [0.0, 0.0]
        self.on_ground = False
        self.aabb = AABB(x, y, w, h)
        self.gravity_enabled = True
        self.affected_by_gravity = True

    def update_aabb(self):
        """Sincronizza la AABB con la posizione corrente."""
        self.aabb.x = self.pos[0]
        self.aabb.y = self.pos[1]

    @property
    def x(self) -> float: return self.pos[0]
    @property
    def y(self) -> float: return self.pos[1]
    @x.setter
    def x(self, v): self.pos[0] = v; self.aabb.x = v
    @y.setter
    def y(self, v): self.pos[1] = v; self.aabb.y = v


class PhysicsEngine:
    """
    Applica gravità e risolve le collisioni tra entità e tiles.

    Utilizzo:
        engine = PhysicsEngine()
        engine.apply_gravity(body)
        result = engine.move_and_collide(body, solid_rects)
    """

    def __init__(self):
        self.gravity     = GRAVITY
        self.max_fall    = MAX_FALL_SPEED

    def apply_gravity(self, body: PhysicsBody):
        """Applica la gravità alla velocità verticale del corpo."""
        if not body.affected_by_gravity:
            return
        body.vel[1] = min(body.vel[1] + self.gravity, self.max_fall)

    def move_and_collide(self, body: PhysicsBody,
                         solid_rects: List[Tuple[pygame.Rect, int, object]],
                         ) -> CollisionResult:
        """
        Sposta il corpo e risolve le collisioni separando gli assi.

        solid_rects: lista di (pygame.Rect, tile_type, block_ref)
            - tile_type: tipo di tile (da TileType)
            - block_ref: oggetto Block (può essere None)

        Returns: CollisionResult con le direzioni di collisione.
        """
        result = CollisionResult()
        body.on_ground = False

        # --- Asse X ---
        body.pos[0] += body.vel[0]
        body.update_aabb()

        for rect, tile_type, block_ref in solid_rects:
            if body.aabb.overlaps(AABB(rect.x, rect.y, rect.w, rect.h)):
                if body.vel[0] > 0:                         # stava andando a destra
                    body.pos[0] = rect.left - body.aabb.w
                    result.hit_right = True
                elif body.vel[0] < 0:                       # stava andando a sinistra
                    body.pos[0] = rect.right
                    result.hit_left = True
                body.vel[0] = 0
                result.tile_type = tile_type
                result.block_ref = block_ref
                body.update_aabb()

        # --- Asse Y ---
        body.pos[1] += body.vel[1]
        body.update_aabb()

        for rect, tile_type, block_ref in solid_rects:
            if body.aabb.overlaps(AABB(rect.x, rect.y, rect.w, rect.h)):
                if body.vel[1] > 0:                         # stava cadendo
                    body.pos[1] = rect.top - body.aabb.h
                    body.on_ground = True
                    result.hit_bottom = True
                elif body.vel[1] < 0:                       # stava saltando (testa)
                    body.pos[1] = rect.bottom
                    result.hit_top = True
                    result.tile_type = tile_type
                    result.block_ref = block_ref
                body.vel[1] = 0
                body.update_aabb()

        return result

    @staticmethod
    def check_entity_collision(body_a: PhysicsBody,
                                body_b: PhysicsBody) -> Optional[str]:
        """
        Controlla la collisione tra due entità.
        Restituisce la direzione di impatto da A verso B:
        'top', 'bottom', 'left', 'right', o None.
        """
        if not body_a.aabb.overlaps(body_b.aabb):
            return None

        # Overlap su ogni asse
        overlap_x = min(body_a.aabb.right, body_b.aabb.right) - max(body_a.aabb.x, body_b.aabb.x)
        overlap_y = min(body_a.aabb.bottom, body_b.aabb.bottom) - max(body_a.aabb.y, body_b.aabb.y)

        # L'asse con meno overlap determina la direzione
        if overlap_x < overlap_y:
            return "right" if body_a.aabb.cx < body_b.aabb.cx else "left"
        else:
            return "bottom" if body_a.aabb.cy < body_b.aabb.cy else "top"

    @staticmethod
    def is_stomping(mario_body: PhysicsBody, enemy_body: PhysicsBody) -> bool:
        """
        Determina se Mario sta schiacciando un nemico dall'alto.
        Condizioni:
          - Mario si sovrappone al nemico
          - Mario sta cadendo (vel_y > 0)
          - La parte inferiore di Mario è dentro la parte superiore del nemico
        """
        if not mario_body.aabb.overlaps(enemy_body.aabb):
            return False
        if mario_body.vel[1] <= 0:
            return False
        # Verifica che i piedi di Mario siano nella metà superiore del nemico
        mario_feet   = mario_body.aabb.bottom
        enemy_center = enemy_body.aabb.y + enemy_body.aabb.h * 0.4
        return mario_feet <= enemy_center + 6   # tolleranza di 6 pixel
