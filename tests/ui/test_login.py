import pytest

from pages.inventory_page import InventoryPage
from utils.data_loader import load_json

pytestmark = pytest.mark.ui
USERS = load_json("data/users.json")


def test_ui_001_successful_login(login_page):
    user = USERS["valid"]
    login_page.login(user["username"], user["password"])
    inventory = InventoryPage(login_page.driver).wait_loaded()
    assert inventory.current_url.endswith("/inventory.html")
    assert inventory.is_loaded()
    assert inventory.products()


@pytest.mark.parametrize("user", USERS["invalid"], ids=lambda user: user["id"])
def test_ui_002_invalid_credentials(login_page, user):
    login_page.login(user["username"], user["password"])
    assert login_page.error_message() == (
        "Epic sadface: Username and password do not match any user in this service"
    )
    assert login_page.is_loaded()
    assert not InventoryPage(login_page.driver).is_loaded()
    assert not login_page.current_url.endswith("/inventory.html")


def test_ui_003_locked_user(login_page):
    user = USERS["locked"]
    login_page.login(user["username"], user["password"])
    assert login_page.error_message() == "Epic sadface: Sorry, this user has been locked out."
    assert login_page.is_loaded()
    assert not InventoryPage(login_page.driver).is_loaded()
    assert not login_page.current_url.endswith("/inventory.html")
