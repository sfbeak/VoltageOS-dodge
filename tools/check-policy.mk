# 从局部源码树根目录运行，仅校验 Make 引用和路径。
TARGET_BOARD_PLATFORM := sun
TARGET_BUILD_VARIANT := userdebug
include device/qcom/sepolicy_vndr/SEPolicy.mk
include hardware/oplus/sepolicy/qti/SEPolicy.mk

check:
	@test "$(SEPOLICY_PATH)" = device/qcom/sepolicy_vndr/sm8750
	@test "$(filter device/voltage/sepolicy/libperfmgr/vendor,$(BOARD_VENDOR_SEPOLICY_DIRS))" = device/voltage/sepolicy/libperfmgr/vendor
	@test -s device/voltage/sepolicy/libperfmgr/vendor/hal_power_default.te
	@echo SELINUX_MAKE_INCLUDES=PASS
