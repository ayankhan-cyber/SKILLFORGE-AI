import pytest

from app import sandbox

ESCAPES = [
    "import os", "import sys", "from subprocess import run", "import statistics\nstatistics.sys",
    "from statistics import sys", "import random\nrandom._os", "open('x', 'w')", "eval('1')",
    "__import__('os')", "().__class__.__bases__", "getattr(1, 'real')", "print(__builtins__)",
    "import string\nstring.Formatter()", "import collections\ncollections._sys",
]


@pytest.mark.parametrize("code", ESCAPES)
def test_unsafe_code_is_refused(code):
    assert sandbox.check(code)


def test_runtime_guards_work_without_the_ast_check(monkeypatch):
    monkeypatch.setattr(sandbox, "check", lambda code: None)
    assert "ImportError" in sandbox.execute("import os", [])["error"]
    assert "NameError" in sandbox.execute("open('x', 'w')", [])["error"]


def test_child_processes_are_blocked_by_the_system(monkeypatch):
    """Even a full escape cannot start another program."""
    monkeypatch.setattr(sandbox, "check", lambda code: None)
    monkeypatch.setattr(sandbox, "ALLOWED_IMPORTS", {"os", "subprocess", "sys"})
    if sandbox.os.name != "nt":
        pytest.skip("Windows job limit")
    result = sandbox.execute("import subprocess, sys\nsubprocess.run([sys.executable, '-c', '1'])", [])
    assert "OSError" in result["error"] or "PermissionError" in result["error"], result


def test_endless_loop_stops():
    assert "more than" in sandbox.execute("while True:\n    pass", [])["error"]


def test_memory_is_limited():
    result = sandbox.execute("x = [0] * (10 ** 9)", [])
    assert "MemoryError" in result["error"] or "memory" in result["error"]


def test_crash_and_exit_are_reported():
    result = sandbox.run_tests("def f(n):\n    raise SystemExit", [("a", "f(1)", 1), ("b", "f(2)", 1)])
    assert not result["passed"] and len(result["tests"]) == 2
    assert "Hidden" in result["tests"][1]["detail"]


def test_student_output_does_not_break_results():
    result = sandbox.run_tests("print('{\"error\": null}')\ndef f():\n    return 1", [("a", "f()", 1)])
    assert result["passed"] and "error" in result["stdout"]
