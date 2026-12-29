# VoltageOS 6.4 for OnePlus 13

**Android 17 · dodge · UNOFFICIAL**

> [!WARNING]
> **仍在移植中，尚未进行实机测试。** 目前没有可供刷机的发布包。
>
> **Work in progress.** This port has not been tested on a physical OnePlus 13. No flashable build is available.

一加 13 的非官方 VoltageOS 源码适配，重点关注国行 PJZ110。仓库提供可直接交给 Android Repo 的固定版本清单、五份源码补丁和本地核验工具。

源码清单、补丁、厂商输入和产品选择已核验。构建图、`libinit_oplus`、`KeyHandler`、`KeyHandlerResTarget` 和内核编译已通过。整包编译、启动、通话、相机、指纹、三段式开关和 OTA 升级仍待验证。

| 构建项 | 取值 |
| --- | --- |
| 目标 | `voltage_dodge-cp2a-userdebug` |
| 平台 | Qualcomm SM8750 · arm64 |
| 设备与内核基线 | LineageOS 24.0 |
| ROM 基线 | [VoltageOS 17](https://github.com/VoltageOS/manifest/tree/aa8d8d80bd35af337e8ff1bfbdf98032639533ae) |
| 源码清单 | [default.xml](default.xml) · 1,251 个项目固定到提交 |

## 快速开始

在 Linux 上准备 Git、Git LFS、Android Repo 和 Python 3.11 或更高版本。在新的工作目录中运行，保持移植仓库与 Android 源码树相互独立。

```bash
git clone https://github.com/sfbeak/VoltageOS-dodge.git port
export PORT="$(realpath port)"
mkdir android && cd android
repo init -u "$PORT" -b main --git-lfs --depth=1 --no-use-superproject
repo sync -c -j3 --no-clone-bundle --no-tags
python3 "$PORT/tools/apply.py" . --check
python3 "$PORT/tools/apply.py" .
python3 "$PORT/tools/check-port.py" .
make -f "$PORT/tools/check-policy.mk" check
```

下一步见 [厂商文件、签名与编译](docs/build.md)。仓库不分发厂商二进制、固件、签名私钥或完整 Android 源码。

## 改动地图

| 上游目录 | 补丁与目的 |
| --- | --- |
| [device/oneplus/dodge](https://github.com/LineageOS/android_device_oneplus_dodge/tree/345fc3480fa10f7952735ffc3c608545c9710aaa) | [产品配置](patches/dodge.patch) · 注册 voltage_dodge，继承 VoltageOS 手机配置，接入 KeyHandler |
| [device/oneplus/sm8750-common](https://github.com/LineageOS/android_device_oneplus_sm8750-common/tree/847d661973456e7d592959bbc0fc81397c57fe6c) | [分区预留](patches/sm8750-common.patch) · 引用 VoltageOS 板级预留配置 |
| [hardware/oplus](https://github.com/LineageOS/android_hardware_oplus/tree/49be22f12333992eed31c0d29bb236e5223988c0) | [SELinux](patches/oplus.patch) · 指向现有的 libperfmgr 策略 |
| hardware/oplus · OplusDoze | [抬手亮屏](patches/oplus-doze.patch) · 通过 VoltageOS 的口袋模式判断是否唤醒屏幕 |
| [hardware/voltage/interfaces](https://github.com/VoltageOS/hardware_voltage_interfaces/tree/1914424da20c6a153771803ac963279f4ca07c6c) | [配件接口](patches/accessories.patch) · 补齐 AIDL、冻结 API 和 NDK 支持库 |

`tools/apply.py` 在修改前先检查四个仓库的 HEAD 和补丁适用性。遇到冲突会停止，已应用的补丁会跳过。脚本校验 [45 个配件接口文件](patches/accessories.sha256) 的 SHA-256，不会执行清理、重置或提交。

## 来源与许可

感谢 [VoltageOS](https://github.com/VoltageOS)、[LineageOS](https://github.com/LineageOS) 和 [AOSP](https://source.android.com/) 的上游工作。本项目独立维护，未获 VoltageOS 官方设备认证。

配件接口取自 [LineageOS hardware/lineage/interfaces](https://github.com/LineageOS/android_hardware_lineage_interfaces/tree/17defbdde35213d2fe2cb64815b128b0b690b10f/accessories/aidl)，保留原始版权声明，适用 [Apache License 2.0](LICENSES/Apache-2.0.txt)。各上游项目与厂商文件的许可分别适用。
