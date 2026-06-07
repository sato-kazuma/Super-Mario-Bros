"""
main.py — Entry point unico di Super Mario Bros Python Edition.

Avvio:
    python main.py

Dipendenze:
    pip install -r requirements.txt
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

try:
    import pygame
except ImportError:
    print("ERRORE: pygame non trovato.")
    print("Installa le dipendenze con: pip install -r requirements.txt")
    sys.exit(1)


def main():
    print("=" * 50)
    print("  Super Mario Bros — Python Edition")
    print("  M = mute audio")
    print("  ESC = pausa       |  SHIFT = corri")
    print("=" * 50)

    # Genera i livelli da GIF se non ancora fatto
    try:
        from src.world.level_pipeline import LevelPipeline
        LevelPipeline().ensure_encoded()
    except Exception as e:
        print(f"[warn] LevelPipeline non disponibile: {e}")

    try:
        from src.core.game import GameManager
        game = GameManager()
        game.run()
    except Exception as e:
        print(f"\nErrore durante l'avvio: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
