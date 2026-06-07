#!/usr/bin/env python3
"""
Level Generator — entrypoint CLI.

Usa sprite matching per estrarre tile_rows[] dalle GIF NES originali.
Molto più preciso del metodo colore-palette.

Uso:
    python main.py <gif_path> [col_start] [col_end]
    python main.py ../../assets/levels/mario-1-1.gif
    python main.py ../../assets/levels/mario-1-1.gif 0 50
    python main.py ../../assets/levels/mario-1-1.gif --all
    python main.py ../../assets/levels/mario-1-2.gif -o out/1-2.txt
    python main.py ../../assets/levels/mario-1-1.gif --threshold 0.20

Metodi disponibili:
    --method sprite   (default) confronto sprite reali, più preciso
    --method palette  classificazione colore palette NES, più veloce
"""

import sys
import os
import argparse

_TOOL_DIR = os.path.dirname(os.path.abspath(__file__))
_ROOT     = os.path.dirname(os.path.dirname(_TOOL_DIR))   # root progetto
sys.path.insert(0, os.path.dirname(_TOOL_DIR))             # tools/


def _resolve_gif(path: str) -> str:
    if os.path.exists(path):
        return path
    alt = os.path.join(_ROOT, path)
    if os.path.exists(alt):
        return alt
    return path


def main():
    parser = argparse.ArgumentParser(
        description="Converte GIF NES in tile_rows[] per level_data.py",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument("gif", nargs="?", help="Percorso alla GIF del livello")
    parser.add_argument("col_start", nargs="?", type=int, default=0)
    parser.add_argument("col_end",   nargs="?", type=int, default=None)
    parser.add_argument("--method",    choices=["sprite", "palette"], default="sprite",
                        help="Metodo di classificazione (default: sprite)")
    parser.add_argument("--threshold", type=float, default=None,
                        help="Soglia MSE per sprite matching (default: 0.18)")
    parser.add_argument("--theme",     choices=["overworld", "underground", "castle"],
                        default=None, help="Forza il tema (solo per --method palette)")
    parser.add_argument("--all",       dest="all_levels", action="store_true",
                        help="Processa tutti i livelli in assets/levels/")
    parser.add_argument("--output", "-o", default=None,
                        help="File di output (default: stdout)")
    args = parser.parse_args()

    assets_root = os.path.join(_ROOT, "assets")

    if args.all_levels:
        levels_dir = os.path.join(assets_root, "levels")
        gif_files  = sorted(
            f for f in os.listdir(levels_dir)
            if f.endswith(".gif") and f.startswith("mario-") and "underground" not in f and "start" not in f
        )
        # Per --all usiamo sempre sprite matching
        if args.method == "sprite":
            from level_generator.sprite_matcher import SpriteMatcher
            matcher = SpriteMatcher(assets_root, sky_threshold=args.threshold)

        for gf in gif_files:
            path = os.path.join(levels_dir, gf)
            print("\n" + "=" * 70)
            print("# FILE: %s" % gf)
            print("=" * 70)
            try:
                if args.method == "sprite":
                    result = matcher.encode_to_python(path,
                                                      col_start=args.col_start,
                                                      col_end=args.col_end)
                else:
                    from level_generator.encoder import LevelEncoder
                    result = LevelEncoder().encode_to_python(path,
                                                             col_start=args.col_start,
                                                             col_end=args.col_end,
                                                             theme=args.theme)
                print(result)
            except Exception as e:
                print("# ERRORE: %s" % e)
        return

    if not args.gif:
        parser.print_help()
        sys.exit(0)

    gif_path = _resolve_gif(args.gif)
    if not os.path.exists(gif_path):
        print("Errore: file non trovato: %s" % gif_path, file=sys.stderr)
        sys.exit(1)

    try:
        if args.method == "sprite":
            from level_generator.sprite_matcher import SpriteMatcher
            matcher = SpriteMatcher(assets_root, sky_threshold=args.threshold)
            result  = matcher.encode_to_python(gif_path,
                                                col_start=args.col_start,
                                                col_end=args.col_end)
        else:
            from level_generator.encoder import LevelEncoder
            result = LevelEncoder().encode_to_python(gif_path,
                                                     col_start=args.col_start,
                                                     col_end=args.col_end,
                                                     theme=args.theme)
    except ImportError as e:
        print("Errore dipendenza: %s" % e, file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        import traceback
        print("Errore: %s" % e, file=sys.stderr)
        traceback.print_exc()
        sys.exit(1)

    if args.output:
        os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(result)
        print("Output scritto in: %s" % args.output)
    else:
        print(result)


if __name__ == "__main__":
    main()
