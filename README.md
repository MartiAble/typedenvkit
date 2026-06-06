# typedenvkit

Load environment variables into Python dataclasses with typed coercion, aliases, prefixes, and readable errors.

## Why

Small services often need configuration loading that is:

- typed
- explicit
- easy to test
- dependency-light

`typedenvkit` focuses on one thing: converting environment variables (or any `Mapping[str, str]`) into a dataclass instance.

## MVP scope

- dataclass-first API
- `str`, `int`, `float`, `bool`
- `Optional[T]`
- `list[T]`, `tuple[T, ...]` via separators
- `dict[...]` via JSON
- field-level env name override
- aliases for migration compatibility
- prefix support
- clear exceptions for missing or invalid values

## Installation

```bash
pip install typedenvkit
```

## Quick start

```python
from dataclasses import dataclass, field
from typedenvkit import from_env

@dataclass
class Settings:
    host: str
    port: int
    debug: bool = False
    tags: list[str] = field(default_factory=list)

settings = from_env(
    Settings,
    source={
        "HOST": "127.0.0.1",
        "PORT": "8000",
        "DEBUG": "true",
        "TAGS": "api,worker",
    },
)
```

## API design

### `from_env(cls, *, source=None, prefix="")`

- `cls`: a dataclass type
- `source`: defaults to `os.environ`, but any mapping can be used for tests
- `prefix`: prepended before the auto-generated field name, then uppercased

Returns an instance of `cls`.

## Field metadata

Use dataclass field metadata to customize decoding.

### Explicit env name

```python
from dataclasses import dataclass, field

@dataclass
class Settings:
    region: str = field(metadata={"env": "AWS_REGION"})
```

### Aliases

```python
from dataclasses import dataclass, field

@dataclass
class Settings:
    token: str = field(metadata={"aliases": ["LEGACY_TOKEN"]})
```

### Custom separator for lists

```python
from dataclasses import dataclass, field

@dataclass
class Settings:
    ports: list[int] = field(metadata={"separator": ";"})
```

### Forced JSON mode

```python
from dataclasses import dataclass, field

@dataclass
class Settings:
    payload: object = field(metadata={"json": True})
```

## Errors

- `MissingEnvError`: required variable was not found
- `EnvDecodeError`: variable exists but could not be converted
- `EnvFieldError`: shared base exception

## Example with prefix

```python
from dataclasses import dataclass
from typedenvkit import from_env

@dataclass
class Settings:
    timeout: float

settings = from_env(Settings, prefix="app_")
# reads APP_TIMEOUT
```

## Repository structure

- `src/typedenvkit/` — package code
- `tests/` — pytest suite
- `.github/workflows/ci.yml` — CI
- `docs/plan.md` — PM/spec/release notes for this MVP

## Limitations

Current version intentionally stays small:

- nested dataclasses are not supported yet
- unions beyond `Optional[T]` are not supported
- `dict` values are JSON-decoded but not recursively type-checked
- no `.env` file reader is included

## Development

```bash
python -m venv .venv
. .venv/bin/activate
pip install -U pip pytest
pip install -e .
pytest
```

## License

MIT
