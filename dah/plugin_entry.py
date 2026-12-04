"""Start the toolkit from a self-contained plugin, independently of the working directory."""
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dah.plugin_runtime import main


if __name__ == "__main__":
    sys.exit(main())
