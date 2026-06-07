"""
bowser/__init__.py — Re-export Bowser e BowserFireball.
"""
from ._fireball import BowserFireball
from ._bowser   import Bowser

__all__ = ["BowserFireball", "Bowser"]
