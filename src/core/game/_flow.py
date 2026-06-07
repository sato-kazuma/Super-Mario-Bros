"""
_flow.py — _FlowMixin: inizio livello, morte, completamento, warp, transizioni.
"""
from ...settings import GameState, TILE_SIZE
from ...entities.mario import Mario, MarioState
from ..debug_logger import dbg, section
from ..save_manager import write_save, unlock_level
from ...world.levels import get_next_level
from ...ui.screens import LevelSelectScreen


class _FlowMixin:
    """Mixin per GameManager: flusso di gioco (livelli, morte, completamento)."""

    def _go_to_transition(self):
        self._transition.reset(
            self._current_world,
            self._current_level,
            self._mario.lives if self._mario else 3
        )
        self._audio.stop_music()
        self._state = GameState.TRANSITION

    def _begin_level(self):
        section("BEGIN LEVEL %d-%d" % (self._current_world, self._current_level))
        dbg("Game", "begin_level world=%d-%d lives=%s" % (
            self._current_world, self._current_level,
            self._mario.lives if self._mario else "?"))
        self._fireballs.clear()
        self._hurry_triggered      = False
        self._death_started        = False
        self._flag_music_stopped   = False
        self._flag_lock_logged     = False
        self._win_music_played     = False
        self._level_complete_saved = False
        self._camera = self._level_mgr.load(self._current_world, self._current_level)

        mx, my = self._level_mgr.get_mario_start()
        preserve_state = self._preserve_mario_state
        self._preserve_mario_state = False

        if self._mario is None:
            self._mario = Mario(mx, my)
        else:
            saved_state = self._mario.mario_state if preserve_state else None

            self._mario.body.pos          = [float(mx), float(my)]
            self._mario.body.vel          = [0.0, 0.0]
            self._mario.body.on_ground    = False
            self._mario.body.affected_by_gravity = True

            if preserve_state and saved_state in (MarioState.BIG, MarioState.FIRE):
                self._mario.mario_state   = saved_state
                self._mario.body.aabb.w   = self._mario.WIDTH_BIG
                self._mario.body.aabb.h   = self._mario.HEIGHT_BIG
                self._mario.body.pos[1]   = float(my) - (
                    self._mario.HEIGHT_BIG - self._mario.HEIGHT_SMALL)
            else:
                self._mario.mario_state   = MarioState.SMALL
                self._mario.body.aabb.w   = self._mario.WIDTH_SMALL
                self._mario.body.aabb.h   = self._mario.HEIGHT_SMALL

            self._mario.body.update_aabb()
            self._mario.is_dead           = False
            self._mario.alive             = True
            self._mario.to_remove         = False
            self._mario._invincible_timer = 0
            self._mario._star_active      = False
            self._mario._star_timer       = 0
            self._mario._combo_timer      = 0
            self._mario._combo_idx        = 0
            self._mario.active_fireballs  = 0
            dbg("Game", "mario_reset pos=(%d,%d) state=%s lives=%d world=%d-%d" % (
                mx, my, self._mario.mario_state, self._mario.lives,
                self._current_world, self._current_level))

        self._camera.reset()
        self._state = GameState.PLAYING
        self._audio.stop_all_sfx()
        dbg("Game", "stop_all_sfx al begin_level (pulizia SFX residui)")

        music_key = self._level_mgr._data.get("music", "theme_overworld")
        bgm_map = {
            "theme_overworld":   "theme_overworld",
            "theme_underground": "theme_underground",
            "theme_castle":      "theme_castle",
            "theme_underwater":  "theme_underwater",
            "theme_hurry":       "theme_hurry",
        }
        self._current_bgm = bgm_map.get(music_key, "theme_overworld")
        self._audio.play_music(self._current_bgm)

    def _execute_warp(self, dest: dict):
        if not dest:
            return
        if "world" in dest and "level" in dest:
            w, l = dest["world"], dest["level"]
            dbg("Game", "warp → world %d-%d" % (w, l))
            self._current_world = w
            self._current_level = l
            self._audio.play_sfx("sfx_pipe")
            self._preserve_mario_state = True
            self._go_to_transition()
        elif "dest_col" in dest:
            col = dest["dest_col"]
            row = dest.get("dest_row", 13)
            self._mario.body.pos = [float(col * TILE_SIZE), float(row * TILE_SIZE)]
            self._mario.body.update_aabb()
            self._camera.reset()
            self._level_mgr.warp_triggered = False
            self._audio.play_sfx("sfx_pipe")
            dbg("Game", "warp → same map col=%d row=%d" % (col, row))

    def _on_level_complete(self):
        self._state = GameState.WORLD_CLEAR

        if not getattr(self, "_level_complete_saved", False):
            self._level_complete_saved = True
            cur_idx = self._level_index(self._current_world, self._current_level)
            self._levelselect.set_unlocked(cur_idx + 1)
            self._star_music_on = False
            self._audio._pre_star_music = None
            nw, nl = self._next_world_level(self._current_world, self._current_level)
            unlock_level(self._save_data, nw, nl)
            self._save_data["last_world"] = self._current_world
            self._save_data["last_level"] = self._current_level
            if self._mario:
                self._save_data["lives"] = self._mario.lives
                self._save_data["score"] = self._mario.score
            write_save(self._save_data)
            dbg("Game", "level_complete world=%d-%d score=%d" % (
                self._current_world, self._current_level,
                self._mario.score if self._mario else 0))
            dbg("Game", "save: sbloccato %d-%d" % (nw, nl))

        if getattr(self, "_win_music_played", False):
            self._worldclear.reset(
                score=self._mario.score,
                world=self._current_world,
                level=self._current_level
            )
            return

        self._win_music_played = True
        self._audio.stop_all_sfx()
        self._audio.stop_music()
        if self._current_level == 4:
            self._audio.play_music("theme_bowser_win", loop=False)
        else:
            self._audio.play_music("theme_win", loop=False)
        self._worldclear.reset(
            score=self._mario.score,
            world=self._current_world,
            level=self._current_level
        )

    def _on_time_up(self):
        self._audio.stop_music()
        self._timeup.reset()
        self._state = GameState.TIME_UP

    def _on_mario_death(self):
        self._death_started        = False
        self._preserve_mario_state = False
        self._mario.lives -= 1
        if self._mario.lives <= 0:
            self._gameover.reset(self._mario.score)
            self._audio.play_music("theme_gameover", loop=False)
            self._state = GameState.GAME_OVER
        else:
            self._mario.score = 0
            self._mario.coins = 0
            self._go_to_transition()

    def _level_index(self, world, level):
        for i, (w, l) in enumerate(LevelSelectScreen.ALL_LEVELS):
            if w == world and l == level:
                return i
        return 0

    def _next_world_level(self, world, level):
        return get_next_level(world, level)

    def _hard_reset(self):
        self._mario                = None
        self._fireballs            = []
        self._current_world        = 1
        self._current_level        = 1
        self._hurry_triggered      = False
        self._star_music_on        = False
        self._preserve_mario_state = False
        self._flag_music_stopped   = False
        self._win_music_played     = False
        self._level_complete_saved = False
        self._state = GameState.MENU
        self._audio.stop_music()
        self._audio.play_music("theme_title")
