from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from conda.models.environment import Environment
from conda.plugins.types import EnvironmentSpecBase

if TYPE_CHECKING:
    from conda.common.path import PathType


class RattlerLock(EnvironmentSpecBase):
    def __init__(self, path: PathType):
        self.path = Path(path).resolve()

    def can_handle(self) -> bool:
        return False

    @property
    def env(self) -> Environment:
        return None