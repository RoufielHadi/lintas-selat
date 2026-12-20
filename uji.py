"""Jalankan pengujian dan perbarui folder bukti tanpa membuka jendela."""

import os
import unittest
from pathlib import Path

if __name__ == "__main__":
    os.environ.update(
        SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy", PYGAME_HIDE_SUPPORT_PROMPT="1"
    )
    root = Path(__file__).resolve().parent
    suite = unittest.defaultTestLoader.discover(str(root / "tests"))
    import io

    log = io.StringIO()
    result = unittest.TextTestRunner(stream=log, verbosity=2).run(suite)
    print(log.getvalue())
    (root / "bukti" / "data" / "pengujian.txt").write_text(log.getvalue(), encoding="utf8")
    raise SystemExit(not result.wasSuccessful())
