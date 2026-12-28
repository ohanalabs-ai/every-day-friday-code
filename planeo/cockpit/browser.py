"""Run Friday's browser edition in isolation. No cloud credentials or GitHub requests."""
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
import os
import subprocess
import shutil
import sys
import signal

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
NEO = "--neo4j" in sys.argv
OUT = HERE / "screens" if NEO else HERE / "screens-offline"


def smoke(page, url):
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.set_default_timeout(14000)
    origin = url.split("/?")[0]
    page.route("**/*", lambda r: r.continue_() if r.request.url.startswith((origin + "/", "blob:", "data:")) else r.abort())
    assert page.request.get(origin+"/api/planeo/evidence/vote").status != 200
    page.goto(url, wait_until="domcontentloaded")
    page.locator(".pc-root").wait_for()

    def click(name):
        page.get_by_role("button", name=name, exact=True).click()

    def shot(name):
        page.mouse.move(5, 5)
        page.evaluate("document.fonts.ready")
        page.wait_for_timeout(180)
        page.screenshot(path=OUT / (name + ".png"), animations="disabled")
        print(name, flush=True)

    shot("execution")
    for cloud in ["AWS", "Google", "Azure"]:
        expect(page.locator('.pc-seat [data-cloud="'+cloud+'"]')).to_have_count(1)
    switch = page.get_by_role("switch", name="Cloud overlays")
    switch.click()
    expect(page.locator(".pc-provider")).to_have_count(0)
    switch.click()
    click("Friday activity")
    expect(page.locator(".pc-panel")).to_contain_text("No matching roster")
    click("Delegation")
    shot("delegation")
    page.locator(".pc-menu",has_text="Task board").click()
    shot("board")
    click("CVE findings")
    shot("missing-evidence")
    page.locator('input[type=file]').set_input_files(HERE / "sample-trivy.json")
    expect(page.locator("tbody tr")).to_have_count(4)
    shot("cves")
    page.get_by_role("combobox").select_option("CRITICAL")
    expect(page.locator("tbody tr")).to_have_count(1)
    click("Memory")
    shot("observations")
    click("OKF")
    shot("okf")
    with page.expect_download() as info:
        page.get_by_text("Download draft").click()
    assert info.value.suggested_filename == "VOTE-18.md"
    click("Neo4j graph")
    expect(page.locator(".pc-vertex")).to_have_count(5)
    expect(page.locator(".pc-panel")).to_contain_text("Local Neo4j" if NEO else "Fixture")
    shot("neo4j")
    page.locator(".pc-vertex").last.locator("button").click()
    expect(page.locator(".pc-source")).to_contain_text("Node.js")
    page.route("**/api/planeo/evidence/vote", lambda r: r.fulfill(status=503,body="{}"))
    click("Reload graph")
    expect(page.get_by_role("alert")).to_contain_text("unavailable")
    expect(page.locator(".pc-vertex")).to_have_count(0)
    page.unroute("**/api/planeo/evidence/vote")
    click("Reload graph")
    expect(page.locator(".pc-vertex")).to_have_count(5)
    click("demo-presentation")
    click("Neo4j graph")
    expect(page.locator(".pc-panel")).to_contain_text("GitOps")
    expect(page.locator(".pc-panel")).not_to_contain_text("Redis")
    shot("boutique-graph")
    click("Human review")
    expect(page.get_by_text("Request review",exact=True)).to_have_count(0)
    click("Play replay")
    click("Pause")
    for _ in range(4):
        click("Step")
    click("Request review")
    reviewer=page.get_by_role("textbox", name="GitHub username to ask for a review")
    reviewer.fill("ShopPrincipal")
    click("Ask")
    expect(page.get_by_role("alert")).to_be_visible()
    reviewer.fill("demo-reviewer")
    click("Ask")
    expect(page.get_by_text("@demo-reviewer")).to_be_visible()
    shot("human-review")
    click("Request changes")
    expect(page.locator(".pc-review-body")).to_contain_text("Changes requested")
    click("Restart replay")
    click("Play replay")
    page.get_by_text("Request review",exact=True).wait_for(timeout=20000)
    click("Request review")
    reviewer.fill("demo-reviewer")
    click("Ask")
    click("Acknowledge")
    expect(page.locator(".pc-review-body")).to_contain_text("Acknowledged locally")
    click("demo-website")
    expect(page.locator(".pc-now")).to_have_text("Investigate")
    click("Customize views")
    shot("extensions")
    page.get_by_role("switch", name="Memory").click()
    expect(page.locator(".pc-menu",has_text="Memory")).to_have_count(0)
    page.get_by_role("switch", name="Memory").click()
    click("Memory")
    click("CVE findings")
    expect(page.locator("tbody tr")).to_have_count(0)
    for suffix,status in [("vote",200),("other",404),("vote?query=abc",404)]:
        path=origin+"/api/planeo/evidence/"+suffix
        assert page.request.get(path).status==status
    assert page.request.post(path).status!=200
    for header in ["x-friday-link","x-friday-machine","x-friday-via"]:
        assert page.request.get(origin+"/api/planeo/evidence/vote",headers={header:"phone"}).status==403
    assert not errors, errors
    print("PASS · local Friday",flush=True)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    r,w = os.pipe()
    app=subprocess.Popen(["node","--import","tsx","planeo/cockpit/run.mjs","--capture"]+(["--neo4j"] if NEO else []),
        cwd=ROOT,pass_fds=(w,),env={**os.environ,"PLANEO_CAPTURE_FD":str(w)})
    os.close(w)
    try:
        with os.fdopen(r) as pipe:
            url=pipe.readline().strip()
        assert url.startswith("http://127.0.0.1:")
        with sync_playwright() as p:
            browser=p.chromium.launch(executable_path=shutil.which("chromium"), headless=True,args=["--disable-background-networking"])
            page=browser.new_page(viewport={"width":1490,"height":1000})
            smoke(page,url)
            browser.close()
    finally:
        if app.poll() is None:
            app.send_signal(signal.SIGTERM)
            app.wait(timeout=30)
