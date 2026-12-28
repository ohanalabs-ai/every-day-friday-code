"""Generate isolated, ready-to-inspect Friday workspaces and Claude/Codex MCP settings."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

kit=Path(__file__).resolve().parents[1]/"evidence/labs"
def main():
    os.umask(0o077)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("out",type=Path)
    p.add_argument("--kind-fixtures", action="store_true", help="explicitly allow fixed review requests to call the owned kind lab")
    a=p.parse_args()
    python=Path(os.environ.get("PLANEO_PY",sys.executable))
    if not python.is_absolute() or not os.access(python,os.X_OK): p.error("Expected an absolute interpreter path")
    out=a.out.absolute()
    out.mkdir(mode=0o700)
    if a.kind_fixtures:
        state=Path(os.environ.get("PLANEOLAB_STATE",""))
        if not state.is_absolute() or not (state/"owned").is_file():p.error("Complete the private kind lab setup and test first")
        subprocess.run(["bash",kit/"planeo/kind/partner.sh","status"],check=True)
    for crew,ticket in [("demo-website","VOTE-18"),("demo-presentation","SHOP-42")]:
        folder=out/crew
        folder.mkdir()
        commands={k:["-I",str(kit/"planeo/platform/fixture_mcp.py"),crew,k] for k in ("search","github","kubernetes")}
        commands["principal"]=["-B","-E","-s",str(kit/"planeo/methods/remote.py"),"--crew",crew,
                               "--state",str(out/("runs-"+crew)),"--trust-dir",str(out/("pins-"+crew)),
                               "--sign","combined" if "PLANEO_PY" in os.environ else "off"]
        if a.kind_fixtures:
            commands["principal"]+=["--transport","kind","--confirm"]
        else:
            commands["principal"]+=["--transport","stub","--friday",str(kit/"friday-input")]
        servers={name:{"command":str(python),"args":args} for name,args in commands.items()}
        if a.kind_fixtures:
            servers["principal"]["env"]={"PLANEOLAB_STATE":str(state)}
        (folder/".mcp.json").write_text(json.dumps({"mcpServers":servers},indent=2))
        lines=[]
        for name,entry in servers.items():
            lines.extend([f"[mcp_servers.{name}]","command = "+json.dumps(entry["command"]),"args = "+json.dumps(entry["args"])])
            if "env" in entry:
                lines.extend([f"[mcp_servers.{name}.env]","PLANEOLAB_STATE = "+json.dumps(str(state))])
            lines.append("")
        (folder/"codex.toml").write_text("\n".join(lines))
        for d in [".agents",".claude"]:
            shutil.copytree(kit/"planeo/methods/skills/planeo-request",folder/d/"skills/planeo-request")
        (folder/"AGENTS.md").write_text("Use the Planeo request skill for the synthetic ticket "+ticket+" only. Ask before running tools. Never edit a repo or merge a PR.\n")
        (folder/"CLAUDE.md").write_text("@AGENTS.md\n")
        print(crew,ticket,"4 reviewed MCP definitions. No active service or tool grant.")
if __name__=="__main__":main()
