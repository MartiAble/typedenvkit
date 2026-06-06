from dataclasses import dataclass, field
from typing import Optional

import pytest

from typedenvkit import EnvDecodeError, MissingEnvError, from_env


@dataclass
class AppSettings:
    host: str
    port: int
    debug: bool = False
    tags: list[str] = field(default_factory=list)


@dataclass
class PrefixedSettings:
    timeout: float
    region: str = field(metadata={"env": "AWS_REGION"})
    token: str = field(metadata={"aliases": ["LEGACY_TOKEN"]})


@dataclass
class OptionalSettings:
    nickname: Optional[str]
    retries: Optional[int]


@dataclass
class JsonSettings:
    payload: dict[str, str]
    flags: list[int] = field(metadata={"separator": ";"})


@dataclass
class ForcedJsonSettings:
    payload: object = field(metadata={"json": True})


def test_loads_basic_types_from_source_mapping():
    settings = from_env(
        AppSettings,
        source={"HOST": "localhost", "PORT": "8000", "DEBUG": "yes", "TAGS": "api,worker"},
    )

    assert settings.host == "localhost"
    assert settings.port == 8000
    assert settings.debug is True
    assert settings.tags == ["api", "worker"]


def test_supports_prefix_explicit_env_and_aliases():
    settings = from_env(
        PrefixedSettings,
        prefix="app_",
        source={"APP_TIMEOUT": "1.5", "AWS_REGION": "eu-central-1", "LEGACY_TOKEN": "secret"},
    )

    assert settings.timeout == 1.5
    assert settings.region == "eu-central-1"
    assert settings.token == "secret"


def test_optional_fields_become_none_when_missing_or_blank():
    settings = from_env(OptionalSettings, source={"NICKNAME": "", "RETRIES": ""})

    assert settings.nickname is None
    assert settings.retries is None


def test_dict_fields_use_json_and_custom_separator_for_lists():
    settings = from_env(JsonSettings, source={"PAYLOAD": '{"a":"b"}', "FLAGS": "1;2;3"})

    assert settings.payload == {"a": "b"}
    assert settings.flags == [1, 2, 3]


def test_forced_json_mode_loads_arbitrary_json_payloads():
    settings = from_env(ForcedJsonSettings, source={"PAYLOAD": '[1, 2, 3]'})

    assert settings.payload == [1, 2, 3]


def test_missing_required_field_raises_clear_error():
    with pytest.raises(MissingEnvError) as exc:
        from_env(AppSettings, source={"HOST": "localhost"})

    assert "PORT" in str(exc.value)


def test_invalid_boolean_raises_decode_error():
    with pytest.raises(EnvDecodeError):
        from_env(AppSettings, source={"HOST": "localhost", "PORT": "8000", "DEBUG": "maybe"})


def test_invalid_json_raises_decode_error():
    with pytest.raises(EnvDecodeError):
        from_env(ForcedJsonSettings, source={"PAYLOAD": "not-json"})
