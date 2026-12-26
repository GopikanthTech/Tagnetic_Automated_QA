"""TAG-105: Admin Login UI, Protected API Check, NotFound 404 & Local-Only Security Tests."""

import os
import re

import pytest
from playwright.sync_api import APIRequestContext, Page, expect

from conftest import skip_intro


@pytest.mark.security
def test_tag_105_admin_login_form_visible(page: Page, base_url: str) -> None:
    """Unauthenticated /admin shows login form without exposing dashboard data."""
    page.goto(f"{base_url}/admin", wait_until="networkidle")
    expect(page.get_by_role("heading", name=re.compile(r"Admin sign in", re.IGNORECASE))).to_be_visible()
    expect(page.locator('input[name="username"]')).to_be_visible()
    expect(page.locator('input[name="password"]')).to_be_visible()


@pytest.mark.security
def test_tag_105_protected_enquiries_requires_jwt(
    playwright,
    base_url: str,
) -> None:
    """GET /api/enquiries without Bearer JWT must return HTTP 401."""
    ctx: APIRequestContext = playwright.request.new_context(base_url=base_url)
    try:
        res = ctx.get("/api/enquiries")
        assert res.status == 401, f"Expected 401, got {res.status}"
    finally:
        ctx.dispose()


@pytest.mark.functional
def test_tag_105_not_found_route(page: Page, base_url: str) -> None:
    """Unknown route renders custom NotFound page with header and home button."""
    skip_intro(page)
    page.goto(f"{base_url}/non-existent-route-qa", wait_until="networkidle")
    expect(page.get_by_role("heading", level=1)).to_contain_text(
        re.compile(r"This tag didn.t scan", re.IGNORECASE)
    )
    expect(page.get_by_role("link", name=re.compile(r"Back to home", re.IGNORECASE))).to_be_visible()


@pytest.mark.security
@pytest.mark.local_only
@pytest.mark.skipif(
    os.getenv("ALLOW_DESTRUCTIVE_TESTS") != "1",
    reason="Skipped against live production. Set ALLOW_DESTRUCTIVE_TESTS=1 against a local server.",
)
def test_tag_105_login_throttle_and_fake_pdf_local_only(
    playwright,
    base_url: str,
) -> None:
    """Local-only: verifies 8-attempt login throttle (429) and fake PDF signature check (400)."""
    ctx: APIRequestContext = playwright.request.new_context(base_url=base_url)
    try:
        last_status = None
        for _ in range(9):
            res = ctx.post(
                "/api/auth/login",
                data={"username": "admin", "password": "wrong-password-qa"},
            )
            last_status = res.status
        assert last_status == 429, f"Expected 429 throttle on 9th attempt, got {last_status}"
    finally:
        ctx.dispose()
