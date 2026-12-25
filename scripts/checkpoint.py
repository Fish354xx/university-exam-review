"""Persist and validate course review work units in a project directory."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import tempfile


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest() if hasattr(
            hashlib, "file_digest"
        ) else hash_stream(stream)


def hash_stream(stream):
    hasher = hashlib.sha256()
    for chunk in iter(lambda: stream.read(1024 * 1024), b""):
        hasher.update(chunk)
    return hasher.hexdigest()


def project_file(root, value):
    path = (root / value).resolve()
    if not path.is_relative_to(root) or not path.is_file():
        raise ValueError(f"Expected a project file: {value}")
    return path


def snapshot(root, paths):
    files = [project_file(root, value) for value in paths]
    return {path.relative_to(root).as_posix(): digest(path) for path in files}


def entry_digest(entry):
    return hashlib.sha256(json.dumps(entry, sort_keys=True).encode("utf-8")).hexdigest()


def validity(root, state, unit, visiting=None):
    if visiting is None:
        visiting = set()
    if unit in visiting:
        return False, f"cyclic dependency: {unit}"
    entry = state.get(unit)
    if entry is None:
        return False, f"missing checkpoint: {unit}"
    for name, expected in (entry["inputs"] | entry["outputs"]).items():
        try:
            actual = digest(project_file(root, name))
        except (OSError, ValueError):
            return False, f"missing or unreadable file: {name}"
        if actual != expected:
            return False, f"changed file: {name}"
    for dependency, recorded_digest in entry["dependencies"].items():
        if dependency not in state or entry_digest(state[dependency]) != recorded_digest:
            return False, f"dependency checkpoint changed: {dependency}"
        valid, reason = validity(root, state, dependency, visiting | {unit})
        if not valid:
            return False, reason
    return True, "verified"


def save_atomic(path, state):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=path.parent, delete=False
    ) as stream:
        temporary = Path(stream.name)
        json.dump({"schema": 1, "units": state}, stream, ensure_ascii=False, indent=2)
        stream.flush()
        os.fsync(stream.fileno())
    try:
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", default=".")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("status")
    check = commands.add_parser("check")
    check.add_argument("unit")
    record = commands.add_parser("record")
    record.add_argument("unit")
    record.add_argument("--input", action="append", default=[])
    record.add_argument("--output", action="append", required=True)
    record.add_argument("--dep", action="append", default=[])
    args = parser.parse_args()

    root = Path(args.project).resolve()
    path = root / ".review-work" / ".review-progress" / "state.json"
    legacy_path = root / "result" / ".review-progress" / "state.json"
    if not path.exists() and legacy_path.exists():
        path = legacy_path
    state = json.loads(path.read_text(encoding="utf-8"))["units"] if path.exists() else {}
    if args.command == "status":
        statuses = {}
        for unit in state:
            valid, reason = validity(root, state, unit)
            statuses[unit] = {"valid": valid, "reason": reason}
        print(json.dumps(statuses, ensure_ascii=False, indent=2))
        return 0
    if args.command == "check":
        valid, reason = validity(root, state, args.unit)
        print(json.dumps({"unit": args.unit, "valid": valid, "reason": reason}, ensure_ascii=False))
        return 0 if valid else 1

    for dependency in args.dep:
        valid, reason = validity(root, state, dependency, {args.unit})
        if not valid:
            parser.error(f"Invalid dependency {dependency}: {reason}")
    state[args.unit] = {
        "inputs": snapshot(root, args.input),
        "outputs": snapshot(root, args.output),
        "dependencies": {dependency: entry_digest(state[dependency]) for dependency in args.dep},
    }
    save_atomic(path, state)
    print(f"Recorded {args.unit}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
