# 从源码构建 dodge

先按 [README](../README.md) 同步源码并应用补丁。以下命令都从 Android 源码根目录执行，`PORT` 指向独立的移植仓库。清单已包含设备树、公共树、Oplus 硬件和三份内核仓库，重复加入同路径的 local manifest 会冲突。

## 1. 厂商文件

需要匹配的 `vendor/oneplus/dodge` 与 `vendor/oneplus/sm8750-common`。仅使用有权使用的输入。原厂系统提取沿用上游设备树脚本。下文记录的是这个版本实际核验过的 LineageOS OTA 路径。

| 输入 | 版本与校验 |
| --- | --- |
| 签名 OTA | [LineageOS dodge](https://download.lineageos.org/devices/dodge/builds) 的 `lineage-24.0-20261222-nightly-dodge-signed.zip`，按[官方说明](https://wiki.lineageos.org/verifying-builds/)先验证签名。[输入记录](../tools/ota.json)含整包及固件摘要。历史包可能轮换下线 |
| 两个 WFD 文件 | 从 [sm8750-common 的固定版本](https://github.com/TheMuppets/proprietary_vendor_oneplus_sm8750-common/tree/7f907ffcc2832d029e0b8430431b7c421732ddcc) 取得 `WfdCommon.jar` 和 `WfdService.apk`，对应 `proprietary/system/framework` 和 `proprietary/system_ext/priv-app/WfdService`。两项均单独核验，不属于 OTA 签名覆盖的输入 |

[提取脚本](../extraction/extract-ota.sh)只接受上表中的精确版本。用一次性的非 root Podman 容器，在新建的空目录 `/stage` 下保留以下布局。可用 tar 排除 .git 后复制所需的源码目录，勿把现有厂商目录或签名目录带入容器。

```text
/stage/
├── device/oneplus/{dodge,sm8750-common}/
├── device/qcom/sepolicy_vndr/
├── device/voltage/sepolicy/
├── hardware/oplus/
├── hardware/qcom-caf/common/
├── vendor/voltage/
├── tools/extract-utils/
├── prebuilts/extract-tools/
├── extract-ota.sh  from-lineage-ota.patch
├── verify-vendor.py  ota.json  check-board.mk
├── lineage-24.0-20261222-nightly-dodge-signed.zip
└── WfdCommon.jar  WfdService.apk
```

根目录下的脚本、补丁和校验文件分别来自本仓库的 `extraction/` 和 `tools/`。提取环境使用 Ubuntu 24.04、Python、Git、GNU Make、erofs-utils、LLVM 18 和 OpenJDK 21。运行 `bash /stage/extract-ota.sh`。脚本先核对三个输入的 SHA-256，再临时应用[温控配置补丁](../extraction/from-lineage-ota.patch)。这份 OTA 已包含生成好的温控配置，提取后逐项校验并撤回临时补丁。不要将它用于原厂 XML 输入。

成功后只将生成的 `vendor/oneplus` 复制到尚无该目录的源码根目录。下面的校验仅适用于已记录的输入。

```bash
python3 "$PORT/tools/verify-vendor.py" .
python3 "$PORT/tools/verify-generated.py" .
make -f "$PORT/tools/check-board.mk" check-board
```

本次基线核对了 2,970 个厂商文件、29 个固件分区、28 个固定哈希及 45 个 A/B 分区名。上游产品默认标识包含 CPH2653，国行属性经项目号 23821 导入。尚未核对具体手机的当前固件。

## 2. 本地 UNOFFICIAL 签名

这个分支在 UNOFFICIAL 模式下也会读取 [VoltageOS 签名配置](https://github.com/VoltageOS/vendor_voltage-priv_keys/tree/937360d27c4addd2e93c7e7fc315cf63627482e0)。缺少生成的 Android.bp 会使 Soong 找不到 `com.android.tzdata.certificate.override` 等模块。

在单独的干净工作副本中检查并使用上游生成脚本。已有签名必须保留，不要在签名目录中重跑脚本或清除被 Git 忽略的文件。保持私钥仅对本人可读，单独备份。上游默认生成的无口令开发私钥不应提交到版本库。此仓库的 .gitignore 只作用于本仓库，Android 源码中的签名仓库还应单独设置本地排除规则。

本次基线生成 89 对证书和私钥、80 个证书模块，覆盖 87 条签名映射。此版本的 [make_key](https://github.com/VoltageOS/development/blob/9b4db301ff47a64c70f10d02e43b35b661838c98/tools/make_key#L41) 退出清理逻辑会返回 1。遇到非零退出码应核查日志，并逐对验证证书有效期和公钥一致性，不能仅凭文件存在认定生成成功。

## 3. 分阶段编译

在 Android 构建环境中使用 Bash。首个失败阶段停下检查，不启用缺失模块豁免。命令中的 `-j1` 是本次低内存主机使用的保守参数。

```bash
(
    set -o pipefail
    export VOLTAGE_BUILD_TYPE=UNOFFICIAL OUT_DIR=out
    unset ALLOW_MISSING_DEPENDENCIES
    source build/envsetup.sh || exit 1
    unset USE_CCACHE CCACHE_EXEC SKIP_ABI_CHECKS
    breakfast dodge userdebug || exit 1
    test "$TARGET_PRODUCT-$TARGET_RELEASE-$TARGET_BUILD_VARIANT" = voltage_dodge-cp2a-userdebug || exit 1
    m -j1 nothing || exit 1
    m -j1 libinit_oplus KeyHandler KeyHandlerResTarget OplusDoze || exit 1
    m -j1 kernel || exit 1
    m -j1 bacon || exit 1
)
```

如果原先已应用四份补丁，在相同的固定版本源码树上重新运行 `python3 "$PORT/tools/apply.py" .` 即可补上 OplusDoze 修复。可保留 `out/`，在上述编译环境中先执行 `m -j1 OplusDoze`，通过后再执行 `m -j1 bacon`。

VoltageOS 没有 LineageOS 的 `wakeUpWithProximityCheck`。抬手亮屏改用 `PocketManager` 和 `PowerManager.wakeUp`。开启系统口袋模式且检测到入袋时跳过唤醒，关闭或缺少该服务时按普通手势唤醒。息屏脉冲仍走原有逻辑。实机测试需分别验证口袋模式开关、遮挡与无遮挡、抬手亮屏和息屏脉冲。

完整编译成功后在 `out/target/product/dodge/` 核验 ZIP 结构、SHA-256、设备标识和分区清单。通过这些检查仍需单独进行实机验证。
