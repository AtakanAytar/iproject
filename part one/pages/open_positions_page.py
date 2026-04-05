from selenium.common.exceptions import ElementClickInterceptedException
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support.ui import WebDriverWait

from config.config import LONG_TIMEOUT, OPEN_POSITIONS_URL
from pages.base_page import BasePage


class OpenPositionsPage(BasePage):
    SEE_MORE_BUTTON = (By.CSS_SELECTOR, ".inso-btn.see-more")
    OPEN_ROLES = (By.ID, "open-roles")
    DEPARTMENT_CARDS = (By.CSS_SELECTOR, "#open-roles .insiderone-icon-cards-grid-item")
    QA_DEPARTMENT_LINK = (By.CSS_SELECTOR, "[data-department='Quality Assurance'] a")
    DEPARTMENT_TITLE = (By.CSS_SELECTOR, ".insiderone-icon-cards-grid-item-title h3")
    DEPARTMENT_DESCRIPTION = (By.CSS_SELECTOR, ".insiderone-icon-cards-grid-item-description p")
    DEPARTMENT_LINK = (By.CSS_SELECTOR, "a.insiderone-icon-cards-grid-item-btn")

    def open_positions(self):
        self.open(OPEN_POSITIONS_URL)

    def wait_until_job_list_displayed(self):
        self.wait_until_displayed(self.OPEN_ROLES, timeout=LONG_TIMEOUT)

    def wait_until_department_cards_are_displayed(self):
        self.find_all(self.DEPARTMENT_CARDS, timeout=LONG_TIMEOUT)
        # Wait for JS to populate the link hrefs (page initially renders href="#")
        WebDriverWait(self.driver, LONG_TIMEOUT).until(
            lambda d: any(
                "lever.co" in a.get_attribute("href")
                for a in d.find_elements(*self.DEPARTMENT_LINK)
            )
        )

    def click_see_more_button(self):
        self.wait_until_displayed(self.SEE_MORE_BUTTON)
        try:
            self.click(self.SEE_MORE_BUTTON)
        except ElementClickInterceptedException:
            elem = self.scroll_to_element(self.SEE_MORE_BUTTON)
            self.driver.execute_script("arguments[0].click();", elem)

    def wait_for_qa_link_ready(self):
        """Wait until the QA department link href is populated with a Lever URL."""
        WebDriverWait(self.driver, LONG_TIMEOUT).until(
            lambda d: "lever.co" in d.find_element(*self.QA_DEPARTMENT_LINK).get_attribute("href")
        )

    def get_qa_department_link_href(self) -> str:
        self.wait_for_qa_link_ready()
        link = self.find(self.QA_DEPARTMENT_LINK, timeout=LONG_TIMEOUT)
        return link.get_attribute("href")

    def click_qa_department_link(self):
        self.wait_for_qa_link_ready()
        link = self.find(self.QA_DEPARTMENT_LINK, timeout=LONG_TIMEOUT)
        href = link.get_attribute("href")
        self.driver.get(href)

    def get_department_cards(self) -> list[WebElement]:
        return self.find_all(self.DEPARTMENT_CARDS, timeout=LONG_TIMEOUT)

    def get_department_title(self, card: WebElement) -> str:
        return card.find_element(*self.DEPARTMENT_TITLE).text

    def get_department_description(self, card: WebElement) -> str:
        return card.find_element(*self.DEPARTMENT_DESCRIPTION).text

    def get_department_link_text(self, card: WebElement) -> str:
        return card.find_element(*self.DEPARTMENT_LINK).text

    def get_department_name(self, card: WebElement) -> str:
        return card.get_attribute("data-department")

    def get_department_link_href(self, card: WebElement) -> str:
        link = card.find_element(*self.DEPARTMENT_LINK)
        return link.get_attribute("href")

    def click_department_link(self, card: WebElement):
        href = self.get_department_link_href(card)
        self.driver.get(href)
