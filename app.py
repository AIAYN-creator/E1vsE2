"""Entry point for hosts that look for an `app` at the repository root, such as Vercel.

The code lives in src/e1vse2; this only puts it on the path and hands over the WSGI app.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from e1vse2.web import app  # noqa: E402

__all__ = ["app"]
