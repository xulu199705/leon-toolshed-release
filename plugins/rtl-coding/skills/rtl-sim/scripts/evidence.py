"""Isolate declared inputs and capture only the processes in this run."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import signal
import stat
import subprocess
import threading
import time
from datetime import datetime, timezone


def now():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def save(path, data):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    # Windows may briefly deny replacement while a reader holds the old name.
    for delay in (0.02, 0.05, 0.1, 0.2, 0.4, None):
        try:
            tmp.replace(path)
            return
        except PermissionError:
            if delay is None:
                raise
            time.sleep(delay)


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


_SECRET = re.compile(
    r"(?i)((?:LM_LICENSE_FILE|MGLS_LICENSE_FILE|SALT_LICENSE_SERVER|"
    r"password|passwd|secret|api[_-]?key|(?:access[_-]?)?token|authorization)"
    r"\s*[:=]\s*).*$|(\bBearer\s+)\S+"
)
_SERVER = re.compile(r"(?<!\w)\d{1,5}@[\w.-]+")
_URL = re.compile(r"([a-zA-Z]+://)[^/\s]+@")


def clean(text):
    text = _SECRET.sub(lambda m: (m[1] or m[2]) + "<redacted>", text)
    return _URL.sub(r"\1<redacted>@", _SERVER.sub("<license-server>", text))


def revision(root):
    def git(*args):
        return subprocess.run(["git", "-C", str(root), *args], check=True, timeout=5,
                              stdout=subprocess.PIPE, stderr=subprocess.DEVNULL).stdout

    try:
        return {"head": git("rev-parse", "HEAD").decode().strip(),
                "tracked_diff_sha256": hashlib.sha256(
                    git("diff", "--no-ext-diff", "--no-textconv", "--binary", "HEAD", "--", ".")
                ).hexdigest()}
    except (OSError, subprocess.SubprocessError):
        return None


def inside(root, name):
    part = Path(name)
    if not name or part.anchor or ".." in part.parts:
        raise ValueError(f"Use a project-relative path without '..': {name}")
    p = root
    for segment in part.parts:
        p /= segment
        if (p.is_symlink() or
                (p.exists() and getattr(p.lstat(), "st_file_attributes", 0)
                 & stat.FILE_ATTRIBUTE_REPARSE_POINT)):
            raise ValueError(f"Linked input needs an explicit physical source: {name}")
    if not p.resolve().is_relative_to(root):
        raise ValueError(f"Outside project root: {name}")
    return p


def snapshot(root, names, dest, out):
    """Preserve relative paths and filelist semantics. Do not import old simulator state."""
    hashes = {}

    def visit(path):
        rel = path.relative_to(root)
        src = inside(root, str(rel))
        if src.is_dir():
            if out.is_relative_to(src):
                raise ValueError("Place --out outside the selected input directories")
            if src.name in {".git", ".svn", ".hg"}:
                return
            (dest / rel).mkdir(parents=True, exist_ok=True)
            for child in sorted(src.iterdir()):
                visit(child)
            return
        if not src.is_file():
            raise FileNotFoundError(f"Missing input: {rel}")
        if src.name.lower() in {"transcript", "vsim.wlf", "_info"}:
            raise ValueError(f"Exclude generated work libraries and transcripts: {rel}")
        target = dest / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(src, target)
        hashes[rel.as_posix()] = digest(target)

    dest.mkdir()
    for name in names:
        visit(inside(root, name))
    if not hashes:
        raise ValueError("No input files selected")
    return hashes


def terminate(proc):
    """Limit cancellation to this child and the processes it launched."""
    if proc.poll() is not None:
        return
    try:
        if os.name == "nt":
            taskkill = Path(os.environ["SystemRoot"]) / "System32" / "taskkill.exe"
            subprocess.run([str(taskkill), "/PID", str(proc.pid), "/T", "/F"],
                           timeout=10, capture_output=True, creationflags=subprocess.CREATE_NO_WINDOW)
        else:
            os.killpg(proc.pid, signal.SIGKILL)
    except (OSError, subprocess.TimeoutExpired):
        pass
    if proc.poll() is None:
        proc.kill()
    proc.wait(timeout=10)


class Capture:
    def __init__(self, folder, manifest):
        self.folder = folder
        self.meta = manifest
        self.events = []
        self.cwd = folder
        self.env = os.environ.copy()
        self.env.pop("MODELSIM", None)
        self.start = time.monotonic()
        (folder / "logs").mkdir()
        self.save()

    def save(self):
        save(self.folder / "manifest.json", self.meta)

    def problem(self, message, status="BLOCKED", stage="preflight"):
        self.events.append(dict(stage=stage, status=status, message=clean(message),
                                artifact="manifest.json", text="", exit_code=None, timeout=None))

    def invoke(self, stage, argv, *, transcript=False):
        """Return the same event that the offline judge consumes."""
        argv = [str(v) for v in argv]
        records = self.meta["commands"]
        name = "transcript.log" if transcript else f"logs/{len(records):02d}-{stage}.log"
        log = self.folder / name
        record = dict(stage=stage, artifact=name, argv=[clean(a) for a in argv],
                      cwd=str(self.cwd.relative_to(self.folder)), started_at=now(),
                      exit_code=None, timeout=None)
        records.append(record)
        self.meta["state"] = "running"
        self.save()
        options = (dict(creationflags=subprocess.CREATE_NEW_PROCESS_GROUP |
                        subprocess.CREATE_NO_WINDOW) if os.name == "nt"
                   else dict(start_new_session=True))
        errors = []

        def drain(pipe, stream):
            try:
                with pipe:
                    for line in pipe:
                        stream.write(clean(line.decode("utf-8", "replace").rstrip("\r\n")) + "\n")
                        stream.flush()
            except (OSError, ValueError) as exc:
                errors.append(str(exc))

        with log.open("x", encoding="utf-8", newline="\n") as stream:
            remaining = self.meta["plan"]["wall_seconds"] - (time.monotonic() - self.start)
            if remaining <= 0:
                record["timeout"] = "wall"
            else:
                try:
                    proc = subprocess.Popen(argv, cwd=self.cwd, env=self.env, stdin=subprocess.DEVNULL,
                                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, **options)
                except OSError as exc:
                    # Keep a hash-bound record even when the executable never started.
                    record.update(status="BLOCKED", message=clean(str(exc)), ended_at=now(),
                                  sha256=hashlib.sha256(b"").hexdigest())
                    self.save()
                    event = dict(record, text="")
                    self.events.append(event)
                    return event
                try:
                    record["pid"] = proc.pid
                    self.save()
                    reader = threading.Thread(target=drain, args=(proc.stdout, stream), daemon=True)
                    reader.start()
                    try:
                        proc.wait(timeout=remaining)
                    except subprocess.TimeoutExpired:
                        record["timeout"] = "wall"
                        terminate(proc)
                    reader.join(timeout=5)
                    if reader.is_alive() or errors:
                        record.update(status="INCONCLUSIVE", message="Incomplete output capture")
                finally:
                    terminate(proc)
                    record["exit_code"] = proc.returncode
        record.update(ended_at=now(), sha256=digest(log))
        self.save()
        event = {k: v for k, v in record.items() if k not in ("argv", "cwd")}
        event["text"] = log.read_text("utf-8")
        self.events.append(event)
        return event
