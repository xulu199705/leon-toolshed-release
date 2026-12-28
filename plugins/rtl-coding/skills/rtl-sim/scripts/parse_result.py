"""Read-only Questa transcript analysis and closed-set regression summaries."""
import argparse
import hashlib
import stat
import json
import re
from collections import Counter
from itertools import groupby
from pathlib import Path

STAGES = ("preflight", "compile", "elaborate", "simulate")
PRIORITY = ("FAIL", "TIMEOUT", "BLOCKED", "INCONCLUSIVE", "PASS", "NOT_RUN")
ZERO_OK = re.compile(r"(?:errors?|fails?|failed|failures?|mismatch(?:es)?|pending|outstanding|unchecked|unmatched|dropped|fatals?)", re.I)


def validate_contract(contract):
    allowed = {"pass_marker", "required_markers", "counts", "idle", "negative"}
    if not isinstance(contract, dict) or contract.keys() - allowed:
        raise ValueError("invalid or unknown contract field")
    markers = contract.get("required_markers", [])
    if not isinstance(markers, list):
        raise ValueError("required_markers must be an array")
    tokens = [contract.get("pass_marker", "TEST_PASS"), *markers]
    if any(not isinstance(s, str) or not s.strip() or s.strip() != s or len(s.splitlines()) != 1
           for s in tokens) or len(tokens) != len(set(tokens)):
        raise ValueError("markers must be distinct nonempty single lines")
    counts = contract.get("counts", {})
    if not isinstance(counts, dict) or any(
        not re.fullmatch(r"[A-Za-z_]\w*", key) or type(value) is not int or value < 0
        for key, value in counts.items()
    ):
        raise ValueError("counts must map identifiers to nonnegative integers")
    idle = contract.get("idle", False)
    traffic = [value for key, value in counts.items() if not ZERO_OK.fullmatch(key)]
    if type(idle) is not bool or (idle and (len(markers) < 2 or 0 not in traffic)):
        raise ValueError("idle requires zero traffic count and separate window/check markers")
    if not idle and 0 in traffic:
        raise ValueError("zero traffic requires idle=true and window/check evidence")
    if "negative" in contract:
        neg = contract["negative"]
        if (not isinstance(neg, dict) or set(neg) != {"stage", "contains", "exit_code"}
                or neg["stage"] not in STAGES[1:] or type(neg["exit_code"]) is not int
                or not isinstance(neg["contains"], str) or not neg["contains"].strip()
                or len(neg["contains"].splitlines()) != 1 or markers or counts or idle or "pass_marker" in contract):
            raise ValueError("negative requires stage, literal diagnostic and exact exit_code only")


def aggregate(rows):
    """Rows supplied by the caller must already include every planned combination."""
    counts = dict.fromkeys(PRIORITY, 0)
    for row in rows:
        status = row.get("verdict")
        if status not in PRIORITY:
            raise ValueError(f"invalid verdict {status!r}")
        counts[status] += 1
    verdict = next((v for v in PRIORITY if counts[v]), "NOT_RUN")
    if verdict == "PASS" and counts["NOT_RUN"]:
        verdict = "INCONCLUSIVE"
    return {"verdict": verdict, "counts": counts}


def matrix(data):
    def identity(row):
        case, configuration, seed = (row[k] for k in ("case", "configuration", "seed"))
        if any(not isinstance(k, str) or not k.strip() for k in (case, configuration)) or type(seed) is not int:
            raise ValueError("expected case/configuration strings and integer seed")
        return case, configuration, seed

    if not isinstance(data, dict) or data.get("state", "finished") != "finished":
        raise ValueError("aggregate only finalized matrices")
    expected, results = data["expected"], data["results"]
    if not isinstance(expected, list) or not expected or not isinstance(results, list):
        raise ValueError("expected a nonempty plan and a results array")
    plan = {identity(row): {**row, "verdict": "NOT_RUN"} for row in expected}
    if len(plan) != len(expected):
        raise ValueError("duplicate planned combination")
    seen = set()
    for row in results:
        key = identity(row)
        if key not in plan or key in seen:
            raise ValueError("unexpected or duplicate combination (keep replays separate)")
        seen.add(key)
        plan[key]["verdict"] = row["verdict"]
    rows = list(plan.values())
    return {**aggregate(rows), "rows": rows}


