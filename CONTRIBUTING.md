# Contributing

1. `python -m unittest discover -s tests -v` must pass. Add a test for every change.
2. Check numbers against an independent source: `python tests/validate_against_scipy.py`, `python tests/validate_ml_stats.py`, `python tests/accuracy_audit.py` (they need `numpy scipy pandas scikit-learn openpyxl`).
3. Keep 1.x compatible: never change what an existing program does. New things are new functions, not new words. Names built in at 1.0 stay reserved.
4. Keep it to one file and the standard library. Python 3.8 syntax only.
5. Error messages are for beginners: say the line, say what is wrong, say how to fix it.
6. Update `CHANGELOG.md` and the reference (`LANGUAGE.md`, `FINANCE.md`, `DATA_SCIENCE.md`).
