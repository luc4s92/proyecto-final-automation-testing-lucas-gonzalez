"""Shared options and data fixtures; browser setup lives under tests/ui."""

import logging
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
from pytest_html import extras

from utils.config import LOG_DIR
from utils.data_loader import load_json
from utils.screenshot import DRIVER_KEY, capture_screenshot

logger = logging.getLogger(__name__)
_OUTCOME = pytest.StashKey[str]()


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption(
        "--headless",
        action="store_true",
        default=False,
        help="Run UI tests in headless Chrome; omit for a visible browser.",
    )


@pytest.hookimpl(tryfirst=True)
def pytest_configure(config: pytest.Config) -> None:
    # Create the parent before Pytest's file logging handler opens the log.
    LOG_DIR.mkdir(parents=True, exist_ok=True)


def pytest_runtest_logstart(nodeid, location):
    logger.info("Test started: %s", nodeid)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    status = item.stash.get(_OUTCOME, "passed")
    if report.failed:
        status = "failed"
        logger.error("Test phase failed: %s [%s]", item.nodeid, report.when)
    elif report.skipped and status != "failed":
        status = "skipped"
    item.stash[_OUTCOME] = status

    if report.failed and report.when in ("setup", "call") and item.get_closest_marker("ui"):
        driver = item.stash.get(DRIVER_KEY, None) or item.funcargs.get("driver")
        if driver is not None:
            from selenium.common.exceptions import WebDriverException
            from urllib3.exceptions import HTTPError

            try:
                path, image = capture_screenshot(driver, item.nodeid)
                report.extras = list(getattr(report, "extras", [])) + [
                    extras.png(image, name=f"UI screenshot ({report.when})")
                ]
                logger.info("Screenshot attached to HTML: %s", path.name)
            except (OSError, WebDriverException, HTTPError) as error:
                # Evidence failures must not replace the original test failure.
                logger.warning("Screenshot unavailable: %s (%s)", item.nodeid, type(error).__name__)

    if report.when == "teardown":
        logger.info("Test finished: %s (%s)", item.nodeid, status.upper())


@pytest.fixture
def headless(request: pytest.FixtureRequest) -> bool:
    return bool(request.config.getoption("--headless"))


@pytest.fixture
def data_loader() -> Callable[[str | Path], Any]:
    return load_json
