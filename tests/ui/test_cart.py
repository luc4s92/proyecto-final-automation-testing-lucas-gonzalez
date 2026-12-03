from decimal import Decimal

import pytest

pytestmark = pytest.mark.ui


def test_ui_006_add_product(authenticated_inventory, product):
    inventory = authenticated_inventory
    inventory.add_product(product["slug"])
    assert inventory.cart_count() == 1
    cart = inventory.open_cart()
    assert cart.items() == [
        {"name": product["name"], "price": Decimal(product["price"]), "quantity": 1}
    ]
    assert cart.cart_count() == 1


def test_ui_007_remove_product(authenticated_inventory, product):
    authenticated_inventory.add_product(product["slug"])
    cart = authenticated_inventory.open_cart()
    assert cart.cart_count() == 1
    assert [item["name"] for item in cart.items()] == [product["name"]]
    cart.remove_product(product["slug"])
    assert cart.items() == []
    assert cart.cart_count() == 0
