import logging

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.service import Service

from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage
from utils.config import PROJECT_ROOT
from utils.screenshot import DRIVER_KEY

logger = logging.getLogger(__name__)


@pytest.fixture
def driver(headless, monkeypatch, request):
    monkeypatch.setenv("SE_CACHE_PATH", str(PROJECT_ROOT / ".venv" / "selenium-cache"))
    options = webdriver.ChromeOptions()
    options.add_argument("--window-size=1280,900")
    if headless:
        options.add_argument("--headless=new")
    # Avoid browser password-manager prompts interfering with the public demo login.
    options.add_experimental_option("prefs", {
        "credentials_enable_service": False,
        "profile.password_manager_enabled": False,
        "profile.password_manager_leak_detection": False,
    })
    service = Service()
    browser = None

    def close_browser():
        try:
            if browser is not None:
                logger.info("Closing Chrome")
                browser.quit()
            else:
                service.stop()
        finally:
            if DRIVER_KEY in request.node.stash:
                del request.node.stash[DRIVER_KEY]

    # A finalizer keeps the driver alive for the setup report if setup fails.
    request.addfinalizer(close_browser)
    logger.info("Initializing Chrome (headless=%s)", headless)
    browser = webdriver.Chrome(service=service, options=options)
    request.node.stash[DRIVER_KEY] = browser
    browser.set_page_load_timeout(30)
    return browser


@pytest.fixture
def login_page(driver):
    return LoginPage(driver).open()


@pytest.fixture
def authenticated_inventory(login_page, data_loader):
    user = data_loader("data/users.json")["valid"]
    login_page.login(user["username"], user["password"])
    return InventoryPage(login_page.driver).wait_loaded()


@pytest.fixture
def product(data_loader):
    return data_loader("data/products.json")["items"][0]
