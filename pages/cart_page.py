import logging

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from pages.base_page import BasePage
from pages.checkout_page import CheckoutPage

logger = logging.getLogger(__name__)


class CartPage(BasePage):
    _LIST = (By.CSS_SELECTOR, '[data-test="cart-list"]')
    _CHECKOUT = (By.CSS_SELECTOR, '[data-test="checkout"]')

    def wait_loaded(self):
        self.visible(self._LIST)
        return self

    def items(self) -> list[dict]:
        self.wait_loaded()
        return self.read_cart_items()

    def remove_product(self, slug: str) -> None:
        logger.info("Removing product from cart: %s", slug)
        locator = (By.CSS_SELECTOR, f'[data-test="remove-{slug}"]')
        self.click(locator)
        self.wait.until(EC.invisibility_of_element_located(locator))

    def start_checkout(self) -> CheckoutPage:
        logger.info("Starting checkout")
        self.click(self._CHECKOUT)
        return CheckoutPage(self.driver).wait_information()
