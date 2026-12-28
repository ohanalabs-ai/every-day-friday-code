"""Prepare a new isolated Herdr App profile. Does not launch Herdr or install community code."""
import argparse
import json
from pathlib import Path
import shutil
import os

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("--home",type=Path,required=True,help="new absolute path for HERDR_APP_HOME")
home=parser.parse_args().home
if not home.is_absolute() or not home.parent.is_dir():
    parser.error("Choose a new absolute path inside a private, existing directory")
os.umask(0o077)
src=Path(__file__).resolve().parent
try:
    home.mkdir(mode=0o700)
except FileExistsError:
    parser.error("Profile already exists. Pick a new folder")
(home/"settings.json").write_text(json.dumps({"updates":"off","telemetry":False})+"\n")
(home/"layouts").mkdir()
shutil.copyfile(src/"planeo.json",home/"layouts/planeo.json")
for mod in ["planeo-views","planeo-status"]:
    dest=home/"mods"/mod
    dest.mkdir(parents=True)
    for name in ["mod.json","main.js"]:
        shutil.copyfile(src/mod/name,dest/name)
print("Prepared",home,"with two local mods and one layout. Launch herdr-app with HERDR_APP_HOME set to this folder.")
