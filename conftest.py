"""Shared options and data fixtures; browser setup lives under tests/ui."""

from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

from utils.config import LOG_DIR
from utils.data_loader import load_json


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


@pytest.fixture
def headless(request: pytest.FixtureRequest) -> bool:
    return bool(request.config.getoption("--headless"))


@pytest.fixture
def data_loader() -> Callable[[str | Path], Any]:
    return load_json
