import json, subprocess, sys
from pathlib import Path

TESTS = [
    ("basic", [[2, 7, 11, 15], 9], [0, 1]),
    ("edge: duplicates", [[3, 3], 6], [0, 1]),
    ("edge: negatives", [[-3, 4, 3, 90], 0], [0, 2]),
    ("speed", [list(range(20000)), 39997], [19998, 19999]),
]

RUNNER = (
    "import json, runpy, sys;"
    "f = runpy.run_path(sys.argv[1])['two_sum'];"
    "print(json.dumps(f(*json.load(sys.stdin))))"
)

def check(path):
    for name, args, expected in TESTS:
        try:
            run = subprocess.run(
                [sys.executable, "-I", "-c", RUNNER, str(path)],
                input=json.dumps(args), capture_output=True,
                text=True, timeout=2,
            )
        except subprocess.TimeoutExpired:
            return f"TOO SLOW ({name})"
        if run.returncode != 0:
            return f"CRASH ({name})"
        got = json.loads(run.stdout.splitlines()[-1])
        if not isinstance(got, list) or sorted(got) != expected:
            label = "MISSED EDGE CASE" if name.startswith("edge") else "WRONG ANSWER"
            return f"{label} ({name})"
    return "PASS"

for path in sorted(Path("answers").glob("*.py")):
    print(f"{path.name}: {check(path)}")