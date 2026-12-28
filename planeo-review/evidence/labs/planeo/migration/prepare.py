"""Fetch the two reviewed, pinned local tools. Never install hooks or run fetched code."""

import argparse
import hashlib
import io
import os
from pathlib import Path
import platform
import tarfile
import urllib.request

REV = "bd93c57fecb2bd0a4181de4b7aac7b51099eb0bc"
SCAN = "15a7f402b7c43add2edbda04fc98c2c9396ba044512c1974aff83c22ae13e757"
# Release archive and the sole unpacked executable, in that order.
RELEASES = {
    ("Linux", "x86_64"): ("linux-x64",
        "96d9d14467af645f0d1183a19b52b71292d02b59e28fbcac1cd6c508c07df14b",
        "fa9454424e177803bf2832e2922c829cdb6d4e4ad92ec5496b847decc42e974d"),
    ("Linux", "aarch64"): ("linux-arm64",
        "9530adc7252e69f49323eb5ba2d32a3dcf520a3a7a1aea7b5293edaaeb0480ea",
        "e6a5b210a7d0d2c2a178e29e9b3ef55c249c8a6fff94e999aebc8375bf79802a"),
    ("Darwin", "arm64"): ("macos-arm64",
        "ebccac0f083dd370c7c9c4262363a5963757f98a2a3bbb8b08688c702eac1d8e",
        "f2bb57e3db774963ae19f93d2010de628bd5c7b85fa357ae30c990e8a32fa520"),
}


def check(data, digest):
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("Integrity digest mismatch")
    return data


def release():
    key = platform.system(), platform.machine()
    if key not in RELEASES:
        raise ValueError("No pinned Ripwire build for this CPU. Omit --graph.")
    return RELEASES[key]


def fetch(url, digest):
    with urllib.request.urlopen(url, timeout=90) as source:
        return check(source.read(32 * 1024 * 1024), digest)


def prepare(dest, graph):
    scanner = fetch(f"https://raw.githubusercontent.com/DrCintas/quantum-safe/{REV}/"
                    "skills/quantum-safe/scripts/pqc_scan.py", SCAN)
    if graph:
        triplet, archive_hash, binary_hash = release()
        name = f"ripwire-0.7.3-{triplet}"
        archive = fetch("https://github.com/redhat-et/ripwire/releases/download/"
                        f"v0.7.3/{name}.tar.gz", archive_hash)
        with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
            entry = tar.getmember(name + "/ripwire")
            if not entry.isfile():
                raise ValueError("Expected regular file in Ripwire archive")
            binary = check(tar.extractfile(entry).read(), binary_hash)
    dest.mkdir(parents=True)
    (dest / "pqc_scan.py").write_bytes(scanner)
    if graph:
        (dest / "ripwire").write_bytes(binary)
        (dest / "ripwire").chmod(0o700)
    print("Verified tools in", dest)


if __name__ == "__main__":
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--graph", action="store_true", help="Also download pinned Ripwire")
    args = parser.parse_args()
    prepare(args.out, args.graph)
