"""iPad Air 3 Wi-Fi（J217AP / iPad11,3 / A12 T8020）：机型自身，与装哪个系统无关。

硬件值取自本机 iPadOS 15.7（19H12）IPSW 的 DeviceTree.j217ap（
ipsw/cache/derived/extracted/j217ap_ios15/）：
  arm-io,t8020 / pmu,spmi + pmu,d2652 / audio-control,cs42l83 / charger,d2355 /
  gpu,t8020 / wlan-pcie,bcm4377 / lcd => parade,DP825 + lcd,edp /
  cpus: 2 x apple,vortex + 4 x apple,tempest / hid-merge-personality K1F19,5。

native  这里不是设备现在的系统（26.7.3），而是 macOS 12.6 移植选用的 iPadOS 15 底座：
        15.7（19H12）是 iPad Air 3 能装的最后一个 15.x，内核 xnu-8020.241.2~1
        RELEASE_ARM64_T8020，与 j81 15.8.8 的 xnu-8020.241.44~1 同 xnu-8020 分支。
        设备现装 26.7.3，所以现有流水的 verify_device_system 会对不上，见 docs/j217/macos12.md。

⚠ 未上机。t8020 的 macOS 补丁还没有；A12 也没有 checkm8，启动链需另走 usbliter8。
"""

DEVICE = {
    "id": "j217",
    "name": "iPad Air 3 (Wi-Fi)",
    "soc": "t8020",
    "model": "j217ap",
    "product": "iPad11,3",
    # 取自 15.7 DeviceTree 的 compatible / 属性；touch 是 hid-merge-personality
    "pmu": "d2652",
    "touch": "K1F19,5",
    "codec": "cs42l83",
    "charger": "d2355",
    # iPad Air 3 Wi-Fi 全系 3 GB；基址沿用 64 位 iOS 的 0x800000000
    "memory": {"base": 0x800000000, "size": 0xC0000000},

    "native": {
        "version": "15",
        "profile": "j217",
        "build": "19H12",
        "ipsw": "iPad_Spring_2019_15.7_19H12_Restore.ipsw",
        "rootfs_entry": "078-69783-013.dmg",
        # 相对 ipsw/cache/derived；15.7 的 iBoot 用 TheAppleWiki 密钥解密（不是 DFU 解密），
        # 再用 usbliter8 的 iboot_patchfinder 打了 image4 bypass（只有这 2 条，boot-args/CTRR 没匹配）。
        "ibss": "extracted/j217ap_ios15/iBSS.j217.patched.raw",
        "ibec": "extracted/j217ap_ios15/iBEC.j217.patched.raw",
    },
    # 照 j81 的 iPadOS 15 布局占位（Wi-Fi，无基带）：要等实机 slots identify 确认。
    "slices": {"system": 1, "data": 2, "hardware": 3, "preboot": 4, "update": 5},
    "donor_whitelist": "patches.device.j217.donor_whitelist",

    # SSH ramdisk 用 15.7 的 SSHRD；t7001 的 ramdisk_kernel patch 不能照搬到 t8020，暂不挂。
    "ramdisk": {"version": "15.7", "password": "alpine", "port": 2223},
}