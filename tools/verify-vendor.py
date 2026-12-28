#!/usr/bin/env python3
"""核对本次 dodge OTA 的固件、固定哈希和提取文件。只读。"""
import hashlib
import json
from pathlib import Path
import sys

root = Path(sys.argv[1]).resolve()
info = json.loads(Path(__file__).with_name("ota.json").read_text())
firmware = info["firmware"]
errors = []
seen = set()
pins = 0
checked = 0


def matches(path, algo, expected):
    with path.open("rb") as f:
        return hashlib.file_digest(f, algo).hexdigest() == expected


for name in ("dodge", "sm8750-common"):
    vendor = root / "vendor/oneplus" / name
    for relative in ("Android.bp", "Android.mk", "BoardConfigVendor.mk", name + "-vendor.mk"):
        path = vendor / relative
        if not path.is_file() or not path.stat().st_size:
            errors.append("缺少构建文件 " + str(path.relative_to(root)))
    for manifest in sorted((root / "device/oneplus" / name).glob("proprietary-*.txt")):
        radio = manifest.name == "proprietary-firmware.txt"
        count = 0
        for line in manifest.read_text().splitlines():
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            spec, *hashes = line.strip().split("|")
            paths, *flags = spec.split(";")
            dst = paths.lstrip("-").split(":")[-1]
            if "DUMMY_SHARED_LIB" in flags or "EXTRACT_ONLY" in flags:
                print("不计为交付文件", dst, flags)
                continue
            file = vendor / ("radio" if radio else "proprietary") / dst
            if not file.is_file() or file.is_symlink() or not file.resolve().is_relative_to(vendor.resolve()):
                errors.append("缺文件或路径异常 " + str(file.relative_to(root)))
                continue
            if radio:
                seen.add(dst)
                entry = firmware.get(dst, {})
                if file.stat().st_size != entry.get("bytes") or not matches(file, "sha256", entry["sha256"]):
                    errors.append("固件不匹配 " + dst)
            if hashes:
                pins += 1
                if not matches(file, "sha1", hashes[-1]):
                    errors.append("固定哈希不匹配 " + dst)
            count += 1
            checked += 1
        print(name, manifest.name, count)
if pins != 28:
    errors.append("应核对 28 个上游固定哈希")
if checked != 2999:
    errors.append(f"清单内 2999 项应保留文件，实际找到 {checked} 项")
if set(firmware) != seen or len(seen) != 29:
    errors.append("应有 29 个匹配的固件分区")
print("检查固件数", len(seen), "固定哈希数", pins, "异常数", len(errors))
for error in errors[:25]:
    print(error)
print("VENDOR_INPUTS=FAIL" if errors else "VENDOR_INPUTS=PASS")
sys.exit(bool(errors))
