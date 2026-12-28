#!/usr/bin/env bash
# 仅在新建的离线容器 /stage 内运行。使用已核验签名的指定 OTA 和两个固定版本输入。
set -euo pipefail
cd /stage
test -f /run/.containerenv
test "$(id -u)" != 0
test ! -e vendor/oneplus
id
tr -d '\000' </proc/self/attr/current
echo
cat /sys/fs/cgroup/cpu.max /sys/fs/cgroup/memory.max
archive=lineage-24.0-20261222-nightly-dodge-signed.zip
sha256sum -c - <<'HASH'
7e27362a378f0d5971ac0c696f2db95e89ee530e31d095bb255b5f17b928b4d5  lineage-24.0-20261222-nightly-dodge-signed.zip
d0a821114bd1a0c31cbd941182b180f14aaf17de2d2b4972563de58bf8116a73  WfdCommon.jar
640d648a87aab28fb55994a202d50ad6b0129f45ad636e4120ecf3f528406e82  WfdService.apk
HASH
v=vendor/oneplus/sm8750-common/proprietary
install -Dm644 WfdCommon.jar "$v/system/framework/WfdCommon.jar"
install -Dm644 WfdService.apk "$v/system_ext/priv-app/WfdService/WfdService.apk"
git -C device/oneplus/dodge apply --check /stage/from-lineage-ota.patch
git -C device/oneplus/dodge apply /stage/from-lineage-ota.patch
export PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
(cd device/oneplus/dodge && ./extract-files.py "/stage/$archive")
(cd vendor/oneplus/dodge/proprietary && sha256sum -c - <<'HASH'
c450c11192ed5bcc79818f40e67c7689cbd01d0b590dc89e0b52a6e62003f849  odm/etc/temperature_profile/sys_thermal_control_config.xml
12d2c4aac65decf7c67866121bf29640d610dbada282f6e6764e666ec8483f64  vendor/etc/charger_cool_down.conf
2fddaef0a088f34df1cf6d4434b1a755904cf32aa7db8f1a3a5603d609d1c4da  vendor/etc/thermal-engine.conf
HASH
)
git -C device/oneplus/dodge apply -R /stage/from-lineage-ota.patch
python3 verify-vendor.py .
make --no-print-directory -f check-board.mk check-board
