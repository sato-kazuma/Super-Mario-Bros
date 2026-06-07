"""
_playing.py — _PlayingMixin: update e draw degli stati di gioco attivi.
"""
from ...settings import GameState
from ..debug_logger import dbg
from ...entities.items.poof_effect import PoofEffect


class _PlayingMixin:
    """Mixin per GameManager: update/draw di tutti gli stati."""

    def _update(self):
        if   self._state == GameState.MENU:         self._update_menu()
        elif self._state == GameState.LEVEL_SELECT: self._update_level_select()
        elif self._state == GameState.OPTIONS:      self._update_options()
        elif self._state == GameState.TRANSITION:   self._update_transition()
        elif self._state == GameState.PLAYING:      self._update_playing()
        elif self._state == GameState.PAUSED:       self._update_paused()
        elif self._state == GameState.WORLD_CLEAR:  self._update_world_clear()
        elif self._state == GameState.TIME_UP:      self._update_time_up()
        elif self._state == GameState.GAME_OVER:    self._update_game_over()

    def _update_menu(self):
        result = self._menu.update(self._input)
        if result is not None:
            self._handle_menu_result(result)

    def _update_level_select(self):
        result = self._levelselect.update(self._input)
        if result is not None:
            self._handle_levelselect_result(result)

    def _update_options(self):
        result = self._options.update(self._input)
        if result is not None:
            self._handle_options_result(result)

    def _update_transition(self):
        if self._transition.update():
            self._begin_level()

    def _update_playing(self):
        flag_triggered = bool(
            self._level_mgr._flagpole and self._level_mgr._flagpole.triggered)

        if self._input.pausing() and not flag_triggered:
            self._trigger_pause()
            return

        dt = 1.0
        solid_rects = self._level_mgr.get_solid_rects()

        if flag_triggered:
            if not getattr(self, "_flag_lock_logged", False):
                self._flag_lock_logged = True
                dbg("Game", "flag_triggered")
            self._mario.body.vel[0] = 0.0
            self._mario.update(dt, self._input, solid_rects, locked=True)
        else:
            new_fireballs = self._mario.update(dt, self._input, solid_rects)
            if new_fireballs:
                self._audio.fireball()
                self._fireballs.extend(new_fireballs)

        min_x = self._camera.offset_x
        if self._mario.body.x < min_x:
            self._mario.body.x   = min_x
            self._mario.body.vel[0] = 0

        self._level_mgr.update(dt, self._mario, self._camera)
        self._camera.follow(self._mario.x, self._mario.y,
                            self._mario.body.aabb.w, self._mario.body.aabb.h)

        if flag_triggered and not getattr(self, "_flag_music_stopped", False):
            self._flag_music_stopped = True
            self._star_music_on = False
            self._audio._pre_star_music = None
            self._audio.stop_all_sfx()
            self._audio.stop_music()
            music = "theme_bowser_win" if self._current_level == 4 else "theme_win"
            self._audio.play_music(music, loop=False)
            self._win_music_played = True

        if not flag_triggered:
            if self._mario.has_star and not self._star_music_on:
                self._star_music_on = True
                self._audio.play_star_music(self._current_bgm)
            elif not self._mario.has_star and self._star_music_on:
                self._star_music_on = False
                self._audio.end_star_music()

        timer_now = self._level_mgr.timer_display
        timer_was = getattr(self, "_prev_timer", timer_now + 1)
        self._prev_timer = timer_now
        if (not self._hurry_triggered and not self._star_music_on
                and not flag_triggered
                and timer_was > 100 and timer_now <= 100 and timer_now > 0):
            self._hurry_triggered = True
            self._audio.play_music("theme_hurry")

        self._update_fireballs(dt, solid_rects)

        if not self._level_mgr.warp_triggered:
            self._level_mgr.check_warp(self._mario, self._input)
        elif self._level_mgr.update_warp_animation(dt):
            self._execute_warp(self._level_mgr.warp_dest)

        if (not flag_triggered and not self._mario.is_dead
                and self._mario.y > self._level_mgr.level_height_px + 32):
            self._mario.kill()

        if not flag_triggered and (self._mario.is_dead or not self._mario.alive):
            if not getattr(self, "_death_started", False):
                self._death_started = True
                self._audio.stop_music()
            if getattr(self._mario, "to_remove", False):
                self._on_mario_death()
        elif self._level_mgr.completed:
            self._on_level_complete()
        elif self._level_mgr.time_up:
            self._on_time_up()

    def _update_fireballs(self, dt, solid_rects):
        enemies = self._level_mgr.get_enemies()
        for fb in self._fireballs:
            if fb.to_remove:
                continue
            fb.update(dt, solid_rects)
            for enemy in enemies:
                if not enemy.alive or enemy.to_remove:
                    continue
                if fb.rect.colliderect(enemy.rect):
                    enemy.hit_by_fireball()
                    self._mario.add_score(enemy.score_value or 200)
                    self._audio.stomp()
                    fb.to_remove = True
                    self._level_mgr._effects.append(PoofEffect(enemy.x, enemy.y))
                    break
        self._fireballs = [f for f in self._fireballs if not f.to_remove]
        self._mario.active_fireballs = len(self._fireballs)

    def _update_paused(self):
        result = self._pause_ovl.update(self._input)
        if result is not None:
            self._handle_pause_result(result)

    def _update_world_clear(self):
        result = self._worldclear.update(self._input)
        if result is not None:
            self._handle_worldclear_result(result)

    def _update_time_up(self):
        if self._timeup.update():
            self._on_mario_death()

    def _update_game_over(self):
        if self._gameover.update(self._input):
            self._audio.stop_music()
            self._audio.play_music("theme_title")
            self._state = GameState.MENU

    def _draw(self):
        surf = self._screen.base_surface
        if   self._state == GameState.MENU:         self._menu.draw(surf)
        elif self._state == GameState.LEVEL_SELECT: self._levelselect.draw(surf)
        elif self._state == GameState.OPTIONS:      self._options.draw(surf)
        elif self._state == GameState.TRANSITION:   self._transition.draw(surf)
        elif self._state == GameState.PLAYING:      self._draw_playing(surf)
        elif self._state == GameState.PAUSED:
            self._draw_playing(surf, paused=True)
            self._pause_ovl.draw(surf)
        elif self._state == GameState.WORLD_CLEAR:  self._worldclear.draw(surf)
        elif self._state == GameState.TIME_UP:      self._timeup.draw(surf)
        elif self._state == GameState.GAME_OVER:    self._gameover.draw(surf)

    def _draw_playing(self, surf, paused=False):
        self._level_mgr.draw(surf, self._camera)
        for fb in self._fireballs:
            fb.draw(surf, self._camera)
        if self._mario:
            self._mario.draw(surf, self._camera)
        self._hud.draw(
            surf, self._mario,
            self._current_world, self._current_level,
            self._level_mgr.timer_display,
            paused=paused)
