"""Create status-only demo tabs in the existing two disposable Herdr spaces. No models or credentials."""
import argparse
import json
import subprocess
import os
import sys
import time

def app(*args):
    return json.loads(subprocess.check_output(["herdr-app",*args],timeout=10))

roles=[('Kubernetes','working'),('Docker','blocked'),('GitHub','done')]
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--seed-disposable-spaces',action='store_true')
    p.add_argument('--report',choices=[r[1] for r in roles])
    a=p.parse_args()
    if a.report:
        print("Synthetic role. No model or external tool is connected.")
        sys.stdout.write("\x1b]7501;state="+a.report+":app=fixture\x1b\\")
        sys.stdout.flush()
        time.sleep(1800)
    elif a.seed_disposable_spaces:
        if not os.environ.get('HERDR_APP_HOME'):p.error("Use a private test HERDR_APP_HOME")
        items=app("ls")["spaces"]
        if sorted(s["name"] for s in items)!=["demo-presentation","demo-website"] or any(s.get("machine") or len(s["tabs"])!=1 for s in items):
            p.error("Use exactly the two local demo spaces, each with only the Principal tab")
        for item in items:
            for title,state in roles:
                request=dict(space=item["id"],name=title+" · fixture",focus=False,
                             argv=[sys.executable,os.path.abspath(__file__),"--report",state])
                print(title,state,app("do","tab.new",json.dumps(request))["terminal"])
    else:
        p.print_help()
