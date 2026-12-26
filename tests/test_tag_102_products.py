"""TAG-102: Product Categories, Filter Chips, Legacy Alias Redirect & Detail Page."""

import re

import pytest
from playwright.sync_api import Page, expect

from conftest import skip_intro


@pytest.mark.functional
def test_tag_102_categories_and_chip_filter(page: Page, base_url: str) -> None:
    """Products page shows 4 categories and filters labels via category chip."""
    skip_intro(page)
    page.goto(f"{base_url}/products", wait_until="networkidle")

    # All 4 category cards visible
    cards = page.locator(".catcard")
    expect(cards).to_have_count(4)

    # Filter by Security Labels chip
    chip = page.get_by_role("tab", name=re.compile(r"Security Labels", re.IGNORECASE))
    chip.click()
    expect(chip).to_have_attribute("aria-selected", "true")
    expect(page.get_by_text("Tamper-Evident Security Labels").first).to_be_visible()


@pytest.mark.functional
def test_tag_102_legacy_query_alias_redirects(page: Page, base_url: str) -> None:
    """Legacy ?cat=Track%20%26%20Trace redirects cleanly to ?cat=track-and-trace."""
    skip_intro(page)
    page.goto(f"{base_url}/products?cat=Track%20%26%20Trace", wait_until="networkidle")
    expect(page).to_have_url(re.compile(r"/products\?cat=track-and-trace"))


@pytest.mark.functional
def test_tag_102_industry_filter_and_product_detail(page: Page, base_url: str) -> None:
    """Industry filter shows Pharma products and product detail page renders VOID features."""
    skip_intro(page)
    page.goto(f"{base_url}/products?industry=pharma", wait_until="networkidle")
    expect(page.get_by_text("Pharma & Industrial").first).to_be_visible()
    expect(page.get_by_text("Pharma Labels").first).to_be_visible()

    page.goto(
        f"{base_url}/products/tamper-evident-security-labels",
        wait_until="networkidle",
    )
    expect(page.get_by_role("heading", level=1)).to_contain_text(
        re.compile(r"Tamper-Evident Security Labels", re.IGNORECASE)
    )
    expect(page.get_by_text(re.compile(r"VOID", re.IGNORECASE)).first).to_be_visible()
