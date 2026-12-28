"""Child process that runs student code. Started by sandbox.py; reads JSON on stdin.

It returns raw values only. The parent holds the expected answers, so student
code never has them in memory.
"""
import builtins
import io
import json
import sys

ALLOWED = set(json.loads(sys.argv[1]))
REMOVED = {
    "open", "eval", "exec", "compile", "input", "getattr", "setattr", "delattr",
    "globals", "locals", "vars", "breakpoint", "help", "exit", "quit", "memoryview",
}


class LimitedOutput(io.StringIO):
    def write(self, text):
        if self.tell() < 4000:
            super().write(text[:4000])
        return len(text)


def main():
    payload = json.loads(sys.stdin.readline())
    real_stdout = sys.stdout
    sys.stdout = LimitedOutput()
    real_import = builtins.__import__

    def guarded_import(name, globals=None, locals=None, fromlist=(), level=0):
        if level or name.split(".")[0] not in ALLOWED:
            raise ImportError(f"'{name}' is not available in the SkillForge sandbox")
        return real_import(name, globals, locals, fromlist, level)

    safe = {k: v for k, v in vars(builtins).items() if k not in REMOVED}
    safe["__import__"] = guarded_import
    space = {"__builtins__": safe, "__name__": "student"}

    def raises(call, kind):
        try:
            call()
        except kind:
            return True
        return False

    out = {"error": None, "results": []}
    try:
        exec(compile(payload["code"], "your_code.py", "exec"), space)
    except BaseException as exc:
        out["error"] = f"{type(exc).__name__}: {exc}"
    else:
        for expression in payload["tests"]:
            scope = dict(space)
            scope["raises"] = raises
            try:
                value = eval(expression, scope)
                out["results"].append({"value": json.loads(json.dumps(value))})
            except BaseException as exc:
                out["results"].append({"error": f"{type(exc).__name__}: {exc}"[:300]})
    out["stdout"] = sys.stdout.getvalue()[:4000]
    real_stdout.write(json.dumps(out))


main()
