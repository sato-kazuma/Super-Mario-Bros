#!/usr/bin/env python3
"""
main_tools.py — Entrypoint unificato per tutti i tool di sviluppo livelli.

Uso:
    python tools/main_tools.py gif          <gif> [col_start] [col_end]
    python tools/main_tools.py generator    <gif> [col_start] [col_end] [--method sprite|palette]
    python tools/main_tools.py pipeline     <gif>   # gif_to_level poi level_generator in sequenza

Esempi:
    python tools/main_tools.py gif       assets/levels/mario-1-1.gif
    python tools/main_tools.py generator assets/levels/mario-1-1.gif --method sprite
    python tools/main_tools.py pipeline  assets/levels/mario-1-1.gif
"""

import sys
import os

# Assicura che la root del progetto sia nel path
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))


def run_gif_to_level(args):
    """Chiama tools/gif_to_level.py (classificazione palette colore)."""
    from gif_to_level import convert
    if not args:
        print("Uso: main_tools.py gif <percorso.gif> [col_start] [col_end]")
        return 1
    gif_path   = args[0]
    col_start  = int(args[1]) if len(args) > 1 else 0
    col_end    = int(args[2]) if len(args) > 2 else None
    if not os.path.exists(gif_path):
        alt = os.path.join(ROOT, gif_path)
        if os.path.exists(alt):
            gif_path = alt
    convert(gif_path, col_start=col_start, col_end=col_end)
    return 0


def run_level_generator(args):
    """Chiama tools/level_generator/main.py (sprite matching, più preciso)."""
    gen_dir = os.path.join(ROOT, "tools", "level_generator")
    sys.path.insert(0, gen_dir)
    import importlib.util
    spec   = importlib.util.spec_from_file_location("lg_main", os.path.join(gen_dir, "main.py"))
    module = importlib.util.module_from_spec(spec)
    # Passa gli argomenti al sotto-main
    old_argv   = sys.argv[:]
    sys.argv   = ["main.py"] + args
    spec.loader.exec_module(module)
    sys.argv   = old_argv
    return 0


def run_pipeline(args):
    """
    Pipeline completa: prima gif_to_level (colore), poi level_generator (sprite).
    Output a confronto per validazione incrociata.
    """
    if not args:
        print("Uso: main_tools.py pipeline <percorso.gif>")
        return 1
    gif_path = args[0]

    print("=" * 60)
    print("FASE 1 — gif_to_level (classificazione palette colore)")
    print("=" * 60)
    run_gif_to_level([gif_path])

    print()
    print("=" * 60)
    print("FASE 2 — level_generator (sprite matching)")
    print("=" * 60)
    run_level_generator([gif_path])
    return 0


def main():
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        return 1

    command = args[0].lower()
    rest    = args[1:]

    if command == "gif":
        return run_gif_to_level(rest)
    elif command == "generator":
        return run_level_generator(rest)
    elif command == "pipeline":
        return run_pipeline(rest)
    else:
        print(f"Comando sconosciuto: {command!r}")
        print(__doc__)
        return 1


if __name__ == "__main__":
    sys.exit(main())
