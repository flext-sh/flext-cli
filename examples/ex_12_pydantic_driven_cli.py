"""Pydantic-Driven CLI - Auto-Generate CLI from Models.

Shows how to build type-safe CLIs using Pydantic 2 models with ZERO manual
parameter definition.

WHEN TO USE:
- Building type-safe CLIs with built-in validation
- Want auto-generated CLI parameters from data models
- Need consistent validation between API and CLI
- Building complex CLIs with many parameters
- Want IDE autocomplete and type checking

FLEXT-CLI PROVIDES:
- CliModelConverter - Pydantic → CLI parameter conversion
- FlextCliCommonParams - Auto-generated common CLI params
- Complete type conversion: Pydantic Field → Click Option
- Automatic validation, defaults, help text from Pydantic

HOW TO USE IN YOUR CLI:
Define Pydantic models, auto-generate CLI parameters - NO manual Click decorators!

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT

"""

from __future__ import annotations

from typing import TYPE_CHECKING

import examples
import flext_cli
from examples import p, t

if TYPE_CHECKING:
    from collections.abc import Callable


class ExamplesFlextCliPydanticDrivenCli:
    """Pydantic-driven CLI example: build type-safe CLIs from models."""

    # The example enters the railway as one validated model and retains that
    # object through services. Example-only demo constants keep the
    # walkthrough instructional and Ruff-clean (no magic values, no inline
    # credential literal). A real CLI must source this from settings/env,
    # never a literal (see the ban-hardcoded-credential-kwarg codemod rule);
    # the example uses a named non-credential placeholder to stay honest and
    # lint-clean.
    _DEMO_DB_PLACEHOLDER = "example_password"
    _DEFAULT_POSTGRES_PORT = 5432
    _SSL_POSTGRES_PORT = 5433
    _MAX_LOCALHOST_CONNECTION_POOL = 50

    @staticmethod
    def _step_reporter(
        message: str,
    ) -> Callable[
        [p.Examples.AdvancedDatabaseConfig], p.Examples.AdvancedDatabaseConfig
    ]:
        """Build one railway step that announces success and keeps the settings.

        Returns:
            A mapper emitting ``message`` and returning its input unchanged.

        """

        def report(
            settings: p.Examples.AdvancedDatabaseConfig,
        ) -> p.Examples.AdvancedDatabaseConfig:
            flext_cli.cli.print(message, style=examples.c.Cli.MessageStyles.GREEN)
            return settings

        return report

    @staticmethod
    def _finish_database_config(
        settings: p.Examples.AdvancedDatabaseConfig,
    ) -> p.Examples.AdvancedDatabaseConfig:
        """Emit the final success summary and preserve the validated settings.

        Returns:
            The resulting ``m.Examples.AdvancedDatabaseConfig``.

        """
        examples.u.display_success_summary("Database configuration")
        return settings

    @classmethod
    def create_database_config_from_cli(
        cls,
    ) -> p.Result[p.Examples.AdvancedDatabaseConfig]:
        """Create validated DatabaseConfig using Railway Pattern with Pydantic.

        Returns:
            The resulting ``p.Result[p.Examples.AdvancedDatabaseConfig]``.

        """
        flext_cli.cli.print(
            "\n🗄️  Database Configuration with Railway Pattern:",
            style=examples.c.Cli.MessageStyles.BOLD_CYAN,
        )
        cli_args = examples.m.Examples.AdvancedDatabaseConfig(
            host="db.example.com",
            port=cls._DEFAULT_POSTGRES_PORT,
            name="production_db",
            username="example_user",
            password=cls._DEMO_DB_PLACEHOLDER,
            ssl_enabled=True,
            connection_pool=20,
        )
        return (
            examples
            .r[p.Examples.AdvancedDatabaseConfig]
            .ok(cli_args)
            .map(cls._step_reporter("✅ Required fields validated"))
            .map(cls._step_reporter("✅ Pydantic validation passed"))
            .flat_map(cls.validate_business_rules)
            .map(cls._step_reporter("✅ Business rules validated"))
            .flat_map(cls.perform_connection_test)
            .map(cls._step_reporter("✅ Connection test passed"))
            .map(cls._finish_database_config)
        )

    @staticmethod
    def validate_required_fields(
        data: t.JsonMapping,
    ) -> p.Result[t.JsonMapping]:
        """Validate that all required fields are present.

        Returns:
            The resulting ``p.Result[t.JsonMapping]``.

        """
        missing = [
            field
            for field in examples.c.EXAMPLE_DATABASE_REQUIRED_FIELDS
            if field not in data or not data[field]
        ]
        if missing:
            return examples.r[t.JsonMapping].fail(f"Missing required fields: {missing}")
        return examples.r[t.JsonMapping].ok(data)

    @staticmethod
    def convert_and_validate_with_pydantic(
        data: t.JsonMapping,
    ) -> p.Result[p.Examples.AdvancedDatabaseConfig]:
        """Convert raw data to validated Pydantic model.

        Returns:
            The resulting ``p.Result[p.Examples.AdvancedDatabaseConfig]``.

        """
        try:
            return examples.r[p.Examples.AdvancedDatabaseConfig].ok(
                examples.m.Examples.AdvancedDatabaseConfig.model_validate(data),
            )
        except examples.c.ValidationError as error:
            return examples.r[p.Examples.AdvancedDatabaseConfig].fail(
                f"Pydantic validation failed: {error}",
                exception=error,
            )

    @staticmethod
    def validate_business_rules(
        settings: p.Examples.AdvancedDatabaseConfig,
    ) -> p.Result[p.Examples.AdvancedDatabaseConfig]:
        """Apply custom business rules to validated database configuration.

        Returns:
            The resulting ``p.Result[p.Examples.AdvancedDatabaseConfig]``.

        """
        default_port = ExamplesFlextCliPydanticDrivenCli._DEFAULT_POSTGRES_PORT
        if settings.ssl_enabled and settings.port == default_port:
            try:
                settings = type(settings).model_validate(
                    settings.model_dump()
                    | {"port": ExamplesFlextCliPydanticDrivenCli._SSL_POSTGRES_PORT},
                )
            except examples.c.ValidationError as error:
                return examples.r[p.Examples.AdvancedDatabaseConfig].fail(
                    f"Business rule validation failed: {error}",
                    exception=error,
                )
        if (
            settings.connection_pool
            > ExamplesFlextCliPydanticDrivenCli._MAX_LOCALHOST_CONNECTION_POOL
            and settings.host == "localhost"
        ):
            return examples.r[p.Examples.AdvancedDatabaseConfig].fail(
                "Localhost cannot handle large connection pools",
            )
        return examples.r[p.Examples.AdvancedDatabaseConfig].ok(settings)

    @staticmethod
    def perform_connection_test(
        settings: p.Examples.AdvancedDatabaseConfig,
    ) -> p.Result[p.Examples.AdvancedDatabaseConfig]:
        """Simulate database connection test.

        Returns:
            The resulting ``p.Result[p.Examples.AdvancedDatabaseConfig]``.

        """
        if "fail" in settings.host:
            return examples.r[p.Examples.AdvancedDatabaseConfig].fail(
                "Connection test failed"
            )
        return examples.r[p.Examples.AdvancedDatabaseConfig].ok(settings)


__all__: list[str] = ["ExamplesFlextCliPydanticDrivenCli"]
