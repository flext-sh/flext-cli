"""Packaged CLI help rendered from the registered application at build time.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import json
import os
import sys
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence
    from pathlib import Path


class FlextCliHelpProjection:
    """Publish deterministic help and serve only exact, static help requests."""

    @staticmethod
    def publish(path: Path, pages: Mapping[str, str], *, apply: bool) -> None:
        """Write the projection or verify that the packaged text still matches.

        Raises:
            RuntimeError: If a page is empty or verification detects drift.

        """
        if not pages or not all(pages.values()):
            msg = f"Missing CLI help in {path}"
            raise RuntimeError(msg)
        expected = json.dumps(pages, ensure_ascii=False, sort_keys=True, indent=2)
        expected += "\n"
        if path.exists() and path.read_text(encoding="utf-8") == expected:
            return
        if not apply:
            msg = f"CLI help differs from registered commands: {path}"
            raise RuntimeError(msg)
        path.write_text(expected, encoding="utf-8")

    @staticmethod
    def emit(
        path: Path,
        args: Sequence[str],
        *,
        dynamic_prefixes: tuple[str, ...],
    ) -> bool:
        """Leave options, completion, dynamic settings and errors to the parser.

        Returns:
            Whether the exact help invocation has been rendered.

        """
        if not args or args[-1] not in {"--help", "-h"}:
            return False
        if any(key.startswith(dynamic_prefixes) for key in os.environ):
            return False
        if any(not token or " " in token for token in args):
            return False
        pages: dict[str, str] = json.loads(path.read_text(encoding="utf-8"))
        page = pages.get(" ".join(args))
        if page is None:
            return False
        sys.stdout.write(page)
        return True


__all__ = ["FlextCliHelpProjection"]
