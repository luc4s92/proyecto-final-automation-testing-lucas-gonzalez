"""Project-root paths and explicit integration defaults."""

import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
REPORT_DIR = PROJECT_ROOT / "reports"
SCREENSHOT_DIR = PROJECT_ROOT / "screenshots"
LOG_DIR = PROJECT_ROOT / "logs"

UI_BASE_URL = os.environ.get("UI_BASE_URL", "https://www.saucedemo.com/")
API_BASE_URL = os.environ.get("API_BASE_URL", "https://jsonplaceholder.typicode.com/")
UI_WAIT_SECONDS = 10
HTTP_TIMEOUT = (5, 15)
