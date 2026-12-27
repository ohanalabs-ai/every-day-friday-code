"""Optional UI smoke test. Uses installed Python Playwright and Chromium. Only visits the private preview."""
import os
import re
import signal
import shutil
import subprocess
import tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[2]


def smoke(browser, mode):
    with tempfile.TemporaryDirectory() as directory:
        app = subprocess.Popen(
            ["bash", "planeo/run.sh", mode],
            cwd=ROOT, stdout=subprocess.PIPE, text=True, start_new_session=True,
            env={"PATH": os.environ["PATH"], "HOME": directory, "TMPDIR": directory},
        )
        try:
            url = next(s.strip() for s in app.stdout if re.match(r"^http://127\.0\.0\.1:\d+/#k=", s))
            page = browser.new_page(viewport={"width": 1580, "height": 970})
            page.set_default_timeout(12000)
            page.route("**/*", lambda r: r.continue_() if r.request.url.startswith(("http://127.0.0.1:", "blob:", "data:")) else r.abort())
            page.on("dialog", lambda d: d.accept())
            page.goto(url, wait_until="domcontentloaded")
            crew = page.get_by_role("button", name="Crew", exact=True).first
            crew.wait_for()
            page.wait_for_timeout(1500)
            if page.get_by_role("dialog", name="Welcome to Friday").count():
                page.keyboard.press("Escape")
                if page.get_by_role("dialog", name="Welcome to Friday").count():
                    page.mouse.click(1036, 255)
            if page.get_by_text("Turn off", exact=True).count():
                page.get_by_text("Turn off", exact=True).first.click()
            crew.click()
            page.get_by_text("VOTE-18 · docker-voting-app-example", exact=True).first.click()
            panel = page.locator(".human-dock").first
            if mode == "remote":
                expect(panel.locator(".human-open")).to_have_count(0)

                def send(text, expected):
                    panel.get_by_label("Approved request").fill(text)
                    panel.locator(".pl-send").click()
                    expect(panel.locator(".pl-event").first).to_contain_text(expected)

                send("V2", "COMPLETED")
                send("/ask", "INPUT_REQUIRED")
                send("V2 only", "Follow-up")
                send("/wait", "WORKING")
                panel.get_by_text("Cancel task").click()
                expect(panel.locator(".pl-event").first).to_contain_text("CANCELED")
                page.get_by_text("SHOP-42 · demo-boutique-gitops", exact=True).first.click()
                expect(panel).to_contain_text("SHOP-42")
                send("S2", "checkout")
                expect(panel).not_to_contain_text("VOTE-18")
            else:
                switch = panel.get_by_role("switch")
                switch.click()
                expect(switch).to_be_checked()
                expect(panel.locator(".pl-cloud")).to_have_text("AWS")

                def shell(name):
                    panel.get_by_label("Terminal agent").select_option(label=name)
                    panel.locator(".human-open").click()
                    box = panel.locator("textarea.xterm-helper-textarea")
                    box.wait_for(state="attached")
                    page.wait_for_timeout(1200)
                    box.focus()

                def run(line):
                    page.keyboard.type(line, delay=6)
                    page.keyboard.press("Enter")
                    page.wait_for_timeout(400)

                shell("VotePrincipal · claude")
                run("pwd")
                run("role=principal")
                run("tty")
                expect(panel).to_contain_text("/VotePrincipal")
                expect(panel).to_contain_text("/dev/")
                shell("VoteDocker · codex")
                expect(panel.locator(".pl-cloud")).to_have_text("Azure")
                run("pwd")
                run("echo fresh-${role-unset}")
                expect(panel).to_contain_text("/VoteDocker")
                expect(panel).to_contain_text("fresh-unset")
                panel.get_by_text("End shell").click()
                shell("VotePrincipal · claude")
                run("echo kept-$role")
                expect(panel).to_contain_text("kept-principal")
                panel.get_by_text("End shell").click()
                assert not page.evaluate("Object.keys(localStorage).some(x=>x.startsWith('friday.term.human-'))")
            print("PASS", mode)
            page.close()
        finally:
            if app.poll() is None:
                os.killpg(app.pid, signal.SIGTERM)
                app.wait(timeout=15)


if __name__ == "__main__":
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=shutil.which("chromium"), headless=True)
        for variant in ("remote", "preview"):
            smoke(b, variant)
        b.close()
