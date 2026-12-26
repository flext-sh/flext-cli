"""Announce a descendant before its owning process exits or waits.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import os
import subprocess
import sys
import threading
from pathlib import Path


def main() -> None:
    """Run the parent or the descendant identified by the command argument."""
    if sys.argv[1] == "child":
        print(
            os.getpid(),
            os.getpgrp() if os.name == "posix" else 0,
            flush=True,
        )
        threading.Event().wait()
        return

    child = subprocess.Popen(
        [sys.executable, "-I", "-S", __file__, "child"],
        stdout=subprocess.PIPE,
    )
    if child.stdout is None:
        raise RuntimeError("The child cannot announce its identity")
    with child.stdout as announced:
        identity = announced.readline()
    if not identity:
        raise RuntimeError("The child exited before announcing its identity")
    Path(sys.argv[2]).write_bytes(identity)
    if sys.argv[1] == "deadline":
        child.wait()


if __name__ == "__main__":
    main()
