"""Optional browser smoke test (requires Playwright and Chromium; not required to run app)."""
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True,args=["--no-sandbox"])
    page=browser.new_page(viewport={"width":1440,"height":1000},accept_downloads=True)
    errors=[]
    page.on("pageerror",lambda e:errors.append(str(e)))
    page.goto((ROOT/"index.html").as_uri())
    assert page.locator("#kCount").inner_text()=="180"
    assert "SYNTHETIC DEMONSTRATION" in page.locator("#notice").inner_text()
    page.locator("#search").fill("DEMO-001")
    assert page.locator("#kCount").inner_text()=="1"
    page.locator("#clear").click()
    assert page.locator("#kCount").inner_text()=="180"
    page.locator("#next").click()
    assert "13–24" in page.locator("#pageInfo").inner_text()
    page.locator("#prev").click()
    assert "1–12" in page.locator("#pageInfo").inner_text()
    with page.expect_download() as dl:
        page.locator("#download").click()
    assert dl.value.suggested_filename=="SYNTHETIC_demo_awards.csv"
    page.locator("#file").set_input_files(str(ROOT/"data/demo.json"))
    assert page.locator("#kCount").inner_text()=="180"
    page.screenshot(path="/tmp/openalex-dashboard-preview.png",full_page=True)
    page.set_viewport_size({"width":390,"height":844})
    page.screenshot(path="/tmp/openalex-dashboard-mobile.png",full_page=True)
    assert page.evaluate("document.documentElement.scrollWidth === document.documentElement.clientWidth"),"Mobile horizontal overflow"
    assert not errors,errors
    browser.close()
    print("Dashboard passed: rendering, filters, pagination, export, import and mobile overflow checks.")
