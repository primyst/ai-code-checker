import csv, json, subprocess, sys
from pathlib import Path
from problems import PROBLEMS

RUNNER = (
    "import json, runpy, sys;"
    "f = runpy.run_path(sys.argv[1])[sys.argv[2]];"
    "print(json.dumps(f(*json.load(sys.stdin))))"
)

def check(path, problem):
    for name, args, expected in PROBLEMS[problem]:
        try:
            run = subprocess.run(
                [sys.executable, "-I", "-c", RUNNER, str(path), problem],
                input=json.dumps(args), capture_output=True,
                text=True, timeout=2,
            )
            if run.returncode != 0:
                return "CRASH", name
            got = json.loads(run.stdout.splitlines()[-1])
        except subprocess.TimeoutExpired:
            return "TOO SLOW", name
        except (IndexError, ValueError):
            return "BAD OUTPUT", name
        if problem == "two_sum" and isinstance(got, list):
            got = sorted(got)
        if got != expected:
            edge = name.startswith("edge")
            return ("MISSED EDGE CASE" if edge else "WRONG ANSWER"), name
    return "PASS", ""

with open("results.csv", "w", newline="") as file:
    writer = csv.writer(file)
    writer.writerow(["problem", "answer", "label", "failed_test"])
    for problem in PROBLEMS:
        for path in sorted(Path("answers", problem).glob("*.py")):
            label, test = check(path, problem)
            writer.writerow([problem, path.stem, label, test])
            print(f"{problem}/{path.stem}: {label} {test}")