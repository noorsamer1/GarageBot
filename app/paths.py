"""Central path constants for GarageBot. All paths are relative to project root."""
import os
from pathlib import Path

# Project root: directory that contains the 'app' package
_PROJECT_ROOT = Path(__file__).resolve().parent.parent

PROJECT_ROOT = _PROJECT_ROOT
ASSETS_DIR = _PROJECT_ROOT / "app" / "assets"
WORKSHOPS_JSON = ASSETS_DIR / "workshops_amman.json"
FONT_ARABIC = ASSETS_DIR / "fonts" / "arabic_font.ttf"

# YOLO model (under app/components/yolo)
YOLO_DIR = _PROJECT_ROOT / "app" / "components" / "yolo" / "Damaged-Car-parts-prediction-using-YOLOv8"
MODEL_PATH = YOLO_DIR / "best.pt"

# Runtime data (gitignored)
DATA_DIR = _PROJECT_ROOT / "data"
UPLOAD_DIR = DATA_DIR / "uploads"
DB_PATH = DATA_DIR / "garagebot.db"

# String versions for code that expects str paths (e.g. SQLAlchemy, open())
PROJECT_ROOT_STR = str(_PROJECT_ROOT)
ASSETS_DIR_STR = str(ASSETS_DIR)
WORKSHOPS_JSON_STR = str(WORKSHOPS_JSON)
FONT_ARABIC_STR = str(FONT_ARABIC)
MODEL_PATH_STR = str(MODEL_PATH)
UPLOAD_DIR_STR = str(UPLOAD_DIR)
DB_PATH_STR = str(DB_PATH)