# Strip one console prefix. Match output records, never search for success substrings.
ECHO = re.compile(r"^(?:#|//|--|/\*|\* |;|(?:VSIM|Questa|ModelSim).*?>|"
                  r"(?:echo|puts|do|source|if|run|quit|vsim|vlog|vopt|vcom|history|previous)\b|\$display)", re.I)
SEVERITY = re.compile(r"^(?:\*\*\s*)?(?:\(\w+-\d+\)\s*)?(?:Error|Fatal|Failure|FATAL_ERROR|TEST_FAIL(?:ED)?|FAIL(?:ED)?|\$fatal|\$error)\b(?!\s*=)", re.I)
ASSERTION = re.compile(r"\b(?:assert(?:ion)?\b.*?\b(?:failed|failure|violation)|scoreboard\b.*?\b(?:failed|mismatch)(?!\s*=))\b", re.I)
ENV = re.compile(
    r"(?:fail\w*|unable|cannot|could not|no valid|denied|missing|invalid|not available).*?licen[sc]e|"
    r"licen[sc]e.*?(?:fail|denied|unavailable|not available|not found|expired|checkout error|cannot connect)|"
    r"(?:failed to (?:access|open)|cannot (?:open|find)|could not find|unable to (?:open|find)|missing)"
    r".*?\b(?:file|library|libraries|modelsim\.ini)\b|"
    r"\b(?:library|file)\b.*?(?:not found|does not exist|not mapped)|"
    r"^(?=.*(?:unisim|secureip|xpm_|xilinx_vip|simprim|unimacro))(?=.*(?:not found|failed|missing|cannot find|unresolved))",
    re.I)
SUMMARY = re.compile(r"^(?:\*\*\s*)?(Errors|UVM_ERROR|UVM_FATAL|UVM_WARNING)\s*:\s*(\d+)(?=\s*$|,\s*Warnings:)", re.I)
TIME = re.compile(r"\bTime:\s*(\d+(?:\.\d+)?\s*(?:[fpnum]?s|ticks?))\b", re.I)
PAIR = re.compile(r"(?<![\w.])([a-zA-Z_]\w*)\s*=\s*([^\s,;)]*)")
WARNING = re.compile(r"^(?:\*\*\s*)?(?:Warning|UVM_WARNING)\b", re.I)


def _safe(message):
    message = re.sub(r"(?i)\b(?:\w*license\w*|token|password|secret|api_key)\s*[=:]\s*\S+", "[redacted]", message)
    return re.sub(r"\b\d+@[\w.-]+", "[redacted]", message)[:1000]


