"""Versioned player-document codec; no gameplay or filesystem dependencies."""

import hashlib
import hmac
import json
import re
from dataclasses import dataclass

CURRENT_SCHEMA = 2
SAVE_NAMES = ("checkpoint", "preferences", "records", "statistics")
MAX_BYTES = 64 * 1024 * 1024
SAFE_NAME = re.compile(r"[a-z][a-z0-9_-]{0,63}\Z")


class UnsupportedSchema(ValueError):
    """A document belongs to an unsupported version."""


@dataclass(frozen=True)
class Decoded:
    schema: int
    payload: dict

    def flat(self):
        return {**self.payload, "schema": self.schema}


def validate_name(name):
    if not isinstance(name, str) or not SAFE_NAME.fullmatch(name):
        raise ValueError("Invalid save document name.")
    return name


def canonical(data):
    return json.dumps(
        data, sort_keys=True, ensure_ascii=True, separators=(",", ":"), allow_nan=False
    ).encode("utf-8")


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON key: {key}")
        result[key] = value
    return result


def reject_constant(value):
    raise ValueError(f"Invalid JSON number: {value}")


def parse(raw):
    if len(raw) > MAX_BYTES:
        raise ValueError("Save document exceeds 64 MiB.")
    data = json.loads(
        raw.decode("utf-8-sig"), object_pairs_hook=unique_object, parse_constant=reject_constant
    )
    if not isinstance(data, dict):
        raise ValueError("Expected a JSON object.")
    # Also reject numbers that overflow to infinity during JSON parsing.
    canonical(data)
    return data


def encode(name, data):
    validate_name(name)
    if not isinstance(data, dict):
        raise ValueError("Save payload must be an object.")
    payload = {key: value for key, value in data.items() if key != "schema"}
    document = {"schema": CURRENT_SCHEMA, "kind": name, "payload": payload}
    checksum = digest(canonical(document))
    raw = (json.dumps({**document, "sha256": checksum}, indent=2, allow_nan=False) + "\n").encode(
        "utf-8"
    )
    # Round-trip validation catches ambiguous non-string keys and invalid structures.
    decode(name, raw)
    return raw


def decode(name, raw):
    validate_name(name)
    data = parse(raw)
    schema = data.get("schema")
    if type(schema) is not int:
        raise ValueError("Missing or invalid save schema.")
    if schema == 1:
        # Preserve every legacy field. Game-specific validation remains in persistence.
        return Decoded(1, {key: value for key, value in data.items() if key != "schema"})
    if schema != CURRENT_SCHEMA:
        raise UnsupportedSchema(f"Unsupported save schema {schema}.")
    if set(data) != {"schema", "kind", "payload", "sha256"}:
        raise ValueError("Invalid schema-2 envelope.")
    if data["kind"] != name:
        raise ValueError("Save document kind does not match its filename.")
    payload = data["payload"]
    checksum = data["sha256"]
    if not isinstance(payload, dict) or "schema" in payload:
        raise ValueError("Invalid schema-2 payload.")
    if not isinstance(checksum, str) or not re.fullmatch(r"[0-9a-f]{64}", checksum):
        raise ValueError("Invalid save checksum.")
    expected = digest(canonical({key: value for key, value in data.items() if key != "sha256"}))
    if not hmac.compare_digest(checksum, expected):
        raise ValueError("Save checksum mismatch.")
    return Decoded(schema, payload)
