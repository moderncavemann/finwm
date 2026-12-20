#!/usr/bin/env python3
"""Restore selected private finwm release files. Requires Python 3.9+ and gh auth."""
import argparse
from collections import Counter
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tarfile
import tempfile

BLOCK = 4 * 1024 * 1024


def check(condition, message):
    if not condition:
        raise ValueError(message)


def manifest():
    m = json.loads(Path(__file__).with_name("manifest.json").read_text("utf-8"))
    check(m["repo"] == "moderncavemann/finwm", "Unexpected repository")
    check(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", m["tag"]), "Unsafe tag")
    assets = {a["name"]: a for a in m["assets"]}
    check(len(assets) == len(m["assets"]), "Duplicate asset name")
    for name in assets:
        check(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._+-]*", name), f"Unsafe asset: {name}")
    for item in m["assets"] + m["files"]:
        check(re.fullmatch(r"[a-fA-F0-9]{64}", item["sha256"]) and
              isinstance(item["bytes"], int) and item["bytes"] >= 0, "Invalid digest or size")
    seen = set()
    for row in m["files"]:
        path = row["path"]
        check(path.startswith("data/") and not any(c in path for c in "\\:\0") and
              all(p not in ("", ".", "..") for p in path.split("/")), f"Unsafe path: {path}")
        check(path not in seen, f"Duplicate path: {path}")
        seen.add(path)
        names = row["assets"]
        check(names and all(n in assets for n in names), f"Missing assets: {path}")
        if row["kind"] == "tar":
            check(len(names) == 1, f"Expected a single tar for {path}")
        else:
            check(row["kind"] == "parts" and sum(assets[n]["bytes"] for n in names)
                  == row["bytes"], f"Invalid parts: {path}")
    return m, assets


def safe_path(root, relative):
    p = root
    for component in relative.split("/"):
        p = p / component
        check(not p.is_symlink(), f"Refusing symbolic link: {p}")
    return p


def transfer(src, out, digest):
    while True:
        chunk = src.read(BLOCK)
        if not chunk:
            break
        digest.update(chunk)
        if out is not None:
            out.write(chunk)


def verify(path, item, digest=None):
    check(path.is_file() and path.stat().st_size == item["bytes"], f"Missing or wrong size: {path}")
    if digest is None:
        digest = hashlib.sha256()
        with path.open("rb") as src:
            transfer(src, None, digest)
    check(digest.hexdigest() == item["sha256"].lower(), f"SHA-256 mismatch: {path}")


@contextmanager
def publish(path):
    """Make a verified file visible atomically, without replacing an existing file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, prefix=".finwm-", delete=False) as f:
        temp = Path(f.name)
    try:
        yield temp
        os.link(temp, path)
    finally:
        temp.unlink(missing_ok=True)


def fetch(m, root, asset):
    name = asset["name"]
    path = safe_path(root, ".finwm-cache/" + name)
    if path.exists():
        verify(path, asset)
    else:
        print(f"Downloading {name}", flush=True)
        with publish(path) as tmp:
            with tmp.open("wb") as out:
                subprocess.run(["gh", "release", "download", m["tag"], "-R", m["repo"],
                                "--pattern", name, "--output", "-"], stdout=out, check=True)
            verify(tmp, asset)
    return path


def restore(row, dest, asset):
    digest = hashlib.sha256()
    with publish(dest) as tmp:
        with tmp.open("wb") as out:
            if row["kind"] == "tar":
                # Only read the requested regular member. Never extract archive paths or links.
                with tarfile.open(asset(row["assets"][0]), "r:") as archive:
                    member = archive.getmember(row["path"])
                    check(member.isfile() and member.size == row["bytes"],
                          f"Invalid tar member: {row['path']}")
                    with archive.extractfile(member) as src:
                        transfer(src, out, digest)
            else:
                for name in row["assets"]:
                    with asset(name).open("rb") as src:
                        transfer(src, out, digest)
        verify(tmp, row, digest)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument("--list", action="store_true", help="Show available groups (default)")
    mode.add_argument("--all", action="store_true", help="Select all files")
    mode.add_argument("--group", action="append", help="Select one group, repeatable")
    cli.add_argument("--dest", type=Path, default=Path("restore"), help="Output root (default: restore)")
    cli.add_argument("--verify-only", action="store_true", help="Check local files offline, default all")
    cli.add_argument("--keep-cache", action="store_true", help="Retain downloaded assets after success")
    args = cli.parse_args()
    m, assets = manifest()
    groups = Counter(f["group"] for f in m["files"])
    if args.list or not (args.group or args.all or args.verify_only):
        for g, count in sorted(groups.items()):
            size = sum(f["bytes"] for f in m["files"] if f["group"] == g)
            print(f"{g:42} {count:5} files  {size:16,} bytes")
        return
    unknown = set(args.group or []) - groups.keys()
    if unknown:
        cli.error("Unknown groups: " + ", ".join(sorted(unknown)))
    root = args.dest.expanduser().resolve()
    pending = []
    for f in m["files"]:
        if args.group and f["group"] not in args.group:
            continue
        dest = safe_path(root, f["path"])
        if args.verify_only or dest.exists():
            verify(dest, f)
            print("Verified", f["path"], flush=True)
        else:
            pending.append(f)
    remaining = Counter(n for f in pending for n in f["assets"])
    cache = {}

    def asset(name):
        if name not in cache:
            cache[name] = fetch(m, root, assets[name])
        return cache[name]

    for f in pending:
        restore(f, safe_path(root, f["path"]), asset)
        print("Restored", f["path"], flush=True)
        for name in f["assets"]:
            remaining[name] -= 1
            if not remaining[name] and not args.keep_cache:
                cache.pop(name).unlink()


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, KeyError, tarfile.TarError, subprocess.CalledProcessError) as exc:
        sys.exit(f"Restore failed: {exc}")
