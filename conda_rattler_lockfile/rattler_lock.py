import json
import os
import tempfile
from functools import lru_cache

from conda.base.context import context
from conda.models.channel import Channel
from conda.models.environment import Environment, EnvironmentConfig
from conda.models.records import PackageRecord
from rattler import CondaLockedBinaryPackage, Platform, PypiLockedPackage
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
    default_env = lockfile.default_environment()

    platform = context.subdir

    channels = default_env.channels()
    config = EnvironmentConfig(
        channels=tuple(Channel(str(channel)).canonical_name for channel in channels),
    )
    pypi_packages = []
    explicit_packages = []
    packages = default_env.packages(Platform(platform))
    for pkg in packages:
        if isinstance(pkg, CondaLockedBinaryPackage):
            package_record_json = pkg.package_record.to_json()
            package_record = PackageRecord.from_objects(
                {"url": pkg.location, **json.loads(package_record_json)}
            )
            explicit_packages.append(package_record)
        elif isinstance(pkg, PypiLockedPackage):
            # TODO: what to do if the package is a local filepath
            pypi_packages.append(pkg.location)

    return Environment(
        config=config,
        prefix=context.target_prefix,
        platform=platform,
        explicit_packages=explicit_packages,
        # swallow external pypi packages for now.
        # conda does not know how to install them if pip
        # is not in the environment.
        # external_packages={"pypi": pypi_packages},
    )
