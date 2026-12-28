#!/usr/bin/env bash
# Install experiment dependencies in a fresh private directory outside the checkout.
set -euo pipefail
umask 077
dest="${1:?supply a new absolute directory for the receipt experiment}"
[[ "$dest" == /* && ! -e "$dest" && ! -L "$dest" ]] || { echo "Expected a new absolute directory" >&2; exit 1; }
src="$(cd "$(dirname "$0")" && pwd)"
command -v bun >/dev/null
node -e 'process.exit(Number(process.versions.node.split(".")[0]) < 22 ? 1 : 0)'
python3 -c 'import sys; sys.exit(sys.version_info < (3, 11))'
mkdir -m 700 "$dest"
python3 -m venv "$dest"
"$dest/bin/python" -I -m pip install --only-binary=:all: --require-hashes -r "$src/deps/requirements.txt"
# Upstream only ships the verifier in source. Fetch two pinned files without running setup.py.
"$dest/bin/python" -I - <<'PY'
from hashlib import sha256
from pathlib import Path
from sysconfig import get_path
from urllib.request import urlopen

pin = "4bcb061b2eb916920cdf9e3c702916746537f7a9"
base = f"https://raw.githubusercontent.com/Open-Execution/openexecution-provenance-spec/{pin}/sdk/python/openexecution_verify"
target = Path(get_path("purelib")) / "openexecution_verify"
target.mkdir()
for name, digest in {
    "__init__.py": "4d99dc69390c15ed826c76089e3023e8c017e633af501f8edd6980e7825c4002",
    "verify.py": "b57b343c96282c1bb36500ee3cb00c36d3d664cdc1608c4acbb8c29d9348d884",
}.items():
    with urlopen(f"{base}/{name}", timeout=45) as r:
        data = r.read(100_000)
    if sha256(data).hexdigest() != digest:
        raise SystemExit("OpenExecution source checksum mismatch")
    (target / name).write_bytes(data)
PY
mkdir "$dest/node"
cp "$src/deps/package.json" "$src/deps/bun.lock" "$dest/node/"
(cd "$dest/node" && bun install --ignore-scripts --frozen-lockfile)
echo "Ready. Run $dest/bin/python $src/receipt.py --help"
