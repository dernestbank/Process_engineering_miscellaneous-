from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
tests = [
    ROOT / "tests" / "test_runtime.py",
    ROOT / "tests" / "test_mcp_inmemory.py",
    ROOT / "tests" / "test_mcp_stdio.py",
]

failures = 0
for test in tests:
    print(f"=== RUN {test.name} ===")
    completed = subprocess.run(
        [sys.executable, str(test)],
        cwd=str(ROOT),
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )
    print(completed.stdout)
    print(f"EXIT_CODE={completed.returncode}")
    if completed.returncode != 0:
        failures += 1

print(f"VALIDATION_SCRIPTS_RUN={len(tests)}")
print(f"VALIDATION_SCRIPT_FAILURES={failures}")
print(f"VALIDATION_SUCCESS={failures == 0}")
raise SystemExit(0 if failures == 0 else 1)
