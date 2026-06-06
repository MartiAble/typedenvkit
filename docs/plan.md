# typedenvkit MVP plan

## 1) Chosen stack and package idea

- **Stack:** Python
- **Package:** `typedenvkit`
- **Idea:** a tiny library that loads environment variables into dataclasses with strict, readable type coercion.

Why this idea:

- useful in many small services and scripts
- small enough for one high-quality MVP release
- easy to verify with tests
- publishable as a focused standalone utility

## 2) PM stage

### MVP

Ship a dependency-light helper that:

- constructs a dataclass from environment variables or a mapping
- supports common scalar types and a few practical containers
- provides clear missing/invalid value errors
- supports prefixes, explicit env names, and aliases

### Release checklist

- [x] pick package name and scope
- [x] define public API
- [x] implement core loader
- [x] add tests for happy path and failure cases
- [x] write README in English
- [x] add GitHub Actions CI
- [x] verify repo structure
- [x] document limitations and assumptions
- [x] publish to public GitHub repo

## 3) Spec / design stage

### Developer experience

- one main function: `from_env(...)`
- works with `os.environ` by default
- works with plain mappings in tests
- customization via standard dataclass metadata

### API shape

```python
from_env(cls, *, source: Mapping[str, str] | None = None, prefix: str = "") -> cls
```

### README structure

1. value proposition
2. installation
3. quick start
4. API design
5. field metadata customization
6. errors
7. limitations
8. development notes

### Package architecture

- `typedenvkit/__init__.py` public exports
- `typedenvkit/core.py` implementation and exceptions
- `tests/test_core.py` behavior tests

## 4) Dev stage

Implemented:

- dataclass loader
- type coercion for `str`, `int`, `float`, `bool`
- `Optional[T]`
- list / tuple parsing with configurable separator
- JSON-backed `dict` loading
- forced JSON decoding via metadata
- missing field and decode error classes
- pytest suite
- GitHub Actions CI

## 5) Acceptance stage

Repository should contain:

- package source under `src/`
- tests
- docs/plan.md
- README
- pyproject
- CI workflow

### Explicit limitations / unverified assumptions

- runtime verified only against local Python 3.12 during this run
- GitHub Actions matrix is prepared for 3.10–3.12 but not executed before publication
- package was not uploaded to PyPI in this run
- generic `dict[K, V]` value typing is not deeply enforced
- nested dataclasses are out of scope for v0.1.0
