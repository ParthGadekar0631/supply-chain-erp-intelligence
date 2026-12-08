"""Build and check immutable synthetic source CSVs."""
import argparse
import hashlib
import json
from datetime import date

import duckdb
from src.models import build
from src.scenario import export_scenario
from pathlib import Path
from tempfile import TemporaryDirectory

from src.generation import generate
from src.validation import validate


def report(directory: Path, seed: int) -> dict:
    result = validate(directory)
    return dict(seed=seed, **result, sha256={
        p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(directory.glob("*.csv"))
    })


def run(command: str, root: Path, seed: int, *, as_of: date = date(2025, 12, 31),
        safety_stock: int = 20, lead_multiplier: float = 1.0, output: Path | None = None) -> dict:
    dest = root / "raw" / f"seed-{seed}"
    if command == "all":
        quality = run("generate", root, seed)
        model = run("build", root, seed)
        scenario = run("scenario", root, seed, as_of=as_of, safety_stock=safety_stock,
                       lead_multiplier=lead_multiplier, output=output)
        return {"validation": quality, "model": model, "scenario": scenario}
    if command == "scenario":
        target = output or root / "exports" / f"seed-{seed}-scenario.csv"
        return export_scenario(root / "models" / f"seed-{seed}.duckdb", target,
                               as_of, safety_stock, lead_multiplier)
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
    commands = parser.add_subparsers(dest="command", required=True)
    for command in ("all", "generate", "validate", "build", "scenario"):
        sub = commands.add_parser(command)
        sub.add_argument("--seed", type=int, default=42)
        sub.add_argument("--data-dir", type=Path, default=Path("data"))
        if command in ("all", "scenario"):
            sub.add_argument("--as-of", type=date.fromisoformat, default=date(2025, 12, 31))
            sub.add_argument("--safety-stock", type=int, default=20)
            sub.add_argument("--lead-multiplier", type=float, default=1.0)
            sub.add_argument("--output", type=Path)
    options = vars(parser.parse_args())
    command = options.pop("command")
    root = options.pop("data_dir")
    try:
        print(json.dumps(run(command, root, **options), indent=2))
    except (OSError, ValueError, KeyError, TypeError, duckdb.Error) as exc:
        parser.exit(1, f"{command} failed: {exc}\n")
