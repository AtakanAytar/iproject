from selenium.webdriver.common.by import By

from config.config import BASE_URL
from pages.base_page import BasePage


class HomePage(BasePage):
    HEADER = (By.CSS_SELECTOR, ".header-menu")
    HERO_SECTION = (By.CSS_SELECTOR, ".homepage-hero-wrapper")
    HEADER_TOP_SECTION = (By.CSS_SELECTOR, ".header-top-menu")
    HEADER_LOGO = (By.CSS_SELECTOR, ".header-logo")
    FOOTER = (By.CSS_SELECTOR, ".footer-main")
    CAPABILITIES_SECTION = (By.CSS_SELECTOR, ".homepage-capabilities-main")
    CALL_TO_ACTION_SECTION = (By.CSS_SELECTOR, ".homepage-call-to-action")

    def open_home(self):
        self.open(BASE_URL)

    def wait_until_header_displayed(self):
        self.wait_until_displayed(self.HEADER)

    def wait_until_hero_displayed(self):
        self.wait_until_displayed(self.HERO_SECTION)

    def wait_until_header_top_displayed(self):
        self.wait_until_displayed(self.HEADER_TOP_SECTION)

    def wait_until_footer_displayed(self):
        self.scroll_to_element(self.FOOTER)
        self.wait_until_displayed(self.FOOTER)

    def wait_until_capabilities_section_displayed(self):
        self.scroll_to_element(self.CAPABILITIES_SECTION)
        self.wait_until_displayed(self.CAPABILITIES_SECTION)

    def wait_until_call_to_action_section_displayed(self):
        self.scroll_to_element(self.CALL_TO_ACTION_SECTION)
        self.wait_until_displayed(self.CALL_TO_ACTION_SECTION)

    def wait_until_header_logo_displayed(self):
        self.wait_until_displayed(self.HEADER_LOGO)
