"""Unified report models.

A report is the one document every FLEXT tool can emit about a run: a title, a
verdict, the sections of measured items and the evidence behind each. The
models validate the payload once, at the boundary, and the renderer reuses
them; nothing downstream re-checks a field.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import re
from typing import Annotated, Literal

from flext_core import m

# separadores que ``str.splitlines`` reconhece e que quebrariam a tabela/lista
_SEPARADORES = "\r\n\u2028\u2029\x85\x0b\x0c\x1c-\x1e"
_UM_LINHA = rf"^[^{_SEPARADORES}]+$"
_UM_LINHA_OPCIONAL = rf"^[^{_SEPARADORES}]*$"
_BLOCO_MARKDOWN = re.compile(
    r"^\s*(#{1,6}\s|[-*+]\s|>\s|\d+[.)]\s|```|~~~|[-*_]{3,}\s*$)"
)


class FlextCliModelsReport:
    """Report payload models, exposed flat in ``m.Cli.*``."""

    class ReportItem(m.FrozenModel):
        """One measured item and the evidence behind it."""

        item: Annotated[
            str,
            m.Field(min_length=1, pattern=_UM_LINHA, description="Item label."),
        ]
        status: Literal["ok", "warn", "fail", "info"]
        evidence: Annotated[
            str,
            m.Field(pattern=_UM_LINHA_OPCIONAL, description="Evidence, one line."),
        ] = ""

        @m.field_validator("status", mode="before")
        @classmethod
        def _status_minusculo(cls, valor: object) -> object:
            """Aceita o veredito em maiúsculas, como o parser anterior.

            Returns:
                The resulting ``object``.

            """
            return valor.strip().lower() if isinstance(valor, str) else valor

        @m.field_validator("item", mode="before")
        @classmethod
        def _item_nao_vazio(cls, valor: object) -> object:
            """Texto obrigatório não pode ser só espaço.

            Returns:
                The resulting ``object``.

            Raises:
                ValueError: If item must not be blank.

            """
            if isinstance(valor, str):
                limpo = valor.strip()
                if not limpo:
                    msg = "item must not be blank"
                    raise ValueError(msg)
                return limpo
            return valor

        @m.field_validator("evidence", mode="before")
        @classmethod
        def _evidence_nula_vira_vazio(cls, valor: object) -> object:
            """``null`` opcional vira string vazia, como antes.

            Returns:
                The resulting ``object``.

            """
            return "" if valor is None else valor

    class ReportSection(m.FrozenModel):
        """One named group of measured items."""

        name: Annotated[
            str,
            m.Field(min_length=1, pattern=_UM_LINHA, description="Section name."),
        ]
        items: tuple[FlextCliModelsReport.ReportItem, ...] = m.Field(
            default=(),
            strict=False,
            description="Measured items.",
        )

        @m.field_validator("name", mode="before")
        @classmethod
        def _name_nao_vazio(cls, valor: object) -> object:
            """Nome obrigatório não pode ser só espaço.

            Returns:
                The resulting ``object``.

            Raises:
                ValueError: If name must not be blank.

            """
            if isinstance(valor, str):
                limpo = valor.strip()
                if not limpo:
                    msg = "name must not be blank"
                    raise ValueError(msg)
                return limpo
            return valor

    class ReportRequest(m.FrozenModel):
        """Command request for the unified report renderer."""

        input_path: str = m.Field(
            default="-", description="JSON payload path; '-' reads stdin."
        )
        output_format: Literal["markdown", "json"] = m.Field(
            default="markdown", description="Rendered format."
        )
        output_path: str = m.Field(
            default="-", description="Rendered output path; '-' writes stdout."
        )

    class Report(m.FrozenModel):
        """A validated report ready to render."""

        title: Annotated[
            str,
            m.Field(min_length=1, pattern=_UM_LINHA, description="Report title."),
        ]
        status: Literal["ok", "warn", "fail"]
        summary: Annotated[
            str,
            m.Field(
                pattern=_UM_LINHA_OPCIONAL, description="Optional one-line summary."
            ),
        ] = ""
        sections: tuple[FlextCliModelsReport.ReportSection, ...] = m.Field(
            default=(),
            strict=False,
            description="Measured sections.",
        )

        @m.field_validator("status", mode="before")
        @classmethod
        def _status_minusculo(cls, valor: object) -> object:
            """Aceita o veredito em maiúsculas, como o parser anterior.

            Returns:
                The resulting ``object``.

            """
            return valor.strip().lower() if isinstance(valor, str) else valor

        @m.field_validator("title", mode="before")
        @classmethod
        def _title_nao_vazio(cls, valor: object) -> object:
            """Título obrigatório não pode ser só espaço.

            Returns:
                The resulting ``object``.

            Raises:
                ValueError: If title must not be blank.

            """
            if isinstance(valor, str):
                limpo = valor.strip()
                if not limpo:
                    msg = "title must not be blank"
                    raise ValueError(msg)
                return limpo
            return valor

        @m.field_validator("summary", mode="before")
        @classmethod
        def _summary_nulo_vira_vazio(cls, valor: object) -> object:
            """``null`` opcional vira string vazia, como antes.

            Returns:
                The resulting ``object``.

            """
            return "" if valor is None else valor

        @m.field_validator("summary")
        @classmethod
        def _summary_sem_bloco_markdown(cls, valor: str) -> str:
            """Resumo é texto de uma linha; não pode abrir bloco Markdown.

            Returns:
                The resulting ``str``.

            Raises:
                ValueError: If summary must not start with a Markdown block marker.

            """
            if _BLOCO_MARKDOWN.match(valor):
                msg = "summary must not start with a Markdown block marker"
                raise ValueError(msg)
            return valor


__all__: tuple[str, ...] = ("FlextCliModelsReport",)
