"""Smoke-test layout changes in a private two-space Herdr rehearsal only."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import time

def call(*argv):
    return subprocess.check_output(["herdr-app",*argv],timeout=20,text=True)
def state():
    spaces=json.loads(call("ls"))["spaces"]
    assert [s["name"] for s in spaces]==["demo-website","demo-presentation"]
    assert all(not s.get('machine') and len(s['tabs'])==4 for s in spaces)
    return [(s['id'],s['name'],t['id'],t['name'],term['pane'],term['terminal'])
        for s in spaces for t in s["tabs"] for term in t["terminals"]]
def capture(name,layout):
    time.sleep(1.2)
    info=json.loads(call("status"))
    assert not info["errors"] and info["layout"]==layout,info
    assert info['space']==original[4 if name=="boutique" else 0][0]
    assert state()==original,"Seat or terminal identity changed"
    dest=out/(name+".png")
    call("shot",str(dest))
    assert dest.read_bytes().startswith(b"\x89PNG")
    print("PASS",name,"layout",layout,"2 spaces, 8 tabs, 8 pane and terminal IDs unchanged, status.errors empty")
p=argparse.ArgumentParser(description=__doc__)
p.add_argument("out",type=Path,help="a new private folder")
p.add_argument("--reviewed-community",action="store_true",help="also switch to locally installed office-full, orrery and darkroom")
args=p.parse_args()
if not os.environ.get("HERDR_APP_HOME") or not __debug__:
    p.error("Set HERDR_APP_HOME in a disposable profile and run without -O")
out=args.out.resolve()
out.mkdir(mode=0o700)
original=state()
assert len(original)==8 and len({r[-1] for r in original})==8
try:
    call("do","space.select","--index","1")
    for layout in ["main","terminals","planeo"]+(["office-full","orrery","darkroom"] if args.reviewed_community else []):
        call("do","layout.switch","--name",layout)
        capture(layout,layout)
        if layout=="planeo":
            call("do","space.select","--index","2")
            capture("boutique",layout)
            call("do","space.select","--index","1")
finally:
    call("do","layout.switch","--name","main")
    call("do","space.select","--index","1")
