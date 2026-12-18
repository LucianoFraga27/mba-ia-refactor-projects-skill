#!/usr/bin/env python3
"""Starts the application in a disposable copy and runs HTTP scenarios against it.

  python verify.py env <project> <work>
      Installs the dependencies outside the project (venv or node_modules in <work>).

  python verify.py before <scenarios.json> <project> <work>
      Runs against the original code. Records status and shape of the contract scenarios
      and says which fix scenarios reproduce their problem.

  python verify.py after <scenarios.json> <project> <work>
      Runs against the refactored code. Contracts must match the recording; fixes must
      pass. Exits with 0 if everything passed and with 2 if something failed.

The format of scenarios.json is in references/risk-tests.md. Each scenario runs in a new
copy, with a new process, so one does not contaminate another.
Standard library only. Works on Windows, macOS and Linux.
"""
import json
import os
import shutil
import signal
import socket
import sqlite3
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from contextlib import closing
from pathlib import Path

WINDOWS = os.name == "nt"
DO_NOT_COPY = shutil.ignore_patterns(".git", ".claude", "node_modules", ".venv", "venv", "__pycache__",
                                     "*.pyc", "*.db", "*.sqlite", "*.sqlite3", ".env", "instance")
MISSING = object()


def venv_python(work):
    sub = "Scripts/python.exe" if WINDOWS else "bin/python"
    path = work / "venv" / sub
    return str(path) if path.exists() else sys.executable


def prepare_env(project, work):
    work.mkdir(parents=True, exist_ok=True)
    if (project / "requirements.txt").is_file():
        subprocess.run([sys.executable, "-m", "venv", str(work / "venv")], check=True)
        subprocess.run([venv_python(work), "-m", "pip", "install", "-q",
                        "--disable-pip-version-check", "-r", str(project / "requirements.txt")], check=True)
        print(f"venv ready: {venv_python(work)}")
    if (project / "package.json").is_file():
        deps = work / "deps"
        deps.mkdir(exist_ok=True)
        for name in ("package.json", "package-lock.json"):
            if (project / name).is_file():
                shutil.copy2(project / name, deps / name)
        npm = shutil.which("npm")
        if not npm:
            sys.exit("npm not found in PATH")
        command = "ci" if (deps / "package-lock.json").is_file() else "install"
        subprocess.run([npm, command, "--no-audit", "--no-fund"], cwd=deps, check=True)
        print(f"node_modules ready: {deps / 'node_modules'}")


def free_port():
    with closing(socket.socket()) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def port_is_open(port):
    with closing(socket.socket()) as s:
        s.settimeout(0.3)
        return s.connect_ex(("127.0.0.1", port)) == 0


def substitute(value, variables):
    if isinstance(value, str):
        for key, v in variables.items():
            if value == "{" + key + "}":
                return v
            value = value.replace("{" + key + "}", str(v))
        return value
    if isinstance(value, list):
        return [substitute(x, variables) for x in value]
    if isinstance(value, dict):
        return {k: substitute(v, variables) for k, v in value.items()}
    return value


def by_mode(value, mode):
    if isinstance(value, dict) and value and set(value) <= {"before", "after"}:
        return value.get(mode)
    return value


def lookup(data, path):
    for part in path.split("."):
        if isinstance(data, list) and part.lstrip("-").isdigit() and -len(data) <= int(part) < len(data):
            data = data[int(part)]
        elif isinstance(data, dict) and part in data:
            data = data[part]
        else:
            return MISSING
    return data


def shape(data, prefix=""):
    """Set of field paths of a JSON document, without the values."""
    out = set()
    if isinstance(data, dict):
        for k, v in data.items():
            out.add(prefix + k)
            out |= shape(v, prefix + k + ".")
    elif isinstance(data, list):
        for item in data:
            out |= shape(item, prefix + "[].")
    return out


