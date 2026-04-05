from pages.home_page import HomePage
from pages.lever_page import LeverPage
from pages.open_positions_page import OpenPositionsPage


class TestInsiderCareers:

    def test_home_page_is_opened(self, driver):
        """Test 1: Verify Insider home page loads with key sections."""
        home = HomePage(driver)
        home.open_home()
        home.accept_cookies()
        home.wait_until_header_displayed()
        home.wait_until_hero_displayed()
        home.wait_until_header_top_displayed()
        home.wait_until_footer_displayed()
        home.wait_until_capabilities_section_displayed()
        home.wait_until_call_to_action_section_displayed()
        home.wait_until_header_logo_displayed()

    def test_qa_department_redirects_to_lever(self, driver):
        """Test 2: Open positions page, click QA department and verify redirect to Lever."""
        positions = OpenPositionsPage(driver)
        positions.open_positions()
        positions.accept_cookies()
        positions.click_see_more_button()
        positions.wait_until_job_list_displayed()
        positions.wait_until_department_cards_are_displayed()

        positions.click_qa_department_link()

        lever = LeverPage(driver)
        lever.verify_on_quality_assurance_lever_url()
        assert "jobs.lever.co" in driver.current_url, (
            f"Expected jobs.lever.co in URL, got: {driver.current_url}"
        )

    def test_department_cards_have_content(self, driver):
        """Test 3: Validate each department card has a title, description, and positions link."""
        positions = OpenPositionsPage(driver)
        positions.open_positions()
        positions.accept_cookies()
        positions.click_see_more_button()
        positions.wait_until_job_list_displayed()
        positions.wait_until_department_cards_are_displayed()

        cards = positions.get_department_cards()
        assert len(cards) > 0, "No department cards found"

        for card in cards:
            title = positions.get_department_title(card)
            description = positions.get_department_description(card)
            link_text = positions.get_department_link_text(card)
            dept_name = positions.get_department_name(card)

            assert title, f"Department card missing title (data-department={dept_name})"
            assert description, f"Department card missing description: {title}"
            assert "Open Position" in link_text, (
                f"Department link does not mention Open Position(s): {link_text}"
            )

    def test_qa_jobs_content_and_apply(self, driver):
        """Test 4: Navigate from careers page to Lever QA page, validate job content, click Apply.

        Navigates via: Careers -> See More -> QA Department link -> Lever QA page.
        Does NOT pre-filter by location — asserts Istanbul for all jobs so that
        any non-Istanbul QA posting is caught as a legitimate failure.
        """
        # Navigate to Lever QA page through the careers page
        positions = OpenPositionsPage(driver)
        positions.open_positions()
        positions.accept_cookies()
        positions.click_see_more_button()
        positions.wait_until_job_list_displayed()
        positions.wait_until_department_cards_are_displayed()
        positions.click_qa_department_link()

        lever = LeverPage(driver)
        lever.verify_on_quality_assurance_lever_url()

        # Verify department heading
        dept_title = lever.get_department_title()
        assert "quality assurance" in dept_title.lower(), (
            f"Department title does not contain Quality Assurance: {dept_title}"
        )

        # Verify each job posting has correct Position, Department, and Location
        postings = lever.get_postings()
        assert len(postings) > 0, "No QA job postings found on Lever"

        for posting in postings:
            name = lever.get_posting_name(posting)
            location = lever.get_posting_location(posting)

            assert "quality assurance" in name.lower() or "qa" in name.lower(), (
                f"Position does not contain Quality Assurance: {name}"
            )
            # All QA positions are expected to be in Istanbul, Turkey.
            # If this fails, a QA role has been posted in another location
            # and should be reviewed with the hiring team.
            assert "istanbul" in location.lower(), (
                f"Location does not contain Istanbul, Turkey: {location}"
            )

        # Click Apply on the first posting and verify it leads to the Lever application form
        lever.click_apply(postings[0])
        lever.verify_on_application_form()
