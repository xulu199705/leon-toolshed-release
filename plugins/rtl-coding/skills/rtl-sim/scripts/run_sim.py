"""Run an explicitly reviewed Questa plan. Never execute commands from a manifest."""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import re
import subprocess
import sys
from uuid import uuid4

sys.dont_write_bytecode = True

from backends.questa import Questa, STAGES, validate
from evidence import Capture, clean, digest, inside, now, revision, save, snapshot
from parse_result import evaluate, aggregate, check_seed, validate_contract

DEFAULTS = {"target": "simulate", "root": ".", "cwd": ".", "configuration": "default",
            "seed": 1, "wall_seconds": 120, "contract": {}}
KEYS = set(DEFAULTS) | {"case", "inputs", "dependencies", "compile", "tops", "libraries",
                       "steps", "watchdog", "options", "plusargs", "duration", "waves"}
IDENTITY = ("case", "configuration", "seed")
SCHEMA = "rtl-sim/1"


def read(path):
    def unique(pairs):
        data = dict(pairs)
        if len(pairs) != len(data):
            raise ValueError("Duplicate JSON key")
        return data
    data = json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique)
    if not isinstance(data, dict):
        raise ValueError(f"Expected an object in {path}")
    return data


def normalize(user, base):
    extra = set(user) - KEYS
    if extra:
        raise ValueError(f"Unknown fields: {sorted(extra)}")
    p = {**DEFAULTS, **user}
    if any(not isinstance(p.get(k), str) or not p[k].strip()
           for k in ("case", "configuration", "root", "cwd")):
        raise ValueError("Declare case and use nonempty string labels and paths")
    if type(p["seed"]) is not int or not 1 <= p["seed"] <= 2147483647:
        raise ValueError("Use a fixed positive seed up to 2147483647")
    wall = p["wall_seconds"]
    if type(wall) not in (int, float) or not math.isfinite(wall) or wall <= 0:
        raise ValueError("wall_seconds must be positive and finite")
    validate(p)
    p["require_seed"] = ("seed" in user or "steps" not in p or
                         any("{seed}" in arg for step in p.get("steps", []) for arg in step["argv"]))
    validate_contract(p["contract"])
    neg = p["contract"].get("negative")
    if neg and STAGES.index(neg["stage"]) > STAGES.index(p["target"]):
        raise ValueError("Negative stage outside requested run")
    if p["target"] != "simulate" and p["contract"] and not neg:
        raise ValueError("Functional checks require simulation")
    if "steps" in p and p["target"] == "simulate":
        if not isinstance(p["watchdog"], str) or not p["watchdog"].strip():
            raise ValueError("Describe the project watchdog")
    root = (base / p["root"]).resolve()
    p["root"] = str(root)
    p["libraries"] = {name: str((root / value).resolve()) for name, value in p.get("libraries", {}).items()}
    p["dependencies"] = [str((root / value).resolve()) for value in p.get("dependencies", [])]
    raw = json.dumps(p, ensure_ascii=False)
    if clean(raw) != raw or re.search(
        r'(?i)(?:--?|")\b(password|passwd|secret|api[_-]?key|token|authorization)\b', raw
    ):
        raise ValueError("Keep credentials out of the plan and command line")
    return p


def identity(p):
    return {k: p[k] for k in IDENTITY}


def compare_inputs(meta, parent):
    different = []
    for key in ("plan", "tool", "libraries", "library_order", "dependencies", "inputs", "runner"):
        a, b = meta.get(key), parent.get(key)
        if a == b:
            continue
        if isinstance(a, dict) and isinstance(b, dict):
            different.extend(f"{key}.{field}" for field in sorted(set(a) | set(b))
                             if a.get(field) != b.get(field))
        else:
            different.append(key)
    return different


