from __future__ import annotations

from typing import TYPE_CHECKING

from conda.plugins import hookimpl
from conda.plugins.types import CondaEnvironmentSpecifier2

if TYPE_CHECKING:
    from collections.abc import Iterable


@hookimpl
def conda_environment_specifiers2() -> Iterable[CondaEnvironmentSpecifier2]:
    from .rattler_lock import env, validate

    yield CondaEnvironmentSpecifier2(
        name="py-rattler",
        validate=validate,
        env=env,
    )
