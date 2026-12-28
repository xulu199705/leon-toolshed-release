"""Questa-native commands and reviewed project launchers."""
from __future__ import annotations

import os
from pathlib import Path
import re
import shutil
import shlex

from evidence import digest
from parse_result import evaluate

STAGES = ("compile", "elaborate", "simulate")
PRODUCT = re.compile(r"\bQuesta(?:Sim|[ +_-]|$)", re.I)
BAD_PRODUCT = re.compile(r"^\s*#?\s*(?://\s*)?ModelSim\b", re.I | re.M)
UNITS = re.compile(r"([1-9][0-9]*)\s*(fs|ps|ns|us|ms|sec)")
LOADED = re.compile(r"(?m)^(?:# )?RTL_SIM_LOADED\s*$")
LIMIT = re.compile(r"(?m)^(?:# )?RTL_SIM_LIMIT\s*$")


def words(values, key):
    if not isinstance(values, list) or any(
        not isinstance(x, str) or not x or any(c in x for c in "\0\n\r") for x in values
    ):
        raise ValueError(f"{key} must be an array of nonempty argument strings")
    return values


def validate(plan):
    target = plan["target"]
    if target not in STAGES:
        raise ValueError("Unknown target")
    if not words(plan.get("inputs"), "inputs"):
        raise ValueError("Declare source files and dependencies in inputs")
    words(plan.get("dependencies", []), "dependencies")
    if not isinstance(plan.get("libraries", {}), dict):
        raise ValueError("libraries must map logical names to precompiled directories")
    for name, folder in plan.get("libraries", {}).items():
        if not re.fullmatch(r"[a-zA-Z_]\w*", name) or name.lower() == "work" or not isinstance(folder, str):
            raise ValueError(f"Invalid external library {name}")
    if "steps" in plan:
        if any(k in plan for k in ("compile", "tops", "options", "plusargs", "waves", "duration")):
            raise ValueError("Project steps own their compile, load, run and waveform options")
        if not isinstance(plan["steps"], list) or not plan["steps"]:
            raise ValueError("Provide an ordered steps list")
        seen = []
        for step in plan["steps"]:
            if not isinstance(step, dict) or set(step) != {"stage", "argv"}:
                raise ValueError("Each step needs stage and argv")
            if not words(step["argv"], "argv") or step["stage"] not in STAGES:
                raise ValueError("Invalid project step")
            seen.append(step["stage"])
        if seen != sorted(seen, key=STAGES.index) or seen[-1] != target or seen.count("simulate") > 1:
            raise ValueError("Order project steps through target, with at most one simulation")
        if target == "simulate" and not str(plan.get("watchdog", "")).strip():
            raise ValueError("Document the reviewed simulation bound in watchdog")
        return

    if "watchdog" in plan:
        raise ValueError("Use duration for native plans")
    if not isinstance(plan.get("compile"), list) or not plan["compile"]:
        raise ValueError("Supply one or more ordered vlog argument lists")
    for args in plan["compile"]:
        if not words(args, "compile"):
            raise ValueError("Empty vlog call")
    if target == "compile":
        return
    tops = words(plan.get("tops"), "tops")
    if not tops or any(t.startswith(("-", "+")) for t in tops):
        raise ValueError("Supply the actual testbench top(s)")
    owned = {"-do", "-gui", "-c", "-wlf", "-modelsimini", "-onfinish", "-sv_seed", "-l"}
    if any(a.lower().split("=")[0] in owned and a != "-L"
           for a in words(plan.get("options", []), "options")):
        raise ValueError("Runner-owned vsim option")
    if any(not a.startswith("+") for a in words(plan.get("plusargs", []), "plusargs")):
        raise ValueError("Each plusarg must start with +")
    if target == "simulate" and not UNITS.fullmatch(str(plan.get("duration", ""))):
        raise ValueError("Supply a positive finite duration such as '100 us'")
    for path in words(plan.get("waves", []), "waves"):
        if not re.fullmatch(r"[/A-Za-z0-9_$.*:\[\]-]+", path) or path.startswith("-"):
            raise ValueError("Use simple signal paths for waves")


