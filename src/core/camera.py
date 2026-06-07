"""
camera.py — Camera con scrolling orizzontale che segue Mario.

La camera trasla tutte le coordinate del mondo in coordinate schermo.
Implementa il comportamento classico NES: Mario viene "bloccato"
al centro orizzontale quando possibile, con clamp ai bordi del livello.
"""

from ..settings import BASE_WIDTH, BASE_HEIGHT, TILE_SIZE


class Camera:
    """
    Camera 2D con scrolling orizzontale e verticale limitato.

    Utilizzo:
        cam = Camera(level_width_px, level_height_px)
        cam.follow(mario_x, mario_y)
        screen_x, screen_y = cam.world_to_screen(world_x, world_y)
    """

    def __init__(self, level_width: int, level_height: int):
        self.level_w = level_width
        self.level_h = level_height

        # Offset: quanti pixel del mondo sono "fuori schermo a sinistra"
        self.offset_x: float = 0.0
        self.offset_y: float = 0.0

        # La camera non può mai tornare a sinistra (NES behavior)
        self._min_offset_x: float = 0.0

        # Centro schermo (target di Mario)
        self._target_x = BASE_WIDTH  // 3    # Mario appare nel terzo sinistro
        self._target_y = BASE_HEIGHT // 2

    def follow(self, entity_x: float, entity_y: float,
               entity_w: int = TILE_SIZE, entity_h: int = TILE_SIZE):
        """
        Aggiorna l'offset della camera per seguire l'entità.
        L'entità rimane nel terzo sinistro dello schermo (stile NES).
        """
        # Offset X: centra Mario nel target orizzontale
        desired_x = entity_x + entity_w / 2 - self._target_x
        # Camera: permette di andare indietro
        self.offset_x = max(0.0, desired_x)

        # Clamp al bordo destro del livello
        max_offset_x = self.level_w - BASE_WIDTH
        self.offset_x = min(self.offset_x, max(0, max_offset_x))

        # Offset Y: segui solo se il livello è più alto dello schermo
        if self.level_h > BASE_HEIGHT:
            desired_y = entity_y + entity_h / 2 - self._target_y
            self.offset_y = max(0, min(desired_y, self.level_h - BASE_HEIGHT))
        else:
            self.offset_y = 0.0

    def world_to_screen(self, wx: float, wy: float) -> tuple:
        """Converte coordinate mondo → coordinate schermo."""
        return (wx - self.offset_x, wy - self.offset_y)

    def screen_to_world(self, sx: float, sy: float) -> tuple:
        """Converte coordinate schermo → coordinate mondo."""
        return (sx + self.offset_x, sy + self.offset_y)

    def is_visible(self, wx: float, wy: float,
                   w: int = TILE_SIZE, h: int = TILE_SIZE,
                   margin: int = 32) -> bool:
        """
        Restituisce True se il rect mondo è visibile (o quasi) sullo schermo.
        Il margine permette di fare spawn/update di entità leggermente fuori frame.
        """
        sx, sy = self.world_to_screen(wx, wy)
        return (sx + w > -margin and sx < BASE_WIDTH  + margin and
                sy + h > -margin and sy < BASE_HEIGHT + margin)

    def is_past_left(self, wx: float) -> bool:
        """True se l'oggetto è uscito completamente a sinistra dello schermo."""
        return wx + TILE_SIZE < self.offset_x - 32

    def reset(self):
        """Resetta la camera all'inizio del livello."""
        self.offset_x = 0.0
        self.offset_y = 0.0
        self._min_offset_x = 0.0
