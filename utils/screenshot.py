import base64
import logging
import re
from datetime import datetime
from pathlib import Path
from uuid import uuid4

import pytest

from utils.config import SCREENSHOT_DIR

logger = logging.getLogger(__name__)
DRIVER_KEY = pytest.StashKey[object]()


def capture_screenshot(driver, node_id: str) -> tuple[Path, str]:
    test_name = node_id.rsplit("::", 1)[-1]
    safe_name = re.sub(r"[^A-Za-z0-9_.-]+", "_", test_name).strip("._")[:80] or "test"
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    filename = f"ui_{safe_name}_{timestamp}_{uuid4().hex[:8]}.png"
    png = driver.get_screenshot_as_png()
    SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)
    path = SCREENSHOT_DIR / filename
    with path.open("xb") as stream:
        stream.write(png)
    logger.info("Screenshot saved: %s", path)
    return path, base64.b64encode(png).decode("ascii")
