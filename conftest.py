"""Shared pytest-playwright fixtures for TAGNETIC Automated QA."""

import os
import pytest
from playwright.sync_api import Page

DEFAULT_BASE_URL = "https://tagnetic-website.gopikanth-tech.workers.dev"


@pytest.fixture(scope="session")
def base_url() -> str:
    """Target environment URL (override with BASE_URL env var or --base-url)."""
    return os.getenv("BASE_URL", DEFAULT_BASE_URL).rstrip("/")


def skip_intro(page: Page) -> None:
    """Dismiss or bypass the one-time first-visit intro overlay."""
    page.add_init_script("window.sessionStorage.setItem('tg_intro_seen', '1');")


@pytest.fixture
def app_page(page: Page, base_url: str) -> Page:
    """Open the target site with intro bypassed and a clean default viewport."""
    skip_intro(page)
    page.goto(base_url, wait_until="domcontentloaded")
    return page
