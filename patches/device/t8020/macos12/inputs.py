"""J217（iPad Air 3 Wi-Fi）macOS 12 的 IPSW 派生输入。

从 iPadOS 15.7（19H12）的本地 IPSW 里按 BuildManifest 的本机 DeviceClass（j217ap）取：
  - kernelcache.release.ipad11（KernelCache）
  - Firmware/all_flash/DeviceTree.j217ap.im4p（DeviceTree）
再从 macOS 12.6（21G115）UniversalMac IPSW 取 kernelcache.release.mac13g 并解压。
路径与 j81 平行：extracted/j217ap_ios15/… 和 extracted/mac_21G115/…。
"""
import os
import shutil
import zipfile
from pathlib import Path

from core.tools import run

OUTPUTS = (
    "extracted/j217ap_ios15/kernelcache.release.ipad11",
    "extracted/j217ap_ios15/DeviceTree.j217ap.im4p",
    "extracted/mac_21G115/kernelcache.release.mac13g.raw",
)
COMPONENTS = dict(zip(OUTPUTS[:2], ("KernelCache", "DeviceTree")))
MAC_KC = "kernelcache.release.mac13g"


def generate_for(ctx):
    from patches.device.t8020.macos12.impl.native import extract
    for rel, component in COMPONENTS.items():
        dest = Path(ctx.derived_root) / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        extract(ctx, component, str(dest))
    raw = Path(ctx.derived_root) / OUTPUTS[2]
    if not raw.exists():
        raw.parent.mkdir(parents=True, exist_ok=True)
        im4p = raw.with_suffix("")
        with zipfile.ZipFile(ctx.ipsw_input("mac")) as archive, archive.open(MAC_KC) as source, \
                open(im4p, "wb") as out:
            shutil.copyfileobj(source, out, 8 << 20)
        run([ctx.tool("img4"), "-i", str(im4p), "-o", str(raw)])
        os.unlink(im4p)
