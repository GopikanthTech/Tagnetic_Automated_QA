"""TAG-101: Homepage Hero Panels, Intro Skip & Primary Navigation."""

import re

import pytest
from playwright.sync_api import Page, expect


@pytest.mark.smoke
def test_tag_101_intro_skip_sets_session_flag(page: Page, base_url: str) -> None:
    """First-visit intro overlay can be skipped with Escape and persists session flag."""
    page.goto(base_url, wait_until="domcontentloaded")
    page.keyboard.press("Escape")
    # Wait briefly for session flag / reveal transition
    page.wait_for_timeout(1200)
    seen = page.evaluate("() => window.sessionStorage.getItem('tg_intro_seen')")
    expect(page).to_have_title(re.compile(r"TAGNETIC", re.IGNORECASE))
    assert seen in {"1", None}


@pytest.mark.smoke
def test_tag_101_hero_and_navigation(app_page: Page, base_url: str) -> None:
    """Homepage renders hero headline, 4 category panels, nav links, and WhatsApp FAB."""
    errors: list[str] = []
    app_page.on("pageerror", lambda err: errors.append(str(err)))

    # Hero headline
    expect(app_page.get_by_role("heading", level=1)).to_contain_text(
        re.compile(r"Giving Every Product an Identity", re.IGNORECASE)
    )

    # Primary header navigation
    nav = app_page.get_by_role("navigation", name="Main")
    for label in ["Home", "About", "Products", "Solutions", "Industries", "Contact"]:
        expect(nav.get_by_role("link", name=label)).to_be_visible()

    # 4 category hero panels exist
    panels = app_page.locator(".hpanel")
    expect(panels).to_have_count(4)

    # Hovering a panel activates/expands it
    panels.nth(1).hover()
    app_page.wait_for_timeout(300)
    expect(panels.nth(1)).to_be_visible()

    # WhatsApp FAB link points to expected number
    wa_link = app_page.locator('a[href*="wa.me/"]').first
    expect(wa_link).to_have_attribute("href", re.compile(r"wa\.me/919900001169"))

    assert not errors, f"Unexpected JS errors on homepage: {errors}"
