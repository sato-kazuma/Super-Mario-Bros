"""
_combat.py — _CombatMixin: danni, morte, power-up, combo, punteggio.
"""
from ...core.audio_manager import AudioManager
from ...settings import MARIO_INVINCIBLE_FRAMES
from ._states import MarioState


class _CombatMixin:
    """Mixin: take_damage, die, grow, star, combo, score."""

    _COMBO_SCORES = [100, 200, 400, 600, 800, 1000]
    _COMBO_WINDOW = 90

    # ------------------------------------------------------------------
    # Danni
    # ------------------------------------------------------------------

    def kill(self):
        self._die()

    def take_damage(self):
        if self._invincible_timer > 0 or self._star_active:
            return
        if self.mario_state in (MarioState.BIG, MarioState.FIRE):
            self._shrink()
        else:
            self._die()

    def _shrink(self):
        AudioManager().shrink()
        if self.mario_state == MarioState.FIRE:
            self.mario_state  = MarioState.BIG
            self.body.aabb.h  = self.HEIGHT_BIG
            self.body.aabb.w  = self.WIDTH_BIG
        else:
            self.mario_state  = MarioState.SMALL
            self.body.pos[1] += self.HEIGHT_BIG - self.HEIGHT_SMALL
            self.body.aabb.h  = self.HEIGHT_SMALL
            self.body.aabb.w  = self.WIDTH_SMALL
        self._invincible_timer = MARIO_INVINCIBLE_FRAMES * 2
        self._blink_counter    = 0

    def _die(self):
        if self.is_dead:
            return
        self.is_dead          = True
        self._death_phase     = 0
        self._death_timer     = 12
        self._death_vel       = 0.0
        self.body.vel         = [0.0, 0.0]
        self.body.affected_by_gravity = False
        AudioManager().die()

    def _update_death(self):
        if self._death_phase == 0:
            self._death_timer -= 1
            if self._death_timer <= 0:
                self._death_phase = 1
                self._death_vel   = 10.0
        elif self._death_phase == 1:
            self._death_vel  -= 0.5
            self.body.pos[1] -= self._death_vel
            self.body.update_aabb()
            if self._death_vel < -8.0:
                self._death_phase = 2
        elif self._death_phase == 2:
            self.body.pos[1] += 3.0
            self.body.update_aabb()
            if self.body.y > 400:
                self.to_remove = True
                self.alive     = False

    # ------------------------------------------------------------------
    # Power-up
    # ------------------------------------------------------------------

    def grow(self):
        AudioManager().grow()
        if self.mario_state == MarioState.SMALL:
            self._apply_grow()
        self.mario_state        = MarioState.BIG
        self._transition_from   = MarioState.SMALL
        self._transition_target = MarioState.BIG
        self._transition_timer  = 80
        self._visual_state      = MarioState.SMALL

    def _apply_grow(self):
        self.body.aabb.w  = self.WIDTH_BIG
        self.body.aabb.h  = self.HEIGHT_BIG
        self.body.pos[1] -= (self.HEIGHT_BIG - self.HEIGHT_SMALL)
        self.body.update_aabb()

    def get_fire_power(self):
        prev = self.mario_state
        if self.mario_state == MarioState.SMALL:
            self._apply_grow()
        self.mario_state        = MarioState.FIRE
        self._transition_from   = prev
        self._transition_target = MarioState.FIRE
        self._transition_timer  = 80
        self._visual_state      = prev

    @property
    def has_star(self):
        return self._star_active

    def get_star(self, duration_frames=600):
        self._star_active = True
        self._star_timer  = duration_frames

    # ------------------------------------------------------------------
    # Combo / score / monete
    # ------------------------------------------------------------------

    def combo_hit(self):
        if self._combo_timer <= 0:
            self._combo_idx = 0
        else:
            self._combo_idx = min(self._combo_idx + 1, len(self._COMBO_SCORES) - 1)
        self._combo_timer = self._COMBO_WINDOW
        pts      = self._COMBO_SCORES[self._combo_idx]
        give_1up = pts >= 1000
        if give_1up:
            self.lives      += 1
            self._combo_idx  = -1
        self.score += pts
        return pts, give_1up

    def update_combo(self, dt=1.0):
        if self._combo_timer > 0:
            self._combo_timer -= dt

    def add_score(self, pts):
        self.score += pts

    def add_coin(self):
        self.coins += 1
        if self.coins >= 100:
            self.coins -= 100
            self.lives += 1
            AudioManager().one_up()
