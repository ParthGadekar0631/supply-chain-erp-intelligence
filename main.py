"""Build and check immutable synthetic source CSVs."""
import argparse
import hashlib
import json

import duckdb
from src.models import build
from pathlib import Path
from tempfile import TemporaryDirectory

from src.generation import generate
from src.validation import validate


def report(directory: Path, seed: int) -> dict:
    result = validate(directory)
    return dict(seed=seed, **result, sha256={
        p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(directory.glob("*.csv"))
    })


def run(command: str, root: Path, seed: int) -> dict:
    dest = root / "raw" / f"seed-{seed}"
    if command == "build":
        return build(dest, root / "models" / f"seed-{seed}.duckdb")
    if command == "validate":
        return report(dest, seed)
    dest.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=dest.parent) as tmp:
        staged = Path(tmp) / "raw"
        staged.mkdir()
        for name, frame in generate(seed).items():
            frame.to_csv(staged / f"{name}.csv", index=False, lineterminator="\n")
        result = report(staged, seed)
        if dest.exists():
            if report(dest, seed) != result:
                raise ValueError(f"Existing files differ in {dest}. Choose another --data-dir.")
        else:
            staged.rename(dest)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["generate", "validate", "build"])
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--data-dir", type=Path, default=Path("data"))
    args = parser.parse_args()
    try:
        print(json.dumps(run(args.command, args.data_dir, args.seed), indent=2))
    except (OSError, ValueError, KeyError, TypeError, duckdb.Error) as exc:
        parser.exit(1, f"{args.command} failed: {exc}\n")