class Application:
    def __init__(self, plan, mode, project, work):
        self.plan, self.mode, self.project, self.work = plan, mode, project, work
        self.folder = self.proc = self.log = None

    def __enter__(self):
        self.folder = Path(tempfile.mkdtemp(prefix="run-", dir=self.work))
        self.root = self.folder / "app"
        shutil.copytree(self.project, self.root, ignore=DO_NOT_COPY)
        self.port = by_mode(self.plan.get("port"), self.mode) or free_port()
        if port_is_open(self.port):
            raise RuntimeError(f"port {self.port} is already in use by another process")
        self.vars = {"port": self.port, "python": venv_python(self.work)}
        env = dict(os.environ, PORT=str(self.port), PYTHONUNBUFFERED="1", PYTHONIOENCODING="utf-8",
                   NODE_PATH=str(self.work / "deps" / "node_modules"))
        for k, v in (by_mode(self.plan.get("env", {}), self.mode) or {}).items():
            env[k] = str(substitute(v, self.vars))
        self.log = open(self.folder / "output.log", "w+", encoding="utf-8", errors="replace")
        for command in by_mode(self.plan.get("setup", []), self.mode) or []:
            r = subprocess.run(self._argv(command), cwd=self.root, env=env, stdout=self.log,
                               stderr=subprocess.STDOUT, timeout=120)
            if r.returncode != 0:
                raise RuntimeError(f"setup failed: {command}\n{self.tail()}")
        extra = {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP} if WINDOWS else {"start_new_session": True}
        self.proc = subprocess.Popen(self._argv(by_mode(self.plan["start"], self.mode)), cwd=self.root,
                                     env=env, stdout=self.log, stderr=subprocess.STDOUT, **extra)
        deadline = time.time() + self.plan.get("boot_timeout", 30)
        while time.time() < deadline:
            if self.proc.poll() is not None:
                break
            if port_is_open(self.port):
                return self
            time.sleep(0.2)
        message = f"the application did not start on port {self.port}\n{self.tail()}"
        self.__exit__()
        raise RuntimeError(message)

    def _argv(self, command):
        argv = [str(x) for x in substitute(command, self.vars)]
        argv[0] = shutil.which(argv[0]) or argv[0]
        return argv

    def tail(self):
        self.log.flush()
        self.log.seek(0)
        return self.log.read()[-2500:]

    def __exit__(self, *_):
        if self.proc and self.proc.poll() is None:
            if WINDOWS:
                subprocess.run(["taskkill", "/F", "/T", "/PID", str(self.proc.pid)], capture_output=True)
            else:
                os.killpg(self.proc.pid, signal.SIGKILL)
            try:
                self.proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                pass
        if self.log:
            self.log.close()
        for _ in range(10):
            shutil.rmtree(self.folder, ignore_errors=True)
            if not self.folder.exists():
                break
            time.sleep(0.3)

    def http(self, req):
        req = substitute(req, self.vars)
        headers = dict(req.get("headers", {}))
        body = None
        if "json" in req:
            body = json.dumps(req["json"]).encode()
            headers.setdefault("Content-Type", "application/json")
        elif "text" in req:
            body = req["text"].encode()
        request = urllib.request.Request(f"http://127.0.0.1:{self.port}{req['path']}", data=body,
                                         headers=headers, method=req.get("method", "GET"))
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        try:
            with opener.open(request, timeout=15) as r:
                status, raw = r.status, r.read()
        except urllib.error.HTTPError as e:
            status, raw = e.code, e.read()
        except (urllib.error.URLError, ConnectionError, TimeoutError, OSError):
            return "no response", None, ""
        text = raw.decode("utf-8", errors="replace")
        try:
            return status, json.loads(text), text
        except ValueError:
            return status, MISSING, text

    def sql(self, step):
        step = substitute(step, self.vars)
        with closing(sqlite3.connect(self.root / step["db"], timeout=10)) as con:
            rows = [list(r) for r in con.execute(step["query"]).fetchall()]
            con.commit()
        return rows


def check(expected, status, data, text):
    errors = []
    if "status" in expected:
        accepted = expected["status"] if isinstance(expected["status"], list) else [expected["status"]]
        if status not in accepted:
            errors.append(f"status {status}, expected {expected['status']}")
    for path, value in expected.get("json", {}).items():
        actual = lookup(data, path)
        if actual is MISSING or actual != value:
            errors.append(f"{path} = {'missing' if actual is MISSING else json.dumps(actual, ensure_ascii=False)}, "
                          f"expected {json.dumps(value, ensure_ascii=False)}")
    for path in expected.get("without_fields", []):
        if path in (shape(data) if data is not MISSING else set()):
            errors.append(f"field {path} should not be in the response")
    for snippet in expected.get("not_contains", []):
        if snippet in text:
            errors.append(f"the response contains {snippet!r}")
    return errors


