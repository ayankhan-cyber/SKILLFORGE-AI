"""Run student Python with several layers of protection.

1. An AST check rejects unsafe imports, names and attributes.
2. A separate isolated interpreter runs the code with reduced builtins,
   an empty environment and a temporary working folder.
3. The operating system enforces time, memory and process limits.

This suits a prototype on your own computer. A public deployment should run
each submission in a container or virtual machine as well.
"""
import ast
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

TIME_LIMIT = 5
MEMORY_LIMIT = 256 * 1024 * 1024
MAX_CODE = 20_000
RUNNER = Path(__file__).with_name("sandbox_runner.py")

ALLOWED_IMPORTS = {
    "math", "random", "string", "re", "collections", "itertools", "functools",
    "datetime", "json", "statistics", "typing", "dataclasses", "decimal",
}
BLOCKED_NAMES = {
    "open", "eval", "exec", "compile", "input", "getattr", "setattr", "delattr",
    "globals", "locals", "vars", "breakpoint", "__import__", "__builtins__", "__loader__",
}
BLOCKED_ATTRS = {
    "sys", "os", "subprocess", "builtins", "modules", "importlib", "inspect", "io",
    "ctypes", "socket", "operator", "attrgetter", "Formatter", "get_field",
    "gi_frame", "cr_frame", "ag_frame", "tb_frame", "f_back", "f_globals",
    "f_builtins", "f_locals", "gi_code", "types", "codecs", "threading",
}
ALLOWED_DUNDERS = {"__init__", "__name__", "__str__", "__repr__", "__eq__", "__len__", "__post_init__"}


def _blocked_attribute(name: str) -> bool:
    if name.startswith("__"):
        return name not in ALLOWED_DUNDERS
    return name.lstrip("_") in BLOCKED_ATTRS


def check(code: str) -> str | None:
    """Return a readable reason to refuse the code, or None."""
    if len(code) > MAX_CODE:
        return "Your code is too long for this challenge."
    try:
        tree = ast.parse(code)
    except SyntaxError as exc:
        return f"SyntaxError on line {exc.lineno}: {exc.msg}"
    except (ValueError, RecursionError, MemoryError):
        return "Your code could not be read."
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name.split(".")[0] not in ALLOWED_IMPORTS:
                    return f"Importing '{alias.name}' is not allowed in the sandbox."
        elif isinstance(node, ast.ImportFrom):
            if node.level or (node.module or "").split(".")[0] not in ALLOWED_IMPORTS:
                return f"Importing from '{node.module}' is not allowed in the sandbox."
            for alias in node.names:
                if _blocked_attribute(alias.name):
                    return f"Importing '{alias.name}' is not allowed in the sandbox."
        elif isinstance(node, ast.Name) and node.id in BLOCKED_NAMES:
            return f"'{node.id}' is not allowed in the sandbox."
        elif isinstance(node, ast.Attribute) and _blocked_attribute(node.attr):
            return f"'.{node.attr}' is not allowed in the sandbox."
    return None


def _limit_windows(process) -> object:
    """Put the process in a job object that caps memory and forbids children."""
    import ctypes
    from ctypes import wintypes

    class Basic(ctypes.Structure):
        _fields_ = [
            ("PerProcessUserTimeLimit", ctypes.c_int64), ("PerJobUserTimeLimit", ctypes.c_int64),
            ("LimitFlags", wintypes.DWORD), ("MinimumWorkingSetSize", ctypes.c_size_t),
            ("MaximumWorkingSetSize", ctypes.c_size_t), ("ActiveProcessLimit", wintypes.DWORD),
            ("Affinity", ctypes.c_size_t), ("PriorityClass", wintypes.DWORD),
            ("SchedulingClass", wintypes.DWORD),
        ]

    class Extended(ctypes.Structure):
        _fields_ = [
            ("Basic", Basic), ("IoCounters", ctypes.c_uint64 * 6),
            ("ProcessMemoryLimit", ctypes.c_size_t), ("JobMemoryLimit", ctypes.c_size_t),
            ("PeakProcessMemoryUsed", ctypes.c_size_t), ("PeakJobMemoryUsed", ctypes.c_size_t),
        ]

    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.CreateJobObjectW.restype = wintypes.HANDLE
    kernel.CreateJobObjectW.argtypes = [ctypes.c_void_p, wintypes.LPCWSTR]
    kernel.SetInformationJobObject.argtypes = [
        wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD]
    kernel.AssignProcessToJobObject.argtypes = [wintypes.HANDLE, wintypes.HANDLE]
    kernel.CloseHandle.argtypes = [wintypes.HANDLE]

    job = kernel.CreateJobObjectW(None, None)
    if not job:
        raise OSError("could not create the sandbox job")
    limits = Extended()
    # ACTIVE_PROCESS | PROCESS_MEMORY | KILL_ON_JOB_CLOSE
    limits.Basic.LimitFlags = 0x8 | 0x100 | 0x2000
    limits.Basic.ActiveProcessLimit = 1
    limits.ProcessMemoryLimit = MEMORY_LIMIT
    ok = kernel.SetInformationJobObject(job, 9, ctypes.byref(limits), ctypes.sizeof(limits))
    if not ok or not kernel.AssignProcessToJobObject(job, int(process._handle)):
        kernel.CloseHandle(job)
        raise OSError("could not apply the sandbox limits")
    return lambda: kernel.CloseHandle(job)


