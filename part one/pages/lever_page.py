from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webelement import WebElement

from config.config import LEVER_QA_URL, LONG_TIMEOUT
from pages.base_page import BasePage


class LeverPage(BasePage):
    POSTINGS = (By.CSS_SELECTOR, ".posting")
    POSTING_NAME = (By.CSS_SELECTOR, "[data-qa='posting-name']")
    POSTING_LOCATION = (By.CSS_SELECTOR, ".sort-by-location")
    DEPARTMENT_TITLE = (By.CSS_SELECTOR, ".posting-category-title")
    APPLY_BUTTON = (By.CSS_SELECTOR, ".posting-btn-submit")
    APPLICATION_HEADLINE = (By.CSS_SELECTOR, ".posting-headline")

    def open_qa_page(self):
        self.open(LEVER_QA_URL)

    def verify_on_quality_assurance_lever_url(self, timeout: int = LONG_TIMEOUT):
        self.wait_for_url_contains("jobs.lever.co", timeout)

    def get_postings(self) -> list[WebElement]:
        return self.find_all(self.POSTINGS, timeout=LONG_TIMEOUT)

    def get_posting_name(self, posting: WebElement) -> str:
        return posting.find_element(*self.POSTING_NAME).text

    def get_posting_location(self, posting: WebElement) -> str:
        return posting.find_element(*self.POSTING_LOCATION).text

    def get_department_title(self) -> str:
        return self.find_visible(self.DEPARTMENT_TITLE).text

    def click_apply(self, posting: WebElement):
        apply_btn = posting.find_element(*self.APPLY_BUTTON)
        apply_btn.click()

    def verify_on_application_form(self, timeout: int = LONG_TIMEOUT):
        self.find_visible(self.APPLICATION_HEADLINE, timeout)
