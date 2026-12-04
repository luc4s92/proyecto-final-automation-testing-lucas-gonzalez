import logging

from selenium.webdriver.common.by import By

from pages.base_page import BasePage
from utils.config import UI_BASE_URL

logger = logging.getLogger(__name__)


class LoginPage(BasePage):
    _USERNAME = (By.CSS_SELECTOR, '[data-test="username"]')
    _PASSWORD = (By.CSS_SELECTOR, '[data-test="password"]')
    _LOGIN = (By.CSS_SELECTOR, '[data-test="login-button"]')
    _ERROR = (By.CSS_SELECTOR, '[data-test="error"]')

    def open(self):
        logger.info("Opening login page")
        self.driver.get(UI_BASE_URL)
        self.visible(self._USERNAME)
        return self

    def login(self, username: str, password: str) -> None:
        logger.info("Submitting login")
        self.fill(self._USERNAME, username)
        self.fill(self._PASSWORD, password)
        self.click(self._LOGIN)

    def error_message(self) -> str:
        return self.visible(self._ERROR).text

    def is_loaded(self) -> bool:
        return any(element.is_displayed() for element in self.driver.find_elements(*self._LOGIN))
