#!/usr/bin/env python3
"""在 Android 源码树中检查 dodge 移植补丁。只读，不替代 Android 构建。"""
import json
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

tree = Path(sys.argv[1]).resolve()
device = tree / "device/oneplus/dodge"
common = tree / "device/oneplus/sm8750-common"
hardware = tree / "hardware/oplus"
failed = []


def check(name, ok):
    print("PASS" if ok else "FAIL", name)
    if not ok:
        failed.append(name)


manifest = ET.parse(Path(__file__).resolve().parents[1] / "default.xml")
projects = {p.get("path"): p for p in manifest.findall("project")}
deps = {"device/oneplus/dodge": "android_device_oneplus_dodge"}
for folder in (device, common):
    for dep in json.loads((folder / "lineage.dependencies").read_text()):
        deps[dep["target_path"]] = dep["repository"]
check("6 个公开依赖路径与版本格式", len(deps) == 6 and all(
    path in projects and projects[path].get("remote") == "LineageOS" and projects[path].get("name") == "LineageOS/" + name
    and re.fullmatch("[0-9a-f]{40}", projects[path].get("revision", "")) for path, name in deps.items()))
for directory in (device, common, hardware):
    base = projects[str(directory.relative_to(tree))].get("revision")
    check(f"{directory.name} 基线提交", subprocess.run(
        ["git", "-C", str(directory), "merge-base", "--is-ancestor", base, "HEAD"]).returncode == 0)

product = device / "voltage_dodge.mk"
mk = product.read_text() if product.is_file() else ""
check("产品注册", product.is_file() and "$(LOCAL_DIR)/voltage_dodge.mk" in (device / "AndroidProducts.mk").read_text())
check("产品名与设备名", "PRODUCT_NAME := voltage_dodge" in mk and "PRODUCT_DEVICE := dodge" in mk)
check("VoltageOS 手机配置", "vendor/voltage/config/common_full_phone.mk" in mk)
board = (common / "BoardConfigCommon.mk").read_text()
check("分区预留文件引用", "include vendor/voltage/config/BoardConfigReservedSize.mk" in board)
cn = (device / "properties/23821/build.default.prop").read_text()
check("国行属性导入", 'import /odm/etc/${ro.boot.prjname}/build.default.prop' in (device / "properties/odm.prop").read_text()
      and all(v in cn for v in ["ro.product.odm.model=PJZ110", "ro.product.odm.device=OP5D0DL1", "ro.vendor.oplus.regionmark=CN"]))
config = device / "overlay-lineage/frameworks/base/core/res/res/values/voltage_config.xml"
arrays = {a.get("name"): [n.text for n in a.findall("item")] for a in ET.parse(config).findall("string-array")} if config.exists() else {}
check("框架按键处理器路径与类名配对", arrays.get("config_deviceKeyHandlerLibs") == ["/system_ext/app/KeyHandler/KeyHandler.apk"]
      and arrays.get("config_deviceKeyHandlerClasses") == ["org.lineageos.settings.device.KeyHandler"])
key = hardware / "packages/KeyHandler"
check("KeyHandler 模块与实现", 'name: "KeyHandler"' in (key / "Android.bp").read_text()
      and "system_ext_specific: true" in (key / "Android.bp").read_text()
      and "DeviceKeyHandler" in (key / "src/org/lineageos/settings/device/KeyHandler.kt").read_text())
check("设置资源库", 'name: "org.lineageos.settings.resources"' in (tree / "packages/resources/devicesettings/Android.bp").read_text())
check("校准脚本与策略文件", (key / "tri-state-key-calibrate.sh").is_file()
      and (hardware / "sepolicy/qti/vendor/tri-state-key-calibrate.te").is_file())
check("AVB 开关仍开启", "BOARD_AVB_ENABLE := true" in board)
print(f"静态检查失败 {len(failed)} 项")
sys.exit(bool(failed))
