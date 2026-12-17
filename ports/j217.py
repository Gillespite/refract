"""J217（iPad Air 3 Wi-Fi）能装的系统。

目前只有 macOS 12.6 的在研骨架：device 配置、IPSW 输入、DT/KC 基底。
t8020 的内核/DT/rootfs 补丁还没有移植，patch_groups 里暂时只有 device/t8020/macos12 的 base，
features 是空的。**不要把这一版对真机跑 all/build**。完整路线见 docs/j217/macos12.md。
"""

PORTS = {
    "macos12": {
        # 移植完成后应改为：
        #   ["shared", "system/macos12", "device/j217", "device/t8020/macos12"]
        "patch_groups": ["device/t8020/macos12"],
        "userland": "mac",
        "kernel_family": "ios15",
        "input_builder": "patches.device.t8020.macos12.inputs",
        "derived": {
            "j217_kernel": "extracted/j217ap_ios15/kernelcache.release.ipad11",
            "j217_dt": "extracted/j217ap_ios15/DeviceTree.j217ap.im4p",
            "mac_kernel": "extracted/mac_21G115/kernelcache.release.mac13g.raw",
        },
        "kernel_ref": "j217_kernel",
        "source_profiles": {
            "mac": {"build": "21G115", "rootfs_entry": "078-70950-018.dmg",
                    "ipsw": "UniversalMac_12.6_21G115_Restore.ipsw"},
        },
        # 只有基底（dt / kc）；t8020 的 transform 补丁尚未编写，features 暂为空。
        "bases": {"dt": "dt.base", "kc": "kc.j217_clean"},
        "features": [],
        "patches": [],
    },
}
