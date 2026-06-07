"""
interactive.py — Blocchi interattivi: BrickBlock, QuestionBlock.
"""
import math
import pygame
from ...core.asset_manager import AssetManager
from ...core.audio_manager import AudioManager
from ...settings import TILE_SIZE, TileType, EntityType
from .base import BaseTile


class BrickBlock(BaseTile):
    BUMP_DURATION = 10

    def __init__(self, x, y, variant="ow", contains=None):
        super().__init__(x, y, TileType.BRICK, "blocks", "brick_%s" % variant)
        self.contains      = contains
        self._bumping      = False
        self._bump_timer   = 0
        self._bump_offset  = 0
        self._broken       = False
        self._color        = (188, 100, 40)

    def register_bump_callback(self, callback):
        self._on_bump = callback

    def on_hit(self, mario):
        from ...entities.mario import MarioState
        if self._broken:
            return
        if mario.mario_state == MarioState.SMALL:
            if not self._bumping:
                self._bumping    = True
                self._bump_timer = self.BUMP_DURATION
                AudioManager().brick_bump()
                if hasattr(self, "_on_bump"):
                    self._on_bump(self)
        else:
            self._broken = True
            self.solid   = False
            AudioManager().block_destroyed()
            self._spawn_debris()

    def _spawn_debris(self):
        import random
        cx = self.x + TILE_SIZE // 2
        cy = self.y + TILE_SIZE // 2
        self._debris = []
        for angle in [(-2, -6), (2, -6), (-1, -4), (1, -4)]:
            vx = angle[0] + random.uniform(-0.5, 0.5)
            vy = angle[1] + random.uniform(-0.5, 0.5)
            self._debris.append({
                "x": float(cx), "y": float(cy),
                "vx": vx, "vy": vy,
                "timer": 40,
                "size": random.randint(3, 6),
            })

    def update(self):
        if self._bumping:
            progress = 1.0 - self._bump_timer / self.BUMP_DURATION
            self._bump_offset = int(-4 * math.sin(progress * math.pi))
            self._bump_timer -= 1
            if self._bump_timer <= 0:
                self._bumping     = False
                self._bump_offset = 0
        if getattr(self, "_debris", None):
            alive = []
            for d in self._debris:
                d["vy"] += 0.4
                d["x"]  += d["vx"]
                d["y"]  += d["vy"]
                d["timer"] -= 1
                if d["timer"] > 0:
                    alive.append(d)
            self._debris = alive

    def draw(self, surface, camera):
        for d in getattr(self, "_debris", []):
            sx, sy = camera.world_to_screen(d["x"], d["y"])
            s = d["size"]
            pygame.draw.rect(surface, (188, 100, 40),
                             (int(sx) - s // 2, int(sy) - s // 2, s, s))
        if self._broken:
            return
        sx, sy = camera.world_to_screen(self.x, self.y)
        offset_y = self._bump_offset
        if self._sprite:
            surface.blit(self._sprite, (int(sx), int(sy) + offset_y))
        else:
            pygame.draw.rect(surface, self._color,
                             (int(sx), int(sy) + offset_y, TILE_SIZE, TILE_SIZE))
            pygame.draw.rect(surface, (220, 130, 60),
                             (int(sx), int(sy) + offset_y, TILE_SIZE, TILE_SIZE), 1)


class QuestionBlock(BaseTile):
    BUMP_DURATION = 8
    ANIM_SPEED    = 0.15

    def __init__(self, x, y, contains=EntityType.COIN, variant="ow"):
        super().__init__(x, y, TileType.QUESTION, "blocks",
                         "question_%s_init" % variant)
        self.contains      = contains
        self._hit          = False
        self._bumping      = False
        self._bump_timer   = 0
        self._bump_offset  = 0
        self._anim_timer   = 0.0
        self._anim_frame   = 0
        self._variant      = variant
        self._color_active = (220, 160, 0)
        self._color_used   = (100, 100, 100)
        assets = AssetManager()
        self._frames = [
            assets.get_sprite("blocks", "question_%s_init" % variant),
            assets.get_sprite("blocks", "question_%s_hit"  % variant),
        ]

    def on_hit(self, mario):
        if self._hit:
            return
        self._hit        = True
        self._bumping    = True
        self._bump_timer = self.BUMP_DURATION
        self._release_item(mario)

    def _release_item(self, mario):
        if hasattr(self, "_on_release"):
            self._on_release(self, mario)

    def register_release_callback(self, callback):
        self._on_release = callback

    def update(self):
        if self._bumping:
            progress = 1.0 - self._bump_timer / self.BUMP_DURATION
            self._bump_offset = int(-5 * math.sin(progress * math.pi))
            self._bump_timer -= 1
            if self._bump_timer <= 0:
                self._bumping     = False
                self._bump_offset = 0
        if not self._hit:
            self._anim_timer += self.ANIM_SPEED
            self._anim_frame  = int(self._anim_timer) % len(self._frames)

    def draw(self, surface, camera):
        sx, sy   = camera.world_to_screen(self.x, self.y)
        offset_y = self._bump_offset
        used_spr = AssetManager().get_sprite("blocks", "question_%s_done" % self._variant)
        frame    = self._frames[self._anim_frame] if not self._hit else None
        sprite   = used_spr if self._hit else frame
        if sprite:
            surface.blit(sprite, (int(sx), int(sy) + offset_y))
        else:
            color = self._color_used if self._hit else self._color_active
            pygame.draw.rect(surface, color,
                             (int(sx), int(sy) + offset_y, TILE_SIZE, TILE_SIZE))
            pygame.draw.rect(surface, (255, 200, 0),
                             (int(sx), int(sy) + offset_y, TILE_SIZE, TILE_SIZE), 1)