def _scan(event, contract):
    stage, code, timeout = event["stage"], event.get("exit_code"), event.get("timeout")
    status = event.get("status")
    if (stage not in STAGES or (code is not None and type(code) is not int)
            or timeout not in (None, "wall", "simulation")
            or status not in (None, "BLOCKED", "FAIL", "INCONCLUSIVE")):
        raise ValueError("invalid event")
    markers = [contract.get("pass_marker", "TEST_PASS"), *contract.get("required_markers", [])]
    hits, counts, warnings, diagnostics = Counter(), {}, 0, []
    summary_warnings = 0
    observations = {}
    line_no = None

    def add(verdict, message, kind, origin="unknown"):
        diagnostics.append({"stage": stage, "artifact": event["artifact"], "line": line_no,
                            "message": _safe(message), "class": origin, "kind": kind, "verdict": verdict})

    if status:
        add(status, event.get("message") or status, "status",
            "environment" if status == "BLOCKED" else "unknown")
    for line_no, raw in enumerate(event.get("text", "").splitlines(), event.get("line_offset", 0) + 1):
        line = re.sub(r"^#\s", "", raw.strip()).strip()
        if not line or ECHO.match(line):
            continue
        if (diagnostics and line.startswith("Time:") and (time := TIME.search(line))
                and diagnostics[-1]["line"] in (line_no - 1, line_no - 2)):
            diagnostics[-1].setdefault("time", time[1])
        if warn := re.search(r"(?:^|,\s*)Warnings:\s*(\d+)\s*$", line, re.I):
            summary_warnings = max(summary_warnings, int(warn[1]))
        if match := SUMMARY.match(line):
            if match[1].upper() == "UVM_WARNING":
                summary_warnings = max(summary_warnings, int(match[2]))
            elif int(match[2]):
                add("FAIL", raw, "summary")
                diagnostics[-1].update(reported=int(match[2]), source=match[1].upper())
            continue
        if re.search(r"(?i)\(vish-4014\).*No objects found", line):
            add("BLOCKED", raw, "dependency", "environment")
            continue
        if WARNING.match(line):
            warnings += 1
            continue
        if re.match(r"^UVM_(?:ERROR|FATAL)\b", line, re.I):
            add("FAIL", raw, "diagnostic")
        elif ENV.search(line):
            add("BLOCKED", raw, "dependency", "environment")
        elif SEVERITY.match(line) or ASSERTION.search(line):
            add("FAIL", raw, "diagnostic", "build" if stage in ("compile", "elaborate") else "unknown")
        elif stage == "simulate":
            if line in markers:
                hits[line] += 1
            # Positive counts must be actual result records, never arbitrary prose.
            if not re.match(r"^(?:(?:RESULT|SCOREBOARD|SUMMARY)\b|[a-zA-Z_]\w*\s*=)", line, re.I):
                continue
            for key, value in PAIR.findall(line):
                if key in contract.get("counts", {}) or ZERO_OK.fullmatch(key):
                    if not re.fullmatch(r"-?[0-9]{1,100}", value):
                        counts.pop(key, None)
                        add("INCONCLUSIVE", f"unknown count {key}: {_safe(raw)}", "counter")
                        continue
                    if key in counts and counts[key] != int(value):
                        add("INCONCLUSIVE", f"conflicting counts for {key}", "counter")
                    counts[key] = int(value)
                    observations[key] = {"stage": "check", "line": line_no, "artifact": event["artifact"],
                                         "message": _safe(raw), "class": "unknown", "kind": "counter"}
                    if ZERO_OK.fullmatch(key) and int(value):
                        add("FAIL", raw, "counter")
        if diagnostics and diagnostics[-1]["line"] == line_no and (time := TIME.search(line)):
            diagnostics[-1]["time"] = time[1]
    line_no = None
    # A secondary nonzero exit, wrapper error or summary must not obscure a missing dependency.
    if any(d["verdict"] == "BLOCKED" for d in diagnostics):
        for d in diagnostics:
            wrapper = re.search(r"error loading design|vopt(?: command)? failed|optimization failed|"
                                r"vopt(?: process)? (?:returned|exited) with", d["message"], re.I)
            if d.get("source") == "ERRORS" or (wrapper and d["kind"] == "diagnostic"):
                d["verdict"] = "BLOCKED"
                d["kind"] = "secondary"
    if timeout:
        add("TIMEOUT", timeout + " timeout", "timeout")
    elif code is None and not status:
        add("INCONCLUSIVE", "missing exit code", "exit")
    elif code and not any(d["verdict"] in ("FAIL", "BLOCKED") for d in diagnostics):
        add("FAIL", f"unexpected exit code {code}", "exit")
    if stage != "preflight" and not event.get("text", "").strip() and not diagnostics:
        add("INCONCLUSIVE", "empty transcript", "empty")
    if event.get("opaque"):
        add("INCONCLUSIVE", "launcher does not confirm this stage", "opaque")
    verdict = aggregate(diagnostics)["verdict"] if diagnostics else "PASS"
    return verdict, diagnostics, hits, counts, max(warnings, summary_warnings), observations


