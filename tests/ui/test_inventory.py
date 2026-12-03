from decimal import Decimal

import pytest

from utils.data_loader import load_json

pytestmark = pytest.mark.ui
PRODUCT_DATA = load_json("data/products.json")


def test_ui_004_catalog_display(authenticated_inventory):
    actual = authenticated_inventory.products()
    expected = PRODUCT_DATA["items"]
    assert len(actual) == len(expected) == 6
    assert {item["name"]: item["price"] for item in actual} == {
        item["name"]: Decimal(item["price"]) for item in expected
    }
    assert all(item["description"] for item in actual)


@pytest.mark.parametrize("sort_option", PRODUCT_DATA["sort_options"], ids=lambda option: option["id"])
def test_ui_005_sort_by_price(authenticated_inventory, sort_option):
    before = authenticated_inventory.products()
    authenticated_inventory.sort_by(sort_option["value"])
    after = authenticated_inventory.products()
    prices = [item["price"] for item in after]
    assert prices == sorted(prices, reverse=sort_option["descending"])
    assert len(after) == len(before)
    assert {item["name"]: item["price"] for item in after} == {
        item["name"]: item["price"] for item in before
    }
