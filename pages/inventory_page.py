import logging
from decimal import Decimal

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select

from pages.base_page import BasePage
from pages.cart_page import CartPage

logger = logging.getLogger(__name__)


class InventoryPage(BasePage):
    _CONTAINER = (By.CSS_SELECTOR, '[data-test="inventory-container"]')
    _SORT = (By.CSS_SELECTOR, '[data-test="product-sort-container"]')
    _ACTIVE_SORT = (By.CSS_SELECTOR, '[data-test="active-option"]')
    _CART = (By.CSS_SELECTOR, '[data-test="shopping-cart-link"]')
    _BADGE = (By.CSS_SELECTOR, '[data-test="shopping-cart-badge"]')

    def wait_loaded(self):
        self.visible(self._CONTAINER)
        return self

    def is_loaded(self) -> bool:
        return any(element.is_displayed() for element in self.driver.find_elements(*self._CONTAINER))

    def products(self) -> list[dict]:
        self.wait_loaded()
        return [
            {
                "name": row.find_element(By.CSS_SELECTOR, '[data-test="inventory-item-name"]').text,
                "price": Decimal(
                    row.find_element(By.CSS_SELECTOR, '[data-test="inventory-item-price"]').text.removeprefix("$")
                ),
                "description": row.find_element(By.CSS_SELECTOR, '[data-test="inventory-item-desc"]').text,
            }
            for row in self.driver.find_elements(By.CSS_SELECTOR, '[data-test="inventory-item"]')
        ]

    def sort_by(self, value: str) -> None:
        logger.info("Sorting products: %s", value)
        select = Select(self.visible(self._SORT))
        label = next(option.text for option in select.options if option.get_attribute("value") == value)
        select.select_by_value(value)
        self.wait.until(EC.text_to_be_present_in_element(self._ACTIVE_SORT, label))

    def add_product(self, slug: str) -> None:
        logger.info("Adding product to cart: %s", slug)
        self.click((By.CSS_SELECTOR, f'[data-test="add-to-cart-{slug}"]'))
        self.visible((By.CSS_SELECTOR, f'[data-test="remove-{slug}"]'))
        self.visible(self._BADGE)

    def open_cart(self) -> CartPage:
        logger.info("Opening cart")
        self.click(self._CART)
        return CartPage(self.driver).wait_loaded()