def _limit_posix():
    import resource
    resource.setrlimit(resource.RLIMIT_AS, (MEMORY_LIMIT, MEMORY_LIMIT))
    resource.setrlimit(resource.RLIMIT_CPU, (TIME_LIMIT, TIME_LIMIT))
    resource.setrlimit(resource.RLIMIT_FSIZE, (0, 0))


def execute(code: str, expressions: list[str]) -> dict:
    problem = check(code)
    if problem:
        return {"error": problem, "results": [], "stdout": ""}
    windows = os.name == "nt"
    # In a Windows virtual environment python.exe is a launcher that starts a
    # second process, so use the real interpreter.
    python = getattr(sys, "_base_executable", None) or sys.executable
    env = {k: os.environ[k] for k in ("SYSTEMROOT",) if k in os.environ}
    payload = json.dumps({"code": code, "tests": expressions}) + "\n"
    with tempfile.TemporaryDirectory(prefix="skillforge-") as folder:
        process = subprocess.Popen(
            [python, "-I", "-S", "-B", str(RUNNER), json.dumps(sorted(ALLOWED_IMPORTS))],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            cwd=folder, env=env, text=True, encoding="utf-8",
            **({"creationflags": subprocess.CREATE_NO_WINDOW} if windows else {"preexec_fn": _limit_posix}),
        )
        close = None
        try:
            # The child waits for stdin, so limits apply before student code runs.
            if windows:
                close = _limit_windows(process)
            stdout, _ = process.communicate(payload, timeout=TIME_LIMIT)
        except subprocess.TimeoutExpired:
            process.kill()
            process.communicate()
            return {"error": f"Your code ran for more than {TIME_LIMIT} seconds. Look for a loop that never ends.",
                    "results": [], "stdout": ""}
        finally:
            if process.poll() is None:
                process.kill()
                process.communicate()
            if close:
                close()
    try:
        return json.loads(stdout)
    except ValueError:
        return {"error": "Your code stopped unexpectedly. It may have used too much memory.",
                "results": [], "stdout": ""}


def run_tests(code: str, tests: list[tuple]) -> dict:
    """tests: (name, expression, expected). The last test's details stay hidden."""
    outcome = execute(code, [t[1] for t in tests])
    results = []
    for index, (name, expression, expected) in enumerate(tests):
        got = outcome["results"][index] if index < len(outcome["results"]) else None
        passed = bool(got) and "value" in got and got["value"] == json.loads(json.dumps(expected))
        item = {"name": name, "passed": passed}
        if got and not passed:
            if index == len(tests) - 1 and len(tests) > 1:
                item["detail"] = "Hidden check. Re-read the brief and think about edge cases."
            else:
                actual = got.get("error") or f"got {got['value']!r}"
                item["detail"] = f"{expression} should give {expected!r}, but {actual}"
        results.append(item)
    return {"passed": not outcome["error"] and all(r["passed"] for r in results),
            "error": outcome["error"], "tests": results, "stdout": outcome.get("stdout", "")}
