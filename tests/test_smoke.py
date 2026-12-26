"""Starter smoke test for TAGNETIC website."""

import re

import pytest
from playwright.sync_api import Page, expect


@pytest.mark.smoke
def test_homepage_loads(app_page: Page) -> None:
    """Verify the homepage loads with the TAGNETIC title and navigation."""
    expect(app_page).to_have_title(re.compile(r"TAGNETIC", re.IGNORECASE))
    expect(app_page.get_by_role("link", name="Products").first).to_be_visible()
    expect(app_page.get_by_role("link", name="Contact").first).to_be_visible()
