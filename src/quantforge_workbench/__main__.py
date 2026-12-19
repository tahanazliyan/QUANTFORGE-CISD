"""Command-line entry point for ``python -m quantforge_workbench``.

Importing this module has no side effects. The Qt application and the main
window are created only when this module is executed as ``__main__``, which
delegates to :func:`quantforge_workbench.app.main`.
"""

from __future__ import annotations

import sys

from .app import main

if __name__ == "__main__":
    sys.exit(main())
