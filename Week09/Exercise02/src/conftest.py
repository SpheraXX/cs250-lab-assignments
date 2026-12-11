"""Import path for the modules in src/ and the `model` marker (tests that load the NLI model)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))


def pytest_configure(config):
    config.addinivalue_line("markers", "model: loads the NLI model from the Hugging Face Hub")
