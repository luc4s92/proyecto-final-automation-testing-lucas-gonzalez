from decimal import Decimal

import pytest

pytestmark = pytest.mark.ui


def test_ui_008_successful_checkout(authenticated_inventory, product, data_loader):
    authenticated_inventory.add_product(product["slug"])
    checkout = authenticated_inventory.open_cart().start_checkout()
    customer = data_loader("data/checkout.json")
    checkout.fill_information(customer["first_name"], customer["last_name"], customer["postal_code"])
    checkout.continue_to_overview()
    assert checkout.order_items() == [
        {"name": product["name"], "price": Decimal(product["price"]), "quantity": 1}
    ]
    totals = checkout.totals()
    assert totals["subtotal"] == Decimal(product["price"])
    assert totals["tax"] >= 0
    assert totals["total"] == totals["subtotal"] + totals["tax"]
    checkout.finish()
    assert checkout.confirmation() == "Thank you for your order!"
    assert checkout.current_url.endswith("/checkout-complete.html")
