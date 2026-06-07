"""
_state.py — Enum stati KoopaTroopa e costanti.
"""


class _State:
    WALK        = "walk"
    SHELL_IDLE  = "shell_idle"
    EMERGE_WARN = "emerge_warn"
    SHELL_ROLL  = "shell_roll"
    DEAD        = "dead"


SHELL_IDLE_FRAMES  = 180   # 3s a 60fps
EMERGE_WARN_FRAMES = 60    # 1s
MAX_BOUNCES        = 4
