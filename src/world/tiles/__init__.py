"""
tiles/__init__.py — Re-export di tutte le classi tile.
"""
from .base        import BaseTile
from .terrain     import GroundTile, CastleBrick
from .interactive import BrickBlock, QuestionBlock
from .pipe        import Pipe
from .environment import BridgeTile, AxeTile, CastleDecor, FlagPole

__all__ = [
    "BaseTile",
    "GroundTile", "CastleBrick",
    "BrickBlock", "QuestionBlock",
    "Pipe",
    "BridgeTile", "AxeTile", "CastleDecor", "FlagPole",
]
