import logging
from decimal import Decimal

from selenium.webdriver.common.by import By

from pages.base_page import BasePage

logger = logging.getLogger(__name__)


class CheckoutPage(BasePage):
    _FIRST_NAME = (By.CSS_SELECTOR, '[data-test="firstName"]')
    _LAST_NAME = (By.CSS_SELECTOR, '[data-test="lastName"]')
    _POSTAL_CODE = (By.CSS_SELECTOR, '[data-test="postalCode"]')
    _CONTINUE = (By.CSS_SELECTOR, '[data-test="continue"]')
    _OVERVIEW = (By.CSS_SELECTOR, '[data-test="checkout-summary-container"]')
    _FINISH = (By.CSS_SELECTOR, '[data-test="finish"]')
    _CONFIRMATION = (By.CSS_SELECTOR, '[data-test="complete-header"]')

    def wait_information(self):
        self.visible(self._FIRST_NAME)
        return self

    def fill_information(self, first_name: str, last_name: str, postal_code: str) -> None:
        logger.info("Completing checkout information")
        self.fill(self._FIRST_NAME, first_name)
        self.fill(self._LAST_NAME, last_name)
        self.fill(self._POSTAL_CODE, postal_code)

    def continue_to_overview(self) -> None:
        logger.info("Reviewing checkout order")
        self.click(self._CONTINUE)
        self.visible(self._OVERVIEW)

    def order_items(self) -> list[dict]:
        self.visible(self._OVERVIEW)
        return self.read_cart_items()

    def totals(self) -> dict[str, Decimal]:
        totals = {}
        for name in ("subtotal", "tax", "total"):
            text = self.visible((By.CSS_SELECTOR, f'[data-test="{name}-label"]')).text
            totals[name] = Decimal(text.split("$")[1])
        return totals

    def finish(self) -> None:
        logger.info("Finishing checkout")
        self.click(self._FINISH)
        self.visible(self._CONFIRMATION)

    def confirmation(self) -> str:
        return self.visible(self._CONFIRMATION).text
