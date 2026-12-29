#!/usr/bin/env python3
"""Apply the source patches to the pinned Android checkout."""
import argparse
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path

port = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("tree", type=Path, help="Android source root")
parser.add_argument("--check", action="store_true", help="only report patch status and conflicts")
args = parser.parse_args()
pins = {p.get("path", p.get("name")): p.get("revision")
        for p in ET.parse(port / "default.xml").findall("project")}
targets = [
    ("device/oneplus/dodge", "dodge"),
    ("device/oneplus/sm8750-common", "sm8750-common"),
    ("hardware/oplus", "oplus"),
    ("hardware/oplus", "oplus-doze"),
    ("hardware/voltage/interfaces", "accessories"),
]
pending = []
for path, name in targets:
    directory = args.tree / path
    patch = port / "patches" / (name + ".patch")
    if not (directory / ".git").exists():
        raise SystemExit(f"Missing project: {path}")
    git = ["git", "-C", directory]
    revision = subprocess.check_output(git + ["rev-parse", "HEAD"], text=True).strip()
    if revision != pins[path]:
        raise SystemExit(f"{path}: expected {pins[path]}, got {revision}")
    apply = git + ["apply"]
    if subprocess.run(apply + ["--reverse", "--check", patch], stderr=subprocess.DEVNULL).returncode == 0:
        print(f"Applied  {name}")
        continue
    if subprocess.run(apply + ["--check", patch]).returncode:
        raise SystemExit(f"Conflict in {path}. No patches applied by this invocation.")
    print(f"Ready    {name}")
    pending.append((apply, patch))

if not args.check:
    for apply, patch in pending:
        subprocess.run(apply + [patch], check=True)
        print(f"Applied  {patch.stem}")
if not args.check or not pending:
    subprocess.run(["sha256sum", "--check", "--quiet", port / "patches/accessories.sha256"],
                   cwd=args.tree / "hardware/voltage/interfaces", check=True)
    print("Accessory interface hashes verified.")
