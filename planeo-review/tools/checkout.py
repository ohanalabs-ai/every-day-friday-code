"""Rebuild an isolated native trial from the exact base. Never edits the caller's checkout."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess

E=Path(__file__).resolve().parents[1]/"evidence"
bases={
    "friday":("every-day-friday-code","3b8d0a61d467ec6c93443caea0f54c3dadb433f2"),
    "alma":("alma","5df8d853bc2f96558950468f9b9cadf2be70cfa2"),
    "compozy":("compozy","17aa7baef37351e54cc805fcf05edb14b3fbc230"),
}
def main():
    os.umask(0o077)
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("product",choices=bases)
    a.add_argument("dest",type=Path,help="new folder outside a checkout")
    a.add_argument("--source",type=Path,help="optional trusted local Git clone with the exact base commit")
    opt=a.parse_args()
    repo,sha=bases[opt.product]
    dest=opt.dest.absolute()
    dest.mkdir(mode=0o700)
    def git(*args):
        return subprocess.check_output(["git","-c","core.hooksPath=/dev/null","-C",str(dest),*args],text=True).strip()
    git("init","-q")
    source=str(opt.source.resolve()) if opt.source else f"https://github.com/ohanalabs-ai/{repo}.git"
    git("fetch","--no-tags","--depth=1",source,sha)
    git("checkout","--detach","--quiet",sha)
    if git("rev-parse","HEAD")!=sha:raise RuntimeError("base mismatch")
    def apply(patch):
        git("apply","--check",str(patch))
        git("apply",str(patch))
    if opt.product=="friday":
        apply(E/"friday-combined.patch")
        shutil.copytree(E/"friday",dest/"planeo/cockpit")
        shutil.copytree(E/"friday-pilot",dest/"experiments/planeo-friday")
        for name in ["a2a","boutique","local-crew"]:
            shutil.copy2(E/("extras/friday/planeo-tools-"+name+".png"),dest/("planeo/checks/"+name+".png"))
    if opt.product=="alma":
        apply(E/"alma/native.patch")
        shutil.copytree(E/"labs",dest/"planeo/kit")
        for d in ["verified","screens"]:shutil.copytree(E/"alma"/d,dest/"planeo"/d)
        shutil.copy2(E/"alma/GALLERY.md",dest/"planeo/GALLERY.md")
        (dest/"planeo/README.md").write_text((E/"alma/README.md").read_text().replace("(../labs/","(kit/"))
    if opt.product=="compozy":
        shutil.copytree(E/"labs"/"planeo",dest/"planeo")
        shutil.copytree(E/"labs"/"friday-input",dest/"friday-input")
    print(repo,sha,"prepared. Inspect the experiment files before running any commands.")
if __name__=="__main__":main()
