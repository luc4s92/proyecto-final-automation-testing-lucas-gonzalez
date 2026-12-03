from decimal import Decimal

from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from utils.config import UI_WAIT_SECONDS


class BasePage:
    def __init__(self, driver: WebDriver):
        self.driver = driver
        self.wait = WebDriverWait(driver, UI_WAIT_SECONDS)

    @property
    def current_url(self) -> str:
        return self.driver.current_url

    def visible(self, locator):
        return self.wait.until(EC.visibility_of_element_located(locator))

    def click(self, locator) -> None:
        self.wait.until(EC.element_to_be_clickable(locator)).click()

    def fill(self, locator, value: str) -> None:
        element = self.visible(locator)
        element.clear()
        element.send_keys(value)

    def cart_count(self) -> int:
        badges = self.driver.find_elements(By.CSS_SELECTOR, '[data-test="shopping-cart-badge"]')
        return int(badges[0].text) if badges else 0

    def read_cart_items(self) -> list[dict]:
        # Cart and checkout overview share the same item markup.
        return [
            {
                "name": row.find_element(By.CSS_SELECTOR, '[data-test="inventory-item-name"]').text,
                "price": Decimal(
                    row.find_element(By.CSS_SELECTOR, '[data-test="inventory-item-price"]').text.removeprefix("$")
                ),
                "quantity": int(row.find_element(By.CSS_SELECTOR, '[data-test="item-quantity"]').text),
            }
            for row in self.driver.find_elements(By.CSS_SELECTOR, '[data-test="inventory-item"]')
        ]