def check_filelists(cwd, project, groups):
    """Check common vlog filelists before delegating their original tokens to Questa."""
    checked = set()

    def local(base, raw):
        path = (base / raw).resolve()
        if not path.is_relative_to(project):
            raise ValueError(f"External native input {raw}: include it in the copy or use reviewed steps")
        if not path.exists():
            raise FileNotFoundError(f"Input missing in isolated copy: {raw}")
        return path

    def inspect(args, base, chain):
        if len(chain) > 64:
            raise ValueError("Excessive filelist nesting")
        tokens = iter(args)
        for word in tokens:
            lower = word.lower().split("=", 1)[0]
            if lower in ("-work", "-modelsimini", "-l", "-logfile") and word != "-L":
                if lower == "-work" and word == "-work" and next(tokens, "") == "work":
                    continue
                raise ValueError(f"Output or mapping override in native arguments: {word}")
            if word in ("-f", "-F"):
                filename = next(tokens, "")
                if not filename:
                    raise ValueError("Missing filelist name")
                path = local(base, filename)
                if path in chain:
                    raise ValueError(f"Cyclic filelist: {filename}")
                directory = path.parent if word == "-F" else base
                if (path, directory) not in checked:
                    checked.add((path, directory))
                    text = re.sub(r"(?m)(?:^|\s)//.*$", " ", path.read_text("utf-8-sig"))
                    lexer = shlex.shlex(text, posix=True)
                    lexer.whitespace_split = True
                    lexer.escape = ""
                    inspect(list(lexer), directory, chain + [path])
            elif word.startswith("+incdir+"):
                for d in word[8:].split("+"):
                    if d:
                        local(base, d)
            elif word.lower().endswith((".v", ".sv", ".vp", ".vh", ".svh")):
                local(base, word)

    for group in groups:
        inspect(group, cwd, [])


def good(event):
    stage = event["stage"]
    return (event["exit_code"] == 0 and not event["timeout"] and not event.get("status")
            and evaluate([event], {}, stage)["stages"][stage] == "PASS")


