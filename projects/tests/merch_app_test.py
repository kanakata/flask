import re
from playwright.sync_api import Page, expect

def test_has_title(page: Page) -> None:
    page.goto("http://localhost:5000")
    expect(page).to_have_title(re.compile("Catalog - STUDIO MERCH"))

def test_navigation_to_cart(page: Page) -> None:
    page.goto("http://localhost:5000")
    page.get_by_role("link", name="Cart").click()
    expect(page).to_have_url(re.compile("http://localhost:5000/cart"))
    
def test_quick_add_to_cart(page: Page) -> None:
    page.goto("http://localhost:5000")
    page.get_by_role("button", name="Add to Cart").first.click()
    page.wait_for_timeout(1000)
    cart_count = page.evaluate("() => window.localStorage.getItem('cartCount')")
    assert cart_count == "1"