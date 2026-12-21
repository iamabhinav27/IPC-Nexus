"""Run all non-Qt tests in separate importable unittest invocations."""
from pathlib import Path
import subprocess
import sys

if __name__ == "__main__":
    root = Path(__file__).resolve().parent.parent
    for test in sorted((root / "tests").glob("test_*.py")):
        if test.name == "test_backend.py":
            continue
        print(f"--- {test.name}", flush=True)
        subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests",
                        "-p", test.name, "-v"], cwd=root, check=True)