def run_scenario(scenario, plan, mode, project, work):
    """Returns (record of the http steps, list of expectation failures)."""
    record, failures = [], []
    with Application(plan, mode, project, work) as app:
        n = 0
        for step in scenario["steps"]:
            # steps that exist only in "after" (e.g. a new login) do not count,
            # so they do not shift the comparison with the recording
            extra = step.get("only") == "after"
            n += 0 if extra else 1
            if step.get("only") not in (None, mode):
                continue
            if "sql" in step:
                try:
                    rows = app.sql(step["sql"])
                except sqlite3.Error as e:
                    failures.append(f"step {n} (sql): {e}")
                    continue
                if "expect" in step and rows != substitute(step["expect"], app.vars):
                    failures.append(f"step {n} (sql): got {rows}, expected {step['expect']}")
                continue
            status, data, text = app.http(step["http"])
            for name, path in step.get("save", {}).items():
                value = lookup(data, path) if data is not MISSING else MISSING
                if value is not MISSING:
                    app.vars[name] = value
            route = f"{step['http'].get('method', 'GET')} {step['http']['path']}"
            for error in check(substitute(step.get("expect", {}), app.vars), status, data, text):
                failures.append(f"{route}: {error}")
            if extra:
                continue
            record.append({"step": n, "route": route, "status": status,
                           "json": data is not MISSING and data is not None,
                           "fields": sorted(shape(data)) if data is not MISSING else []})
    return record, failures


def compare_contract(scenario, recorded, current):
    failures = []
    comparable = [s for s in scenario["steps"] if s.get("only") != "after"]
    steps = {i: s for i, s in enumerate(comparable, 1)}
    old_by_step = {r["step"]: r for r in recorded}
    for r in current:
        old = old_by_step.get(r["step"])
        if old is None:
            continue
        changes = steps[r["step"]].get("changes", {})
        if changes and not changes.get("reason"):
            failures.append(f"step {r['step']}: 'changes' without 'reason'")
        expected = changes.get("status", old["status"])
        accepted = expected if isinstance(expected, list) else [expected]
        if r["status"] not in accepted:
            failures.append(f"step {r['step']} ({r['route']}): status {r['status']}, was {old['status']}")
        elif "status" not in changes and old["json"]:
            allowed = set(changes.get("removed_fields", []))
            gone = [f for f in old["fields"] if f not in r["fields"]
                    and not any(f == a or f.startswith(a + ".") for a in allowed)]
            if gone:
                failures.append(f"step {r['step']} ({r['route']}): fields gone from the response: {', '.join(gone)}")
    return failures


def main():
    if len(sys.argv) == 4 and sys.argv[1] == "env":
        return prepare_env(Path(sys.argv[2]).resolve(), Path(sys.argv[3]).resolve())
    if len(sys.argv) != 5 or sys.argv[1] not in ("before", "after"):
        sys.exit(__doc__)
    mode = sys.argv[1]
    plan = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
    project, work = Path(sys.argv[3]).resolve(), Path(sys.argv[4]).resolve()
    work.mkdir(parents=True, exist_ok=True)
    recording_file = work / "original-behavior.json"
    recordings = {}
    if mode == "after":
        if not recording_file.is_file():
            sys.exit("original-behavior.json does not exist: run 'before' against the original code first")
        recordings = json.loads(recording_file.read_text(encoding="utf-8"))
    bad, count = 0, {"contract": [0, 0], "fix": [0, 0]}
    for scenario in plan["scenarios"]:
        kind, name = scenario["type"], scenario["name"]
        if kind not in count:
            sys.exit(f"scenario {name!r}: type must be 'contract' or 'fix'")
        try:
            record, failures = run_scenario(scenario, plan, mode, project, work)
        except Exception as e:
            record, failures = [], [f"{type(e).__name__}: {e}"]
            if mode == "before":
                print(f"  ERROR     {kind:8} {name}\n              {failures[0]}")
                bad += 1
                continue
        count[kind][1] += 1
        if mode == "before":
            if kind == "contract":
                recordings[name] = record
                count[kind][0] += 1
                print(f"  recorded  contract {name}  [{', '.join(str(r['status']) for r in record)}]")
            elif failures:
                count[kind][0] += 1
                print(f"  reproduces  fix    {name}")
                for f in failures:
                    print(f"              {f}")
            else:
                print(f"  does NOT reproduce  fix  {name}  (passed on the original code: review the scenario)")
            continue
        if kind == "contract":
            if name not in recordings:
                failures.append("contract scenario with no recording from the original code")
            elif not failures or record:
                failures += compare_contract(scenario, recordings[name], record)
        if failures:
            bad += 1
            print(f"  FAILED    {kind:8} {name}")
            for f in failures:
                print(f"              {f}")
        else:
            count[kind][0] += 1
            print(f"  ok        {kind:8} {name}")
    c, k = count["contract"], count["fix"]
    if mode == "before":
        recording_file.write_text(json.dumps(recordings, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"\ncontracts recorded: {c[0]}/{c[1]} | problems reproduced: {k[0]}/{k[1]}")
    else:
        print(f"\ncontracts: {c[0]}/{c[1]} | fixes proven: {k[0]}/{k[1]}")
    sys.exit(2 if bad else 0)


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
