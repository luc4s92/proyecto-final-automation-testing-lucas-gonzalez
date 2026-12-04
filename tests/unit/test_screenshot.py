import base64
import re

import pytest

from utils import screenshot


class FakeDriver:
    def get_screenshot_as_png(self):
        return b"\x89PNG\r\n\x1a\ncontrolled-image-bytes"


def test_capture_creates_safe_unique_files_and_inline_content(tmp_path, monkeypatch):
    directory = tmp_path / "screenshots"
    monkeypatch.setattr(screenshot, "SCREENSHOT_DIR", directory)
    node_id = 'tests/ui/test_demo.py::test_failure[case:a/b?*<>|"\\]'
    first, encoded = screenshot.capture_screenshot(FakeDriver(), node_id)
    second, _ = screenshot.capture_screenshot(FakeDriver(), node_id)
    assert first != second
    assert first.parent == second.parent == directory
    for path in (first, second):
        assert path.name.startswith("ui_test_failure")
        assert re.search(r"_\d{8}_\d{6}_\d{6}_[0-9a-f]{8}\.png$", path.name)
        assert not re.search(r'[<>:"/\\|?*\x00-\x1f]', path.name)
        assert len(path.name) < 150
        assert path.read_bytes() == FakeDriver().get_screenshot_as_png()
    assert base64.b64decode(encoded, validate=True) == first.read_bytes()


def test_capture_write_error_is_visible_to_the_reporting_hook(tmp_path, monkeypatch):
    blocker = tmp_path / "not-a-directory"
    blocker.write_bytes(b"keep original data")
    monkeypatch.setattr(screenshot, "SCREENSHOT_DIR", blocker)
    with pytest.raises(OSError):
        screenshot.capture_screenshot(FakeDriver(), "test_write_failure")
    assert blocker.read_bytes() == b"keep original data"
