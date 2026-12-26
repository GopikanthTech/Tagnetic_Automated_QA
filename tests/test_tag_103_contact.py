"""TAG-103: Contact Enquiry Form Validation, Submission & Honeypot (mocked API)."""

import json
import re

import pytest
from playwright.sync_api import Page, expect

from conftest import skip_intro


@pytest.mark.functional
def test_tag_103_contact_details_and_product_prefill(page: Page, base_url: str) -> None:
    """Contact page displays company details and pre-fills ?product query parameter."""
    skip_intro(page)
    page.goto(f"{base_url}/contact?product=Pharma%20Labels", wait_until="networkidle")

    expect(page.get_by_text("+91 99000 01169").first).to_be_visible()
    expect(page.get_by_text("info@tagneticindia.com").first).to_be_visible()
    expect(page.get_by_text(re.compile(r"Bengaluru", re.IGNORECASE)).first).to_be_visible()
    expect(page.locator('input[name="product"]')).to_have_value("Pharma Labels")


@pytest.mark.validation
def test_tag_103_contact_validation_error_displayed(page: Page, base_url: str) -> None:
    """Missing email/phone returns 400 error message without polluting live DB."""
    skip_intro(page)

    # Intercept POST so no test enquiry is saved into the live production database.
    def handle_enquiry(route):
        body = json.loads(route.request.post_data or "{}")
        if not body.get("email") and not body.get("phone"):
            route.fulfill(
                status=400,
                content_type="application/json",
                body=json.dumps(
                    {"error": "Please share your name, a way to reach you, and a message."}
                ),
            )
            return
        route.fulfill(
            status=201,
            content_type="application/json",
            body=json.dumps({"ok": True}),
        )

    page.route("**/api/enquiries", handle_enquiry)
    page.goto(f"{base_url}/contact", wait_until="networkidle")

    page.locator('input[name="name"]').fill("QA Tester")
    page.locator('textarea[name="message"]').fill("Requesting sample roll details.")
    page.get_by_role("button", name=re.compile(r"Send enquiry", re.IGNORECASE)).click()

    expect(page.get_by_role("alert")).to_contain_text(
        "Please share your name, a way to reach you, and a message."
    )


@pytest.mark.functional
def test_tag_103_valid_submission_shows_confirmation(page: Page, base_url: str) -> None:
    """Valid enquiry shows confirmation screen (POST mocked to protect production data)."""
    skip_intro(page)
    captured: list[dict] = []

    def handle_enquiry(route):
        captured.append(json.loads(route.request.post_data or "{}"))
        route.fulfill(
            status=201,
            content_type="application/json",
            body=json.dumps({"ok": True}),
        )

    page.route("**/api/enquiries", handle_enquiry)
    page.goto(f"{base_url}/contact", wait_until="networkidle")

    page.locator('input[name="name"]').fill("QA Tester")
    page.locator('input[name="company"]').fill("Test Corp")
    page.locator('input[name="email"]').fill("qa@example.com")
    page.locator('input[name="phone"]').fill("+91 99999 00000")
    page.locator('textarea[name="message"]').fill("Need a quote for Pharma labels.")
    page.get_by_role("button", name=re.compile(r"Send enquiry", re.IGNORECASE)).click()

    expect(page.get_by_role("heading", name=re.compile(r"Thanks", re.IGNORECASE))).to_be_visible()
    assert len(captured) == 1
    assert captured[0]["email"] == "qa@example.com"
    assert captured[0].get("website", "") == ""
