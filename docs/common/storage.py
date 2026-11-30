"""Persistencia simple del progreso en un archivo JSON.

Se guarda en ~/.mini_mi/progress.json para que sobreviva entre sesiones
y sea borrable por el adulto desde el sistema de archivos.
"""

import json
from pathlib import Path

SAVE_DIR = Path.home() / ".mini_mi"
SAVE_PATH = SAVE_DIR / "progress.json"


def _default():
    return {
        "leaves": {"best_streak": 0, "times_played": 0},
        "house":  {"best_pieces": 0, "times_played": 0},
        "words":  {"best_correct": 0, "times_played": 0},
    }


class Storage:
    def __init__(self):
        SAVE_DIR.mkdir(parents=True, exist_ok=True)
        self.data = self._load()

    def _load(self):
        if SAVE_PATH.exists():
            try:
                with open(SAVE_PATH, "r", encoding="utf-8") as f:
                    loaded = json.load(f)
                base = _default()
                # merge: mantener defaults si faltan claves
                for k, v in base.items():
                    loaded.setdefault(k, v)
                return loaded
            except Exception:
                pass
        return _default()

    def _save(self):
        with open(SAVE_PATH, "w", encoding="utf-8") as f:
            json.dump(self.data, f, indent=2, ensure_ascii=False)

    def record_leaves(self, correct_first_try: int):
        g = self.data["leaves"]
        g["times_played"] += 1
        if correct_first_try > g["best_streak"]:
            g["best_streak"] = correct_first_try
        self._save()

    def record_house(self, pieces_correct: int):
        g = self.data["house"]
        g["times_played"] += 1
        if pieces_correct > g["best_pieces"]:
            g["best_pieces"] = pieces_correct
        self._save()

    def record_words(self, correct: int):
        g = self.data["words"]
        g["times_played"] += 1
        if correct > g["best_correct"]:
            g["best_correct"] = correct
        self._save()

    def has_progress(self) -> bool:
        return any(g.get("times_played", 0) > 0 for g in self.data.values())
