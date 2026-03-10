from __future__ import annotations

from typing import TYPE_CHECKING

from conda.plugins import hookimpl
from conda.plugins.types import CondaEnvironmentSpecifier

if TYPE_CHECKING:
    from collections.abc import Iterable


@hookimpl
def conda_environment_specifiers() -> Iterable[CondaEnvironmentSpecifier]:
    from .rattler_lock import RattlerLock

    yield CondaEnvironmentSpecifier(
        name="py-rattler",
        environment_spec=RattlerLock,
    )
