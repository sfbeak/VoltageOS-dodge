#!/usr/bin/env python3
"""仅核对当前两份 vendor 构建规则的输入和所选 Soong 命名空间的直接引用。"""
from pathlib import Path
import hashlib
import re
import sys

tree = Path(sys.argv[1]).resolve()
for name in ("dodge", "sm8750-common"):
    vendor = Path("vendor/oneplus") / name
    v = tree / vendor
    bp = (v / "Android.bp").read_text()
    mk = (v / (name + "-vendor.mk")).read_text()
    from_bp = set(re.findall(r'"proprietary/([^"]+)"', bp))
    from_mk = set(re.findall(str(vendor) + r"/proprietary/([^:\n]+):", mk))
    folder = v / "proprietary"
    actual = {str(p.relative_to(folder)) for p in folder.rglob("*") if p.is_file()}
    if (from_bp | from_mk) != actual or from_bp & from_mk:
        sys.exit(f"{name} 构建引用不一致 {sorted(((from_bp | from_mk) ^ actual) | (from_bp & from_mk))[:6]}")
    print(name, "Android.bp", len(from_bp), "Make", len(from_mk), "unique files", len(actual))

radio = tree / "vendor/oneplus/dodge"
rules = re.findall(r"add-radio-file-sha1-checked,radio/([^,]+),([a-f0-9]{40})\)", (radio / "Android.mk").read_text())
if len(rules) != 29 or {f for f, h in rules} != {p.name for p in (radio / "radio").glob("*.img")}:
    sys.exit("固件规则与镜像名不一致")
for filename, expected in rules:
    with (radio / "radio" / filename).open("rb") as f:
        if hashlib.file_digest(f, "sha1").hexdigest() != expected:
            sys.exit("固件规则 SHA-1 不符 " + filename)
print("Android.mk SHA-1 checks", len(rules))

pending = {"device/oneplus/dodge", "vendor/oneplus/dodge", "vendor/oneplus/sm8750-common"}
checked = set()
while pending:
    scope = min(pending)
    pending.remove(scope)
    path = (tree / scope / "Android.bp").resolve(strict=True)
    if not path.is_relative_to(tree):
        sys.exit("源码树外路径 " + scope)
    section = re.search(r"^soong_namespace\s*\{([^{}]*)\}", path.read_text(), re.M)
    if not section:
        sys.exit("缺少 soong_namespace " + scope)
    imports = set(re.findall(r'"([^"]+)"', section[1]))
    print(scope, "imports", *sorted(imports))
    checked.add(scope)
    pending.update(imports - checked)
if "hardware/qcom-caf/sm8750" not in checked or "vendor/qcom/opensource/display" not in checked:
    sys.exit("未覆盖 SM8750 显示依赖")
print("Namespaces", len(checked))
print("GENERATED_INPUTS=PASS")
