from __future__ import annotations

import json
import os
from dataclasses import MISSING, fields, is_dataclass
from typing import Any, Mapping, TypeVar, get_args, get_origin, get_type_hints

T = TypeVar("T")

TRUE_VALUES = {"1", "true", "yes", "y", "on"}
FALSE_VALUES = {"0", "false", "no", "n", "off"}


class EnvFieldError(ValueError):
    """Base error for environment decoding."""


class MissingEnvError(EnvFieldError):
    """Raised when a required environment variable is missing."""


class EnvDecodeError(EnvFieldError):
    """Raised when an environment variable cannot be coerced."""


class _Unset:
    pass


UNSET = _Unset()


def from_env(cls: type[T], *, source: Mapping[str, str] | None = None, prefix: str = "") -> T:
    """Instantiate a dataclass from environment variables.

    Field metadata:
      - env: explicit variable name override
      - aliases: iterable of fallback variable names
      - separator: custom delimiter for list[str]/list[int]/etc
      - json: bool; force JSON decoding for the field
    """
    if not is_dataclass(cls):
        raise TypeError("from_env() expects a dataclass type")

    source = source or os.environ
    hints = get_type_hints(cls)
    values: dict[str, Any] = {}

    for field in fields(cls):
        env_names = _candidate_env_names(field.name, field.metadata, prefix)
        raw_value = UNSET
        matched_name = None
        for name in env_names:
            if name in source:
                raw_value = source[name]
                matched_name = name
                break

        field_type = hints.get(field.name, field.type)
        if raw_value is UNSET:
            if field.default is not MISSING:
                values[field.name] = field.default
                continue
            if field.default_factory is not MISSING:  # type: ignore[attr-defined]
                values[field.name] = field.default_factory()  # type: ignore[misc]
                continue
            if _is_optional(field_type):
                values[field.name] = None
                continue
            raise MissingEnvError(
                f"Missing required environment variable for field '{field.name}'. Tried: {', '.join(env_names)}"
            )

        try:
            values[field.name] = _coerce_value(raw_value, field_type, field.metadata)
        except EnvFieldError as exc:
            raise exc
        except Exception as exc:  # pragma: no cover - fallback guard
            label = matched_name or env_names[0]
            raise EnvDecodeError(f"Failed to decode {label} for field '{field.name}': {exc}") from exc

    return cls(**values)


def _candidate_env_names(field_name: str, metadata: Mapping[str, Any], prefix: str) -> list[str]:
    explicit = metadata.get("env")
    aliases = metadata.get("aliases", ())
    names = []
    if explicit:
        names.append(str(explicit))
    else:
        names.append(f"{prefix}{field_name}".upper())
    names.extend(str(alias) for alias in aliases)
    return names


def _coerce_value(raw: str, target_type: Any, metadata: Mapping[str, Any]) -> Any:
    if metadata.get("json"):
        try:
            return json.loads(raw)
        except json.JSONDecodeError as exc:
            raise EnvDecodeError(f"Invalid JSON value: {raw}") from exc

    origin = get_origin(target_type)
    args = get_args(target_type)

    if _is_optional(target_type):
        inner = next(arg for arg in args if arg is not type(None))
        if raw == "":
            return None
        return _coerce_value(raw, inner, metadata)

    if target_type is str:
        return raw
    if target_type is int:
        return int(raw)
    if target_type is float:
        return float(raw)
    if target_type is bool:
        lowered = raw.strip().lower()
        if lowered in TRUE_VALUES:
            return True
        if lowered in FALSE_VALUES:
            return False
        raise EnvDecodeError(f"Invalid boolean value: {raw}")

    if origin in (list, tuple):
        inner = args[0] if args else str
        separator = metadata.get("separator", ",")
        items = [] if raw == "" else [part.strip() for part in raw.split(separator)]
        coerced = [_coerce_value(item, inner, {}) for item in items]
        return coerced if origin is list else tuple(coerced)

    if origin is dict:
        try:
            parsed = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise EnvDecodeError(f"Expected JSON object for dict field, got: {raw}") from exc
        if not isinstance(parsed, dict):
            raise EnvDecodeError(f"Expected JSON object for dict field, got: {type(parsed).__name__}")
        return parsed

    raise EnvDecodeError(f"Unsupported field type: {target_type!r}")


def _is_optional(target_type: Any) -> bool:
    origin = get_origin(target_type)
    if origin is None:
        return False
    return type(None) in get_args(target_type)
