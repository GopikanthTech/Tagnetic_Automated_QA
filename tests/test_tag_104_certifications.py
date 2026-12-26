"""TAG-104: Certifications Standards Fallback & Certificate Viewer Modal."""

import json
import re

import pytest
from playwright.sync_api import Page, expect

from conftest import skip_intro


@pytest.mark.functional
def test_tag_104_certifications_standards_fallback(page: Page, base_url: str) -> None:
    """When no certificates are published, quality standards and CTA render."""
    skip_intro(page)
    page.route(
        "**/api/certifications",
        lambda route: route.fulfill(
            status=200,
            content_type="application/json",
            body="[]",
        ),
    )
    page.goto(f"{base_url}/certifications", wait_until="networkidle")

    expect(page.get_by_role("heading", level=1)).to_contain_text(
        re.compile(r"Quality you can verify", re.IGNORECASE)
    )
    for std in ["Print checked", "Scan verified", "Material matched"]:
        expect(page.get_by_text(std)).to_be_visible()

    cta = page.get_by_role("link", name=re.compile(r"Ask our team", re.IGNORECASE))
    expect(cta).to_have_attribute("href", "/contact")


@pytest.mark.functional
def test_tag_104_certificate_modal_open_and_escape_close(page: Page, base_url: str) -> None:
    """Published certificate card opens accessible dialog and closes on Escape."""
    skip_intro(page)
    mock_certs = [
        {
            "id": "cert-qa-1",
            "title": "ISO 9001:2015",
            "issuer": "TUV",
            "number": "ISO-TEST-001",
            "issued": "2025-01",
            "expires": "2028-01",
            "description": "Mocked certificate for QA modal testing.",
            "image": "",
            "file": "",
            "published": True,
        }
    ]
    page.route(
        "**/api/certifications",
        lambda route: route.fulfill(
            status=200,
            content_type="application/json",
            body=json.dumps(mock_certs),
        ),
    )
    page.goto(f"{base_url}/certifications", wait_until="networkidle")

    page.get_by_role("button", name=re.compile(r"ISO 9001:2015")).click()
    dialog = page.get_by_role("dialog", name="ISO 9001:2015")
    expect(dialog).to_be_visible()
    expect(dialog.get_by_text("ISO-TEST-001")).to_be_visible()

    page.keyboard.press("Escape")
    expect(dialog).to_be_hidden()