def evaluate(events, contract, target="simulate"):
    validate_contract(contract)
    if target not in STAGES:
        raise ValueError("invalid target")
    if target != "simulate" and contract and "negative" not in contract:
        raise ValueError("functional checks require simulation")
    stages = dict.fromkeys((*STAGES, "check"), "NOT_RUN")
    diagnostics, gaps, records = [], [], []
    hits, counts, warnings = Counter(), {}, 0
    observations = {}
    previous = -1
    for event in events:
        stage = event["stage"]
        index = STAGES.index(stage)
        if index < previous or index > STAGES.index(target) or (index == previous and stage == "simulate"):
            raise ValueError("expected ordered stages up to target, at most one simulation")
        previous = index
        verdict, issues, found, observed, warned, observations = _scan(event, contract)
        records.append({"stage": stage, "verdict": verdict, "artifact": event["artifact"],
                        "exit_code": event.get("exit_code"), "timeout": event.get("timeout")})
        if stage == "simulate":
            simulation_start = len(diagnostics)
        diagnostics.extend(issues)
        hits.update(found)
        counts.update(observed)
        warnings += warned
        stages[stage] = aggregate([r for r in records if r["stage"] == stage])["verdict"]

    for stage in STAGES[1:previous]:
        if stages[stage] == "NOT_RUN":
            stages[stage] = "INCONCLUSIVE"
            gaps.append(f"no separate {stage} evidence")
    terminal = contract.get("pass_marker", "TEST_PASS")
    overall = aggregate(records)["verdict"]
    check = "NOT_RUN"
    if stages[target] == "NOT_RUN" and overall == "PASS":
        overall = "INCONCLUSIVE"
        gaps.append(f"no {target} evidence")
    if neg := contract.get("negative"):
        stage = neg["stage"]
        if STAGES.index(stage) > STAGES.index(target):
            raise ValueError("negative stage is beyond requested target")
        errors = [d for d in diagnostics if d["kind"] != "summary"]
        matched = (len(errors) == 1 and errors[0]["kind"] == "diagnostic"
                   and errors[0]["stage"] == stage and neg["contains"] in errors[0]["message"]
                   and records[-1]["stage"] == stage and records[-1]["exit_code"] == neg["exit_code"]
                   and records[-1]["verdict"] == "FAIL" and not hits[terminal]
                   and all(r["verdict"] == "PASS" for r in records[:-1])
                   and all(d["reported"] == 1 and (d["source"] == "ERRORS" or
                           errors[0]["message"].lstrip("# ").upper().startswith(d["source"] + " "))
                           for d in diagnostics if d["kind"] == "summary"))
        if matched:
            check = overall = "PASS"
        elif overall == "PASS":
            check = overall = "FAIL"
            gaps.append("expected rejection absent")
        else:
            check = overall if stages[stage] != "NOT_RUN" else "NOT_RUN"
            gaps.append("negative expectation not satisfied")
    elif stages["simulate"] != "NOT_RUN":
        check = stages["simulate"]
        for token in [terminal, *contract.get("required_markers", [])]:
            if hits[token] != 1:
                gaps.append(f"{token}: expected once, observed {hits[token]}")
                if check == "PASS":
                    check = "INCONCLUSIVE"
        for key, expected in contract.get("counts", {}).items():
            if key not in counts:
                gaps.append("missing count " + key)
                if check == "PASS":
                    check = "INCONCLUSIVE"
            elif counts[key] != expected:
                gaps.append(f"{key}: expected {expected}, observed {counts[key]}")
                if check in ("PASS", "INCONCLUSIVE", "FAIL") or (check == "TIMEOUT" and hits[terminal]):
                    check = "FAIL"
                    diagnostics.append({**observations[key], "verdict": "FAIL", "count": key,
                                        "expected": expected, "observed": counts[key]})
        if overall == "PASS" or check == "FAIL":
            overall = check
    if check == "PASS" and overall != "PASS":
        check = "INCONCLUSIVE"
        gaps.append("unverified or failed prior stage prevents functional sign-off")
    stages["check"] = check
    if check == "FAIL" and not any(d["verdict"] == "FAIL" for d in diagnostics):
        diagnostics.append({"stage": "check", "class": "unknown", "artifact": records[-1]["artifact"],
                            "line": None, "message": "; ".join(gaps), "verdict": "FAIL", "kind": "check"})
    # Contract mismatches are added after scanning. Restore their position in
    # the single simulation event, without reordering earlier tool invocations.
    if previous == STAGES.index("simulate"):
        diagnostics[simulation_start:] = sorted(
            diagnostics[simulation_start:], key=lambda d: d["line"] or float("inf"))
    first = next((d for d in diagnostics if d["kind"] != "secondary"
                  and d["verdict"] == ("FAIL" if overall == "PASS" else overall)),
                 diagnostics[0] if diagnostics else None)
    return {"verdict": overall, "functional_verdict": check if stages["simulate"] != "NOT_RUN" else "NOT_RUN",
            "stages": stages, "events": records, "first_failure": first, "diagnostics": diagnostics,
            "gaps": gaps, "counts": counts, "pass_marker_seen": bool(hits[terminal]),
            "markers": dict(hits), "warnings": warnings}


