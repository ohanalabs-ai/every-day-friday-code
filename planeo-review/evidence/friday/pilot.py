"""Optional integration screenshots. Run only in a checkout containing both pilot PRs."""
from pathlib import Path
import os
import re
import shutil
import signal
import subprocess
import tempfile
from playwright.sync_api import sync_playwright, expect

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = HERE / "screens"


def check(browser, mode):
    with tempfile.TemporaryDirectory() as directory:
        args = ["remote", "stub"] if mode == "remote" else ["preview"]
        if mode == "Google":
            args.append("Google")
        app = subprocess.Popen(
            ["bash","planeo/run.sh",*args],cwd=ROOT,stdout=subprocess.PIPE,
            text=True,start_new_session=True,
            env={"PATH":os.environ["PATH"],"HOME":directory,"TMPDIR":directory},
        )
        try:
            url = next(s.strip() for s in app.stdout if re.match(r"^http://127\.0\.0\.1:\d+/#k=", s))
            page = browser.new_page(viewport={"width": 1490, "height": 1000})
            page.set_default_timeout(18000)
            base=url.split("/#")[0]
            page.route("**/*", lambda r: r.continue_() if r.request.url.startswith((base+"/","blob:","data:")) else r.abort())
            page.on("dialog", lambda d:d.accept())
            page.goto(url,wait_until="domcontentloaded")
            crew=page.get_by_role("button",name="Crew",exact=True).first
            crew.wait_for()
            page.wait_for_timeout(1500)
            if page.get_by_role("dialog", name="Welcome to Friday").count():
                page.keyboard.press("Escape")
                if page.get_by_role("dialog", name="Welcome to Friday").count():
                    page.mouse.click(1036,255)
            if page.get_by_text("Turn off",exact=True).count():
                page.get_by_text("Turn off",exact=True).first.click()
            crew.click()
            page.get_by_text("VOTE-18 · docker-voting-app-example",exact=True).first.click()
            panel=page.locator(".human-dock").first
            def shot(name):
                page.mouse.move(5,5)
                page.wait_for_timeout(300)
                page.screenshot(path=OUT / (name+".png"),animations="disabled")
                print(name,flush=True)
            if mode=="remote":
                for prompt,result in [("V2","COMPLETED"),("/ask","INPUT_REQUIRED"),("V2 only","Follow-up"),("/wait","WORKING")]:
                    panel.get_by_label("Approved request").fill(prompt)
                    panel.locator(".pl-send").click()
                    expect(panel.locator(".pl-event").first).to_contain_text(result)
                shot("a2a-execution")
                panel.get_by_text("Cancel task").click()
                expect(panel.locator(".pl-event").first).to_contain_text("CANCELED")
            else:
                if mode=="AWS":
                    panel.get_by_role("switch").click()
                panel.get_by_label("Terminal agent").select_option(label="VotePrincipal · claude")
                panel.locator(".human-open").click()
                box=panel.locator("textarea.xterm-helper-textarea")
                box.wait_for(state="attached")
                page.wait_for_timeout(1200)
                box.focus()
                page.keyboard.type("printf 'Seat  %s   |   Ticket  VOTE-18   |   Explain only\\n' \"${PWD##*/}\"")
                page.keyboard.press("Enter")
                page.wait_for_timeout(600)
                expect(panel).to_contain_text("VotePrincipal")
                expect(panel.locator(".pl-cloud")).to_have_text(mode)
                if mode=="AWS":
                    expect(page.locator('.pl-harness[data-cloud="Azure"]').first).to_be_visible()
                shot("terminal-"+mode.lower())
                panel.get_by_text("End shell").click()
                if mode=="AWS":
                    panel.get_by_label("Terminal agent").select_option(label="VoteDocker · codex")
                    panel.locator(".human-open").click()
                    box.wait_for(state="attached")
                    page.wait_for_timeout(1200)
                    box.focus()
                    page.keyboard.type("pwd")
                    page.keyboard.press("Enter")
                    expect(panel).to_contain_text("/VoteDocker")
                    expect(panel.locator(".pl-cloud")).to_have_text("Azure")
                    shot("terminal-azure")
                    panel.get_by_text("End shell").click()
                page.goto(base+"/?view=planeo")
                page.get_by_role("button",name="Friday activity").click()
                expect(page.locator(".pc-actual tbody tr")).to_have_count(5)
                expect(page.locator(".pc-actual")).to_contain_text(mode)
                expect(page.locator(".pc-actual")).not_to_contain_text("Shop")
                shot("activity-"+mode.lower())
            page.close()
        finally:
            if app.poll() is None:
                os.killpg(app.pid,signal.SIGTERM)
                app.wait(timeout=15)


if __name__=="__main__":
    assert (ROOT/"planeo/run.sh").exists(), "Test in a checkout with the PR #1 pilot."
    OUT.mkdir(exist_ok=True)
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=shutil.which("chromium"),headless=True,args=["--disable-background-networking"])
        for variant in ("AWS","Google","remote"):
            check(browser,variant)
        browser.close()
