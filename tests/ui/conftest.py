import pytest
from selenium import webdriver
from selenium.webdriver.chrome.service import Service

from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage
from utils.config import PROJECT_ROOT


@pytest.fixture
def driver(headless, monkeypatch):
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
    try:
        browser = webdriver.Chrome(service=service, options=options)
        browser.set_page_load_timeout(30)
        yield browser
    finally:
        if browser is not None:
            browser.quit()
        else:
            service.stop()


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
