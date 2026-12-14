"""Lazy imports for _ruamel."""

from __future__ import annotations

from ruamel.yaml.comments import CommentedMap, CommentedSeq
from ruamel.yaml.tokens import CommentToken

__all__ = ["CommentToken", "CommentedMap", "CommentedSeq"]