def run_one(p, args, out, parent=None):
    run_id = uuid4().hex
    folder = out / run_id
    folder.mkdir(parents=True, exist_ok=False)
    root = Path(p["root"])
    runner = Path(__file__).resolve().parent
    meta = dict(schema=SCHEMA, run_id=run_id, backend="questa", state="planned", mode=args.mode,
                started_at=now(), plan=p, commands=[], actual_seed=None, libraries={},
                library_order=list(p["libraries"]),
                require_seed=p["require_seed"] or args.mode == "regression",
                artifacts=["manifest.json", "result.json", "logs/"],
                runner={n: digest(runner / n) for n in ("run_sim.py", "backends/questa.py",
                                                         "parse_result.py", "evidence.py")})
    if p["target"] == "simulate":
        meta["artifacts"].append("transcript.log")
    if parent:
        meta["parent_run_id"] = parent["run_id"]
    run = Capture(folder, meta)
    backend = Questa(run, args.bin)
    try:
        if not root.is_dir():
            raise FileNotFoundError(f"Missing project root: {root}")
        meta["source_revision"] = revision(root)
        tree = folder / "project"
        meta["inputs"] = snapshot(root, p["inputs"], tree, out)
        meta["dependencies"] = {f: digest(Path(f)) for f in p["dependencies"]}
        run.cwd = inside(tree, p["cwd"])
        run.cwd.mkdir(exist_ok=True, parents=True)
        if backend.probe():
            differences = compare_inputs(meta, parent) if parent else []
            if parent:
                meta["differences"] = differences
                active = parent.get("actual_seed")
                if active is not None and not p["require_seed"] and not differences:
                    meta["replay_seed"] = active
                if active is not None and p["require_seed"] and p["seed"] != active:
                    differences.append("actual_seed")
                if p["target"] == "simulate" and active is None and "steps" in p:
                    differences.append("prior effective seed unverified")
                meta["comparison"] = bool(differences)
            if differences and not args.compare:
                run.problem("Replay inputs differ: " + ", ".join(differences[:10]))
            else:
                run.save()
                backend.execute()
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        stage = meta["commands"][-1]["stage"] if meta["commands"] else "preflight"
        if run.events and run.events[-1]["stage"] == "simulate":
            run.events[-1].update(status="INCONCLUSIVE", message=clean(str(exc)))
        else:
            run.problem(str(exc), stage=stage)
    except KeyboardInterrupt:
        meta.update(state="interrupted", ended_at=now())
        run.save()
        raise

    meta["events"] = [
        {**{key: event[key] for key in ("stage", "artifact", "exit_code", "timeout", "status",
                                        "message", "line_offset") if key in event},
         "line_count": len(event.get("text", "").splitlines())}
        for event in run.events
    ]
    verdict = evaluate(run.events, p["contract"], p["target"])
    check_seed(meta, verdict)
    if parent:
        verdict.update(parent_run_id=parent["run_id"], differences=meta.get("differences", []),
                       comparison=meta.get("comparison"))
    if meta.get("source_revision") is None:
        verdict["gaps"].append("Git revision unavailable. Compare declared file hashes.")
    result = dict(schema=SCHEMA, run_id=run_id, backend="questa", **identity(p),
                  target=p["target"], actual_seed=meta["actual_seed"], directory=str(folder), **verdict)
    meta["artifacts"] = [path for path in meta["artifacts"]
                         if path == "result.json" or (folder / path).exists()]
    wave = folder / "waves/selected.wlf"
    if wave.is_file() and wave.stat().st_size:
        meta["artifacts"].append("waves/selected.wlf")
        result["waveform"] = str(wave)
    elif p.get("waves"):
        result["gaps"].append("Requested waveform is missing or empty")
    meta.update(state="finished", ended_at=now(), verdict=result["verdict"])
    run.save()
    save(folder / "result.json", result)
    return result


def regression(user, base, args):
    cases = user.pop("matrix", None)
    if not isinstance(cases, list) or not cases or any(not isinstance(c, dict) for c in cases):
        raise ValueError("Supply a nonempty matrix of override objects")
    plans = [normalize({**user, **c}, base) for c in cases]
    keys = [identity(p) for p in plans]
    if len({tuple(k.values()) for k in keys}) != len(keys):
        raise ValueError("Duplicate case, configuration, seed")
    if any(p["target"] != plans[0]["target"] for p in plans):
        raise ValueError("All members must use the same target")
    folder = args.out / ("regression-" + uuid4().hex)
    folder.mkdir(parents=True)
    rows = [dict(**k, verdict="NOT_RUN", functional_verdict="NOT_RUN") for k in keys]
    matrix = dict(schema=SCHEMA, state="running", expected=keys, results=rows,
                  directory=str(folder), stop_on_failure=args.stop_on_failure)
    save(folder / "matrix.json", matrix)
    for row, p in zip(rows, plans):
        result = run_one(p, args, folder)
        for field in ("verdict", "functional_verdict", "run_id", "directory", "actual_seed"):
            row[field] = result[field]
        save(folder / "matrix.json", matrix)
        if args.stop_on_failure and row["verdict"] != "PASS":
            break
    matrix.update(state="finished", **aggregate(rows))
    matrix["functional_verdict"] = aggregate(
        [{"verdict": r["functional_verdict"]} for r in rows])["verdict"]
    save(folder / "matrix.json", matrix)
    return matrix


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("run", "replay", "regression"))
    parser.add_argument("plan", type=Path, help="reviewed JSON input plan")
    parser.add_argument("--out", type=Path, required=True, help="new run directories go here")
    parser.add_argument("--bin", type=Path, help="Questa executable directory (default PATH)")
    parser.add_argument("--manifest", type=Path, help="prior manifest.json for replay")
    parser.add_argument("--compare", action="store_true", help="allow changed inputs as a comparison")
    parser.add_argument("--stop-on-failure", action="store_true", help="stop the regression early")
    args = parser.parse_args()
    if (args.mode == "replay") != bool(args.manifest) or (args.compare and not args.manifest):
        parser.error("Only replay accepts and requires --manifest, with optional --compare")
    if args.stop_on_failure and args.mode != "regression":
        parser.error("--stop-on-failure requires regression")
    try:
        args.out = args.out.resolve()
        if args.bin:
            args.bin = args.bin.resolve()
        user = read(args.plan)
        base = args.plan.resolve().parent
        if args.mode == "regression":
            result = regression(user, base, args)
        else:
            parent = read(args.manifest) if args.manifest else None
            if parent is not None and (parent.get("schema") != SCHEMA or
                                       parent.get("backend") != "questa" or
                                       not isinstance(parent.get("run_id"), str)):
                raise ValueError("Invalid replay manifest")
            result = run_one(normalize(user, base), args, args.out, parent)
    except (ValueError, OSError, TypeError, OverflowError) as exc:
        result = {"verdict": "BLOCKED", "functional_verdict": "NOT_RUN", "error": clean(str(exc))}
    print(json.dumps(result, ensure_ascii=True))
    return int(result["verdict"] != "PASS")


if __name__ == "__main__":
    raise SystemExit(main())
