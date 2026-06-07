"""
debug_logger.py — Logger centralizzato per il debug del gioco.

Scrive su debug.log nella root del progetto.
Uso:
    from .debug_logger import dbg
    dbg("Mario", "state=big vel=(1.2, 0.0)")

Formato riga:
    [HH:MM:SS.mmm] [MODULO] messaggio
"""

import os
import sys
from datetime import datetime
from typing import Optional

_LOG_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    "debug.log"
)

_enabled  = True
_log_file = None


def _get_file():
    global _log_file
    if _log_file is None:
        _log_file = open(_LOG_PATH, "a", encoding="utf-8", buffering=1)
        _log_file.write(f"\n{'='*60}\n")
        _log_file.write(f"  SESSION START: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        _log_file.write(f"{'='*60}\n")
    return _log_file


def dbg(module: str, message: str):
    """Scrive una riga di debug nel log file."""
    if not _enabled:
        return
    ts = datetime.now().strftime("%H:%M:%S.%f")[:-3]
    line = f"[{ts}] [{module:<14}] {message}\n"
    _get_file().write(line)


def section(title: str):
    """Separatore visivo nel log."""
    if not _enabled:
        return
    _get_file().write(f"\n--- {title} ---\n")


def close():
    """Chiude il file log (da chiamare alla fine del gioco)."""
    global _log_file
    if _log_file:
        _log_file.write(f"\n[SESSION END: {datetime.now().strftime('%H:%M:%S')}]\n")
        _log_file.close()
        _log_file = None
