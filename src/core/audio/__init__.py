"""
audio/__init__.py — AudioManager: singleton per musica e SFX.
Usa _MusicMixin e _SfxMixin per separare le responsabilità.
"""
from typing import Optional, Dict
import pygame
from ._music import _MusicMixin
from ._sfx   import _SfxMixin
from ._paths import AUDIO_PATHS, SFX_DIR, MUSIC_DIR  # noqa (re-export per backward compat)


class AudioManager(_MusicMixin, _SfxMixin):
    """
    Singleton audio.
    - _MusicMixin : BGM play/stop/pause/star/hurry
    - _SfxMixin   : caricamento e riproduzione SFX
    """

    _instance: Optional["AudioManager"] = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        self._initialized    = True
        self._sounds: Dict[str, Optional[pygame.mixer.Sound]] = {}
        self._current_music: Optional[str] = None
        self._pre_star_music: Optional[str] = None
        self._music_volume   = 0.6
        self._sfx_volume     = 0.8
        self._enabled        = False
        self._muted          = False

    def initialize(self):
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.pre_init(44100, -16, 2, 256)
                pygame.mixer.init()
            self._enabled = True
            self._load_sounds()
            print("[AudioManager] Audio inizializzato.")
        except Exception as e:
            print("[AudioManager] Mixer non disponibile: %s" % e)
            self._enabled = False

    @property
    def is_muted(self):
        return self._muted
