# conda-rattler-lockfile

Use py-rattler to read rattler lock files.

This is an idea for how do write a conda environment spec plugin for the api change proposed in https://github.com/conda/conda/pull/15758.

This plugin uses [py-rattler](https://github.com/conda/rattler/tree/main/py-rattler).

## Implementation notes

This plugin works by calling the py-rattler `Lockfile.from_path` function. For example:

```
from rattler.lock import LockFile

lockfile = LockFile.from_path(path)
```

Since the proposed api no longer passes the path to the environment file the plugin must create a temporary file to dump the data. For example,

```
_, path = tempfile.mkstemp()
with open(path, "w") as f:
    f.write(data)
try:
    lockfile = LockFile.from_path(path)
finally:
    os.remove(path)
return lockfile
```

This can be cached on the data key so as to reduce io. However, it's not ideal.

### Approaches to improve loading lockfiles

#### 1. Restore passing the filepath to the environment spec api

This would make the env spec api look something like:

```
@dataclass
class CondaEnvironmentSpecifier2(CondaPlugin):
    name: str
    env: Callable[[str, PathType], Environment]
    validate: Callable[[str, PathType], bool]
    aliases: tuple[str, ...] = field(default_factory=tuple)
    default_filenames: tuple[str, ...] = field(default_factory=tuple)
    detection_supported: bool = True
```

This would avoid the need to make a temporary file to read, reducing io.

#### 2. Expose loading Lockfile from a string/stream

Rattler has a [`Lockfile::from_reader` function]https://github.com/conda/rattler/blob/main/crates/rattler_lock/src/lib.rs#L181 that is not exposed in py-rattler. 

Is it possible to expose this api in py-rattler? Would this remove the need for writing a file? Would this actually minimize io?

## Performance
Despite the increased io load there is some speed increase using py-rattler based plugin compared to the [`conda-lockfiles` implementation](https://github.com/conda-incubator/conda-lockfiles).

For both these tests we use:
* the pixi lockfile included in this project
* a checkout of [this demo branch](https://github.com/conda/conda/pull/15758) in conda

### this demo implementation

```
$ hyperfine --runs 10 'conda env create -p /tmp/thing --file ../conda-rattler-lockfile/pixi.lock   --env-spec py-rattler  --dry-run' 
Benchmark 1: conda env create -p /tmp/thing --file ../conda-rattler-lockfile/pixi.lock   --env-spec py-rattler  --dry-run
  Time (mean ± σ):     473.8 ms ±  21.0 ms    [User: 416.2 ms, System: 59.6 ms]
  Range (min … max):   447.3 ms … 512.2 ms    10 runs
```

### conda lockfiles implementation

```
$ hyperfine --runs 10 'conda env create -p /tmp/thing --file ../conda-rattler-lockfile/pixi.lock   --env-spec pixi-lock-v6  --dry-run' 
Benchmark 1: conda env create -p /tmp/thing --file ../conda-rattler-lockfile/pixi.lock   --env-spec pixi-lock-v6  --dry-run
  Time (mean ± σ):      1.955 s ±  0.048 s    [User: 1.893 s, System: 0.066 s]
  Range (min … max):    1.891 s …  2.038 s    10 runs
```
