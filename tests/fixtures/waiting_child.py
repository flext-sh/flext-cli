"""Record the own pid and wait, as the supervised child of deadline-scope tests.

Run as ``python -I -S waiting_child.py <pid-file>``. It needs the standard library
alone, so it runs long before the deadline that its supervisor sets.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import os
import sys
import threading
from pathlib import Path


def main() -> None:
    """Record the pid at the path of the command argument, then wait."""
    Path(sys.argv[1]).write_text(str(os.getpid()), encoding="utf-8")
    threading.Event().wait()


if __name__ == "__main__":
    main()
