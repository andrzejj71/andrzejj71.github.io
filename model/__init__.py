"""Model predykcyjny NBA - Stats (etap 1): minuty, tempo, obrona rywala, nieobecności kolegów, rozkłady wyników.

Wszystko liczone chronologicznie: stan modelu przed meczem zawiera wyłącznie dane z meczów wcześniejszych.
Ten sam kod służy do prognoz na żywo (projections.json) i do testu historycznego (model/evaluate.py)."""

MODEL_VERSION = "2.0"
