"""
_paths.py — Mappa percorsi audio (BGM e SFX).
"""
import os
from ...settings import AUDIO_DIR

MUSIC_DIR = os.path.join(AUDIO_DIR, "music")
SFX_DIR   = os.path.join(AUDIO_DIR, "sfx")

def _m(name): return os.path.join(MUSIC_DIR, name)
def _s(name): return os.path.join(SFX_DIR,   name)

_DEATH_SFX   = _s("player/death_in_a_level.ogg")
_STOMP_SFX   = _s("enemies/stomp_on_enemy.mp3")
_GROW_SFX    = _s("powerups/mario_takes_mushroom_that_makes_grow.mp3")
_BRICK_SFX   = _s("world/brick_being_broken.wav")

AUDIO_PATHS = {
    # --- BGM ---
    "theme_overworld":   _m("main_theme.ogg"),
    "theme_underground": _m("underground_level.ogg"),
    "theme_castle":      _m("bowser_castle.ogg"),
    "theme_underwater":  _m("underground_level.ogg"),   # stesso dell'underground
    "theme_hurry":       _m("hurry.ogg"),
    "theme_gameover":    _s("player/mario_game_over.mp3"),
    "theme_win":         _s("world/goal_flag_reached.ogg"),
    "theme_bowser_win":  _m("bowser_is_defetead.ogg"),
    "theme_title":       _m("menu_theme.ogg"),
    "theme_bowser":      _m("bowser_bossfight_theme.ogg"),
    "theme_star":        _m("bowser_is_defetead.ogg"),
    # --- SFX player ---
    "sfx_jump":          _s("player/mario_jump_when_small.ogg"),
    "sfx_jump_big":      _s("player/mario_jump_when_big.mp3"),
    "sfx_die":           _DEATH_SFX,
    # sfx_mario_falling eliminato: alias identico a sfx_die → usa sfx_die
    "sfx_grow":          _GROW_SFX,
    "sfx_shrink":        _s("player/mario_takes_damage.mp3"),
    "sfx_fireball":      _s("player/fireball_thrown_by_mario.ogg"),
    "sfx_gameover":      _s("player/mario_game_over.mp3"),
    # --- SFX nemici ---
    "sfx_stomp":         _STOMP_SFX,
    # sfx_kick eliminato: alias identico a sfx_stomp → usa sfx_stomp
    "sfx_bowser_dead":   _s("enemies/bowser_is_dead.mp3"),
    "sfx_shell_wall":    _s("enemies/shell_hit_wall.mp3"),
    "sfx_bowser_fire":   _s("enemies/fireball_bowser_when_spitted.mp3"),
    # --- SFX powerup ---
    "sfx_coin":             _s("powerups/coin_is_picked.ogg"),
    "sfx_1up":              _s("powerups/1up.ogg"),
    "sfx_powerup_mushroom": _GROW_SFX,
    # sfx_powerup_flower eliminato: alias identico a sfx_powerup_mushroom
    "sfx_powerup_star":     _s("powerups/star_power_picked_up.mp3"),
    "sfx_spring":           _s("powerups/spring_sound.mp3"),
    "sfx_vine":             _s("powerups/vine_grow.mp3"),
    # --- SFX mondo ---
    "sfx_brick_bump":      _BRICK_SFX,
    # sfx_block_destroyed eliminato: alias identico a sfx_brick_bump
    "sfx_pause":           _s("world/pause.wav"),
    "sfx_pipe":            _s("world/inside_and_out_of_pipe.ogg"),
    "sfx_goal_flag":       _s("world/goal_flag_reached.ogg"),
    "sfx_powerup_emerge":  _s("world/power_up_emerge_from_block.mp3"),
    "sfx_princess":        _s("world/princess_is_rescued.mp3"),
}