class Questa:
    def __init__(self, capture, bin_dir):
        self.run = capture
        self.plan = capture.meta["plan"]
        self.bin_dir = bin_dir
        self.tools = {}

    def locate(self, name):
        if name in self.tools:
            return self.tools[name]
        path = shutil.which(name, path=str(self.bin_dir) if self.bin_dir else None)
        if not path:
            raise FileNotFoundError(f"Questa executable unavailable: {name}")
        path = str(Path(path).absolute())
        self.tools[name] = path
        return path

    def probe(self):
        p, run = self.plan, self.run
        native = "steps" not in p
        tool = "vlog" if native and p["target"] == "compile" else "vsim"
        executable = self.locate(tool)
        self.bin_dir = Path(executable).parent
        run.env["PATH"] = str(self.bin_dir) + os.pathsep + run.env.get("PATH", "")
        if native:
            check_filelists(run.cwd, run.folder / "project", p["compile"])
            for name in ("vlib", "vlog"):
                self.locate(name)
        if p.get("libraries") or (native and (run.cwd / "modelsim.ini").is_file()):
            self.locate("vmap")
        event = run.invoke("preflight", [executable, "-version"])
        version = event["text"].strip()
        run.meta["tool"] = {"version": version[:500], "executables": self.tools.copy()}
        if not good(event):
            return False
        if not PRODUCT.search(version) or BAD_PRODUCT.search(version):
            event.update(status="BLOCKED", message="Expected Questa, found " + version[:150])
            return False
        for name, location in p.get("libraries", {}).items():
            lib = Path(location).resolve()
            if not lib.is_dir() or not (lib / "_info").is_file():
                raise FileNotFoundError(f"Missing precompiled Questa library {name}: {lib}")
            run.meta["libraries"][name] = {"path": str(lib), "info_sha256": digest(lib / "_info")}
        return True

    def execute(self):
        p, run = self.plan, self.run
        ini = run.cwd / "modelsim.ini"
        if p.get("libraries"):
            if not ini.exists() and not good(run.invoke("preflight", [self.tools["vmap"], "-c"])):
                return
            for name, item in run.meta["libraries"].items():
                if not good(run.invoke("preflight", [self.tools["vmap"], name, item["path"]])):
                    return
        if "steps" in p:
            if ini.exists():
                run.meta["ini_sha256"] = digest(ini)
            self.project()
            return
        if not good(run.invoke("preflight", [self.tools["vlib"], "work"])):
            return
        if ini.exists() and not good(run.invoke("preflight", [self.locate("vmap"), "work", "work"])):
            return
        if ini.exists():
            run.meta["ini_sha256"] = digest(ini)
        for args in p["compile"]:
            if not good(run.invoke("compile", [self.tools["vlog"], *args])):
                return
        if p["target"] != "compile":
            self.load()

    def load(self):
        p, run = self.plan, self.run
        simulate = p["target"] == "simulate"
        lines = ["onerror {quit -f -code 3}", "onbreak {quit -f -code 4}", "echo RTL_SIM_LOADED"]
        args = [self.tools["vsim"], "-c", "-onfinish", "exit", "-sv_seed", str(p["seed"])]
        for name in run.meta["libraries"]:
            args.extend(["-L", name])
        if simulate:
            if p.get("waves"):
                (run.folder / "waves").mkdir()
                args.extend(["-wlf", str(run.folder / "waves" / "selected.wlf")])
                lines.extend("log {" + path + "}" for path in p["waves"])
            value, unit = UNITS.fullmatch(p["duration"]).groups()
            lines += [f"run {value} {unit}", "echo RTL_SIM_LIMIT", "quit -f -code 5"]
        else:
            lines.append("quit -f -code 0")
        script = run.folder / "control.do"
        script.write_text("\n".join(lines) + "\n", encoding="ascii")
        path = os.path.relpath(script, run.cwd).replace("\\", "/")
        args.extend([*p.get("options", []), *p["tops"], *p.get("plusargs", []), "-do", path])
        event = run.invoke("elaborate", args, transcript=simulate)
        text = event["text"]
        marker = LOADED.search(text)
        if not marker:
            if good(event):
                event.update(status="INCONCLUSIVE", message="Load marker not observed")
            return
        if not simulate:
            return
        run.meta["actual_seed"] = p["seed"]
        start = text.find("\n", marker.start()) + 1 or len(text)
        sim = dict(event, stage="simulate", text=text[start:], line_offset=text[:start].count("\n"))
        event.update(text=text[:start], exit_code=0, timeout=None)
        if LIMIT.search(sim["text"]):
            sim["timeout"] = "simulation"
            run.meta["commands"][-1]["timeout"] = "simulation"
        run.events.append(sim)

    def project(self):
        p, run = self.plan, self.run
        for step in p["steps"]:
            args = [arg.replace("{seed}", str(p["seed"])) for arg in step["argv"]]
            stage = step["stage"]
            if args[0].lower() == "vsim":
                args[0] = self.tools["vsim"]
            event = run.invoke(stage, args, transcript=stage == "simulate")
            text = event["text"]
            if BAD_PRODUCT.search(text):
                event.update(status="BLOCKED", message="Project invoked ModelSim instead of Questa")
            if stage == "simulate":
                seed = re.search(r"(?im)^(?:#\s*)?Sv_Seed\s*=\s*(\d+)\s*$", text)
                if seed:
                    run.meta["actual_seed"] = int(seed[1])
                else:
                    loads = re.findall(r"(?im)^(?:#\s*)?vsim[ \t]+([^\r\n]+)", text)
                    fixed = re.search(r"(?:^|\s)-sv_seed\s+(\d+)\b", loads[-1]) if loads else None
                    if fixed:
                        run.meta["actual_seed"] = int(fixed[1])
                banner = r"(?im)^\s*(?:#\s*)?(?://\s*)?Questa(?:\s*Sim(?:-\d+)?\s*$|[^\n]*\bvsim\b)"
                if good(event) and not re.search(banner, text):
                    event.update(status="INCONCLUSIVE", message="No Questa vsim banner in project transcript")
            if not good(event):
                break
