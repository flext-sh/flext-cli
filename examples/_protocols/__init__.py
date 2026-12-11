# AUTO-GENERATED FILE — Regenerate with: make check
"""Examples. Protocols package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from examples._protocols.examples_advanced import (
        ExamplesFlextCliProtocolsExamplesAdvanced,
    )
    from examples._protocols.examples_common import (
        ExamplesFlextCliProtocolsExamplesCommon,
    )
    from examples._protocols.examples_database import (
        ExamplesFlextCliProtocolsExamplesDatabase,
    )


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "ExamplesFlextCliProtocolsExamplesAdvanced": ".examples_advanced",
    "ExamplesFlextCliProtocolsExamplesCommon": ".examples_common",
    "ExamplesFlextCliProtocolsExamplesDatabase": ".examples_database",
}
__all__ = (
    "ExamplesFlextCliProtocolsExamplesAdvanced",
    "ExamplesFlextCliProtocolsExamplesCommon",
    "ExamplesFlextCliProtocolsExamplesDatabase",
)

install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)
