from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent
DATASET_DIR = PROJECT_ROOT / "dataset"
OUTPUT_PATH = PROJECT_ROOT / "code" / "output.csv"

MODEL_NAME = "gemini-2.5-flash"
MAX_HISTORY = 5