"""Makes `quiz_app` and `evals` importable from the tests and declares the `release` marker."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))


def pytest_configure(config):
    config.addinivalue_line("markers", "release: slower model-graded evals, run before a release")
