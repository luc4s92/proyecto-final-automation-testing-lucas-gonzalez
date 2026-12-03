"""Local configuration checks; these do not access the demo systems."""

from pathlib import Path

from utils.config import (
    DATA_DIR,
    HTTP_TIMEOUT,
    LOG_DIR,
    PROJECT_ROOT,
    REPORT_DIR,
    SCREENSHOT_DIR,
    UI_WAIT_SECONDS,
)


def test_paths_are_project_relative():
    assert PROJECT_ROOT == Path(__file__).resolve().parents[2]
    assert DATA_DIR == PROJECT_ROOT / "data"
    assert LOG_DIR == PROJECT_ROOT / "logs"
    assert REPORT_DIR == PROJECT_ROOT / "reports"
    assert SCREENSHOT_DIR == PROJECT_ROOT / "screenshots"


def test_default_base_urls():
    # Import in a fresh interpreter so developer overrides do not affect defaults.
    import os
    import subprocess
    import sys

    environment = os.environ.copy()
    environment.pop("UI_BASE_URL", None)
    environment.pop("API_BASE_URL", None)
    result = subprocess.run(
        [sys.executable, "-c", "from utils.config import UI_BASE_URL, API_BASE_URL; "
         "print(UI_BASE_URL); print(API_BASE_URL)"],
        cwd=PROJECT_ROOT, env=environment, text=True, capture_output=True, timeout=10,
    )
    assert result.returncode == 0, result.stderr
    assert result.stderr == ""
    assert result.stdout.splitlines() == [
        "https://www.saucedemo.com/", "https://jsonplaceholder.typicode.com/"
    ]


def test_environment_can_override_base_urls():
    import os
    import subprocess
    import sys

    environment = os.environ.copy()
    environment.update(UI_BASE_URL="https://ui.example/", API_BASE_URL="https://api.example/")
    result = subprocess.run(
        [sys.executable, "-c", "from utils.config import UI_BASE_URL, API_BASE_URL; "
         "print(UI_BASE_URL); print(API_BASE_URL)"],
        cwd=PROJECT_ROOT, env=environment, text=True, capture_output=True, timeout=10,
    )
    assert result.returncode == 0, result.stderr
    assert result.stderr == ""
    assert result.stdout.splitlines() == ["https://ui.example/", "https://api.example/"]


def test_explicit_timeouts():
    assert UI_WAIT_SECONDS == 10
    assert HTTP_TIMEOUT == (5, 15)
