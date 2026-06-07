"""
entities/__init__.py
Punto di accesso unificato a tutte le entità.
"""

from .base_entity import BaseEntity, AnimationState
from .mario       import Mario, MarioState
from .enemies     import Goomba, KoopaTroopa, PiranhaPlant
from .items       import (
    FloatingText, StarBurst, Coin, Mushroom, Mushroom1UP,
    FireFlower, Star, Fireball,
)

__all__ = [
    "BaseEntity", "AnimationState",
    "Mario", "MarioState",
    "Goomba", "KoopaTroopa", "PiranhaPlant",
    "FloatingText", "StarBurst", "Coin", "Mushroom", "Mushroom1UP",
    "FireFlower", "Star", "Fireball",
]