def _unique(pairs):
    data = dict(pairs)
    if len(data) != len(pairs):
        raise ValueError("duplicate JSON key")
    return data


def _read_capture(root, name):
    """Accept only native capture paths. Reject links, mount redirects and non-files."""
    if name not in ("manifest.json", "transcript.log") and not re.fullmatch(
            r"logs/[a-zA-Z0-9_-][a-zA-Z0-9_. -]*\.log", name):
        raise ValueError("unexpected capture path")
    path = root
    for segment in name.split("/"):
        path /= segment
        info = path.lstat()
        if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
            raise ValueError("linked capture path")
    if not stat.S_ISREG(info.st_mode) or not path.resolve().is_relative_to(root):
        raise ValueError("invalid capture file")
    return path.read_bytes()


def _captured_events(root, manifest):
    commands = manifest["commands"]
    events = manifest["events"]
    if not isinstance(commands, list) or not isinstance(events, list) or not events:
        raise KeyError("missing event or command records")
    seen = set()
    for name, items in groupby(events, lambda e: e["artifact"]):
        group = list(items)
        if name == "manifest.json":
            for issue in group:
                if not issue.get("status"):
                    raise ValueError("manifest events require a problem status")
                yield dict(issue, text="")
            continue
        if name.casefold() in seen or len(seen) >= len(commands):
            raise ValueError("unbound or repeated log")
        command = commands[len(seen)]
        seen.add(name.casefold())
        if command["artifact"] != name or command.get("stage", group[0]["stage"]) != group[0]["stage"]:
            raise ValueError("command and event disagree")
        if (len(group) > 1 and [e["stage"] for e in group] != ["elaborate", "simulate"]):
            raise ValueError("only combined load and simulation may share a log")
        for key in ("exit_code", "timeout", "status"):
            if key in command and command[key] != group[-1].get(key):
                raise ValueError(f"{name}: inconsistent {key}")
        digest = command.get("sha256")
        if not isinstance(digest, str) or not re.fullmatch(r"[0-9a-fA-F]{64}", digest):
            raise KeyError(f"{name}: missing or incomplete SHA-256")
        data = _read_capture(root, name)
        if hashlib.sha256(data).hexdigest() != digest.lower():
            raise ValueError(f"{name}: SHA-256 mismatch")
        lines = data.decode("utf-8-sig").splitlines()
        cursor = 0
        for e in group:
            start = e.get("line_offset", 0)
            count = e.get("line_count", len(lines) - cursor)
            if (type(start) is not int or type(count) is not int or count < 0
                    or start != cursor or start + count > len(lines)):
                raise ValueError(f"{name}: inconsistent line range")
            cursor += count
            yield dict(e, text="\n".join(lines[start:cursor]))
        if cursor != len(lines):
            raise ValueError(f"{name}: uncovered lines")
    if len(seen) != len(commands):
        raise KeyError("missing event for captured command")


