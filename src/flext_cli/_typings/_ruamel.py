"""Lazy imports for _ruamel.

Copyright (c) 2026 FLEXT Team. All rights reserved.
src/flext_cli/_typings/_ruamel
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from ruamel.yaml.comments import CommentedMap, CommentedSeq
from ruamel.yaml.tokens import CommentToken

__all__ = ["CommentToken", "CommentedMap", "CommentedSeq"]
