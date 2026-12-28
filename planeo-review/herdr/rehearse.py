"""Create two empty demo directories and eight terminal tabs in a clean Planeo Herdr profile."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import time

here=Path(__file__).resolve()
samples={
    "demo-website":("VOTE-18","vote","Kubernetes     Deployment ready   3/3\nDocker         Image digest       missing\nGitHub         Build revision     requested"),
    "demo-presentation":("SHOP-42","boutique","Checkout       Payment dependency\nGitOps         Candidate image needs provenance\nServices       Payment tests still required")
}
def app(*args):
    return json.loads(subprocess.check_output(["herdr-app",*args],timeout=15))
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--brief",choices=samples.keys())
    p.add_argument("--start-disposable",action="store_true")
    a=p.parse_args()
    if a.brief:
        ticket,_,brief=samples[a.brief]
        print(f"\n{ticket}  /  {a.brief}  /  local rehearsal\n\n{brief}\n\nHOLD    Human decision required\n")
        return
    if not a.start_disposable or not os.environ.get("HERDR_APP_HOME"):
        p.error("Choose --start-disposable and set HERDR_APP_HOME")
    profile=Path(os.environ["HERDR_APP_HOME"])
    if not profile.is_absolute() or not (profile/"layouts/planeo.json").is_file():
        p.error("Prepare a new profile with herdr/install.py, then launch Herdr")
    if app("ls")["spaces"] or app("status")["overlays"]:
        p.error("Use an empty disposable instance. Close the welcome dialog before starting")
    if json.loads(subprocess.check_output(["hc","ls","--json"],timeout=10))["terminals"]:
        p.error("Existing Core terminals found. Use an isolated OS account")
    os.umask(0o077)
    demo=profile/"rehearsal"
    demo.mkdir()
    for name,(ticket,slug,_) in samples.items():
        d=demo/slug
        d.mkdir()
        payload=dict(name=name,folder=str(d),tab=ticket+" · Principal",machine="",
                     argv=[sys.executable,str(here),"--brief",name])
        app("do","space.new",json.dumps(payload))
        time.sleep(0.4)
        app("do","pane.split","--direction","right","--mod","planeo-views")
    app("do","space.select","--index","1")
    subprocess.run([sys.executable,here.with_name("fixture.py"),"--seed-disposable-spaces"],check=True)
    app("do","layout.switch","--name","planeo")
    print("Vote and Boutique are ready. The two Principal shells are real. The six specialist tabs report simulated status for 30 minutes.")
if __name__=="__main__":
    main()
