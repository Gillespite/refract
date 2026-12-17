"""覆盖 J217（iPad Air 3）原机 System 卷之前要快照的设备端路径。

规则同 device/n56/donor_whitelist。条目暂照 j81 的 macOS12 白名单，等 t8020 的 rootfs 补丁
把要读的原机文件定下来后再补。"""

WHITELIST = {
    "macos12": (
        "System/Library/CoreServices/SystemVersion.plist",
        # 本机个性化的 SEP 固件：覆盖 s1 后 ramdisk 加载 SEP（加密 Data、systembag）只能从快照取
        "usr/standalone/firmware/sep-firmware.img4",
        # Wi-Fi（BCM4377）、蓝牙、触控等用户态加载的固件（rootfs/finish.py 整目录拷）
        "usr/share/firmware",
        # 出厂数据：15 实际在 Hardware 卷，这里只是指过去的路径（快照为空）；收尾直接从 Hardware 卷拷
        "System/Library/Caches/com.apple.factorydata",
    ),
}


def union():
    seen = []
    for entries in WHITELIST.values():
        for entry in entries:
            if entry not in seen:
                seen.append(entry)
    return tuple(seen)


def covers(path):
    return any(path == e or path.startswith(e.rstrip("/") + "/") for e in union())
