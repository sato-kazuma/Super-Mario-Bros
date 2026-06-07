"""
entities/enemies/__init__.py
Esporta tutte le classi nemico.
"""

from .goomba        import Goomba
from .koopa_troopa  import KoopaTroopa
from .piranha_plant import PiranhaPlant
from .spiny         import Spiny
from .cheep_cheep   import CheepCheep
from .blooper       import Blooper
from .paratroopa    import Paratroopa
from .bullet_bill   import BulletBill
from .bowser        import Bowser, BowserFireball

__all__ = [
    "Goomba", "KoopaTroopa", "PiranhaPlant",
    "Spiny", "CheepCheep", "Blooper", "Paratroopa", "BulletBill",
    "Bowser", "BowserFireball",
]
