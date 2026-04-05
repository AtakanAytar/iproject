from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from config.config import TIMEOUT


class BasePage:
    def __init__(self, driver: WebDriver):
        self.driver = driver
        self.wait = WebDriverWait(driver, TIMEOUT)

    def open(self, url: str):
        self.driver.get(url)

    def find(self, locator: tuple, timeout: int = TIMEOUT) -> WebElement:
        return WebDriverWait(self.driver, timeout).until(
            EC.presence_of_element_located(locator)
        )

    def find_visible(self, locator: tuple, timeout: int = TIMEOUT) -> WebElement:
        return WebDriverWait(self.driver, timeout).until(
            EC.visibility_of_element_located(locator)
        )

    def find_all(self, locator: tuple, timeout: int = TIMEOUT) -> list[WebElement]:
        WebDriverWait(self.driver, timeout).until(
            EC.presence_of_element_located(locator)
        )
        return self.driver.find_elements(*locator)

    def click(self, locator: tuple, timeout: int = TIMEOUT):
        WebDriverWait(self.driver, timeout).until(
            EC.element_to_be_clickable(locator)
        ).click()

    def js_click(self, locator: tuple, timeout: int = TIMEOUT):
        element = self.find(locator, timeout)
        self.driver.execute_script("arguments[0].click();", element)

    def wait_until_displayed(self, locator: tuple, timeout: int = TIMEOUT) -> WebElement:
        return self.find_visible(locator, timeout)

    def scroll_to_element(self, locator: tuple, timeout: int = TIMEOUT):
        element = self.find(locator, timeout)
        self.driver.execute_script(
            "arguments[0].scrollIntoView({block: 'center'});", element
        )
        return element

    def hover(self, element: WebElement):
        ActionChains(self.driver).move_to_element(element).perform()

    def wait_for_url_contains(self, text: str, timeout: int = TIMEOUT):
        WebDriverWait(self.driver, timeout).until(EC.url_contains(text))

    def switch_to_new_window(self, original_handle: str, timeout: int = TIMEOUT):
        WebDriverWait(self.driver, timeout).until(
            lambda d: len(d.window_handles) > 1
        )
        for handle in self.driver.window_handles:
            if handle != original_handle:
                self.driver.switch_to.window(handle)
                return

    def accept_cookies(self):
        try:
            cookie_btn = WebDriverWait(self.driver, 5).until(
                EC.element_to_be_clickable((By.ID, "wt-cli-accept-all-btn"))
            )
            cookie_btn.click()
        except Exception:
            pass
