import os
import tempfile
from functools import lru_cache

from conda.models.environment import Environment
from rattler.lock import LockFile


@lru_cache(maxsize=128)
def load_lockfile(data: str) -> LockFile:
    _, path = tempfile.mkstemp()
    with open(path, "w") as f:
        f.write(data)
    try:
        lockfile = LockFile.from_path(path)
    finally:
        os.remove(path)
    return lockfile


def validate(data: str) -> bool:
    if load_lockfile(data):
        return True
    return False


def env(data: str) -> Environment:
    lockfile = load_lockfile(data)
    return None
