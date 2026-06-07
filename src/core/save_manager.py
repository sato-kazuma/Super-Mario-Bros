"""
save_manager.py - Salvataggio e caricamento progressi di gioco.

Salva in save.json nella root del progetto:
  - livelli sbloccati
  - ultimo livello raggiunto (world, level)
  - vite e punteggio al momento del salvataggio
"""

import os
import json
from .debug_logger import dbg

_SAVE_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    "save.json"
)

_DEFAULT = {
    "unlocked_levels": [[1, 1]],   # lista di [world, level]
    "last_world": 1,
    "last_level": 1,
    "lives": 3,
    "score": 0,
    "coins": 0,
}


def load_save() -> dict:
    """Carica il file di salvataggio. Se mancante restituisce default."""
    if not os.path.exists(_SAVE_PATH):
        dbg("SaveMgr", "Nessun save trovato, uso default")
        return dict(_DEFAULT)
    try:
        with open(_SAVE_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        # Merge con default per chiavi mancanti
        for key, val in _DEFAULT.items():
            if key not in data:
                data[key] = val
        dbg("SaveMgr", "Save caricato: world=%d-%d unlocked=%d livelli" % (
            data["last_world"], data["last_level"],
            len(data["unlocked_levels"])))
        return data
    except Exception as e:
        dbg("SaveMgr", "ERR load save: %s — uso default" % e)
        return dict(_DEFAULT)


def write_save(data: dict):
    """Scrive il file di salvataggio su disco."""
    try:
        with open(_SAVE_PATH, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        dbg("SaveMgr", "Save scritto: world=%d-%d" % (
            data.get("last_world", 1), data.get("last_level", 1)))
    except Exception as e:
        dbg("SaveMgr", "ERR write save: %s" % e)


def unlock_level(data: dict, world: int, level: int) -> dict:
    """Sblocca un livello e aggiorna last_world/last_level."""
    entry = [world, level]
    if entry not in data["unlocked_levels"]:
        data["unlocked_levels"].append(entry)
    data["last_world"] = world
    data["last_level"] = level
    return data


def is_unlocked(data: dict, world: int, level: int) -> bool:
    """Restituisce True se il livello è sbloccato."""
    # Il primo livello è sempre sbloccato
    if world == 1 and level == 1:
        return True
    return [world, level] in data["unlocked_levels"]
