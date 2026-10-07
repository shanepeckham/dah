"""Make ``helpers`` importable when tests run as ``python3 -m unittest tests.test_x``."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