def check_seed(meta, result):
    """An identified seed is necessary for a requested seeded simulation."""
    plan = meta["plan"]
    if result["stages"]["simulate"] == "NOT_RUN":
        return
    if meta.get("actual_seed") is None:
        result["gaps"].append("Effective seed unverified")
        uncertain = meta.get("require_seed", False) or "replay_seed" in meta
    else:
        expected = plan.get("seed") if meta.get("require_seed") else meta.get("replay_seed")
        uncertain = expected is not None and meta["actual_seed"] != expected
        if uncertain:
            result["gaps"].append("Actual seed differs from the requested or replay seed")
    if uncertain and result["verdict"] == "PASS":
        result.update(verdict="INCONCLUSIVE", functional_verdict="INCONCLUSIVE")


def verify(directory):
    """Rejudge only the recorded evidence. No commands, project or result file are consumed."""
    try:
        root = Path(directory).resolve(strict=True)
        meta = json.loads(_read_capture(root, "manifest.json"), object_pairs_hook=_unique)
        if meta["schema"] != "rtl-sim/1" or meta["run_id"] != root.name or meta.get("backend", "questa") != "questa":
            raise ValueError("run identity or schema mismatch")
        if meta.get("state") != "finished":
            raise KeyError("no finished manifest")
        plan = meta["plan"]
        events = list(_captured_events(root, meta))
        result = evaluate(events, plan["contract"], plan["target"])
        result.update(run_id=root.name, mode="verify", recorded_verdict=meta.get("verdict"))
        check_seed(meta, result)
        return result
    except (KeyError, OSError) as exc:
        status, message = "INCONCLUSIVE", str(exc)
    except (ValueError, TypeError, AttributeError, RuntimeError) as exc:
        status, message = "BLOCKED", str(exc)
    return {"mode": "verify", "verdict": status, "functional_verdict": "INCONCLUSIVE", "gaps": [_safe(message)]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    analyze = commands.add_parser("analyze", help="analyze one historical run")
    analyze.add_argument("--log", nargs=3, action="append", required=True, metavar=("STAGE", "FILE", "EXIT"),
                         help="ordered stage transcript, use ? for unknown exit")
    analyze.add_argument("--timeout", choices=["simulation", "wall"], help="applies to the last stage")
    analyze.add_argument("--target", choices=STAGES[1:], default="simulate")
    analyze.add_argument("--contract", type=Path)
    commands.add_parser("aggregate", help="compare results with expected combinations").add_argument("matrix", type=Path)
    commands.add_parser("verify", help="rejudge a finished run from hash-checked logs").add_argument("directory", type=Path)
    args = parser.parse_args()
    try:
        if args.command == "verify":
            result = verify(args.directory)
        elif args.command == "aggregate":
            result = matrix(json.loads(args.matrix.read_text(encoding="utf-8-sig"), object_pairs_hook=_unique))
        else:
            contract = json.loads(args.contract.read_text(encoding="utf-8-sig"), object_pairs_hook=_unique) if args.contract else {}
            events = [{"stage": stage, "artifact": path, "text": Path(path).read_text(encoding="utf-8-sig"),
                       "exit_code": None if code == "?" else int(code)} for stage, path, code in args.log]
            events[-1]["timeout"] = args.timeout
            result = evaluate(events, contract, args.target)
    except (KeyError, TypeError, ValueError, OSError) as exc:
        print(json.dumps({"verdict": "BLOCKED", "functional_verdict": "NOT_RUN", "error": str(exc)}))
        return 2
    print(json.dumps(result, indent=2))
    return int(result["verdict"] != "PASS")


if __name__ == "__main__":
    raise SystemExit(main())
