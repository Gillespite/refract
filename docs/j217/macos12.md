# J217 · macOS 12.6（在研，未上机）

**状态：只有骨架，不能安装。** 已做：设备识别、15.7 IPSW 输入、DeviceTree/KernelCache 提取、
`devices/j217.py` + `ports/j217.py` + 两个 base 补丁、`refract.py --device j217 list --target j217-macos12`。
未做：t8020 的内核 / DT / rootfs 补丁，A12 启动链，实机验证。

## 目标与底座

照 j81 已验证的路线：**iPadOS 15.7（19H12）内核 + macOS 12.6（21G115）用户态**，macOS 装在独立卷。
选 15.7 是因为它是 iPad Air 3 能装的最后一个 iPadOS 15；它的 XNU 和 j81 的 15.8.8 同一个 8020 分支，
离已有 macOS 12.6 补丁最近。它不是设备现在装的系统（26.7.3）。

| | j81（已跑通） | j217（本页） |
| --- | --- | --- |
| 设备 | iPad Air 2 `iPad5,3` / `j81ap` | iPad Air 3 `iPad11,3` / `j217ap` |
| SoC | A8X `t7001`，arm64（无 PAC） | A12 `t8020`，arm64e（有 PAC） |
| 内核 | iPadOS 15.8.8 19H422，`xnu-8020.241.44~1 RELEASE_ARM64_T7000` | iPadOS 15.7 19H12，`xnu-8020.241.2~1 RELEASE_ARM64_T8020` |
| 内核 / DT | `kernelcache.release.ipad5b` / `DeviceTree.j81ap.im4p` | `kernelcache.release.ipad11` / `DeviceTree.j217ap.im4p` |
| macOS KC | `kernelcache.release.mac13g` | 同一份（UniversalMac 12.6 21G115） |

需要的 IPSW、校验值和设备硬件表在 [README.md](README.md)。

## 已确认（本轮）

- 实机：`iPad11,3` / `J217AP` / `t8020` / arm64e，iPadOS **26.7.3 (23H131)**，已激活，正常 USB 模式（非 DFU）。
- 15.7 IPSW 已下载，sha256 与 ipsw.me 一致（见 README.md）；BuildManifest 的 `DeviceClass` 是 `j217ap`（2 条：Erase/Update）。
- macOS 12.6（21G115）UniversalMac IPSW 也已下载并校验（14,081,739,387 B，sha256 与 ipsw.me 一致）；
  取出 `kernelcache.release.mac13g.raw` 90,832,896 B（MH_MAGIC_64 arm64e）。
  `ctx.ensure_derived()` 已跑通：j217_kernel / j217_dt / mac_kernel 三项 derived 都在。
- 15.7 DeviceTree 与 KernelCache 已从 IPSW 取出并解包（`ipsw/cache/derived/extracted/j217ap_ios15/`）：
  - DT im4p 33,790 B → raw 193,980 B → `DeviceTree.j217ap.json` 476,499 B
  - KC im4p 16,973,009 B → raw 48,826,392 B，`file` 报 `Mach-O 64-bit executable arm64e`
  - kernel version 字串：`root:xnu-8020.241.2~1/RELEASE_ARM64_T8020`，Darwin 21.6.0
- `refract.py --device j217 list --target j217-macos12` 可以加载：现在选中 `dt.base`、`kc.j217_clean` 两个 base；
  `features=[]`，**不能跑 build/all**。
- 对 j217 内核跑过一次 KPlooshFinder：trustcache / AMFI sha1 / vnode_lookup / shellcode area / ret0 gadget /
  vnode_getpath / vnode_getattr 都找到，`vnode_close` 没找到（打印了 `Patching completed successfully`，仍以 0 退出）；
  这一点还没细分到 patch 层。
- 15.7 的 iBSS/iBEC/iBoot/LLB 已用 TheAppleWiki 的固件密钥（`reports/data/j217_15.7_firmware_keys.json`）解密并 LZFSE 解压。
  四份 im4p 的 fourcc 是 ibss/ibec/ibot/illb、密文不同，但解密解压后是同一份 2,005,424 B 的 iBoot 镜像
  （`iBoot-7459.140.15`）——15.7 这一代四个角色共用同一个 iBoot 镜像。
- 用 `usbliter8ra1n/tools/iboot_patchfinder.py` 跑 15.7 iBSS/iBEC：只找到 **2 个 patch**（image4_validate_property_callback
  的 bypass）；`CTRR lockdown — No CTRR MSR found`、`Boot-args pattern not found`。它是按 iOS 17–27 写的，
  15.7 的 iBoot 模式不一样。`iBoot64Patcher` 能识别 iOS 15 iBoot，但 `-n` 在 unlock nvram 处失败；
  不带 `-n` 在 patch_rsa_check 失败。已把只打了 image4 bypass 的 `iBSS.j217.patched.raw` /
  `iBEC.j217.patched.raw` 放进 derived；**还缺 CTRR / boot-args 的 15.7 适配，不能直接当启动链用**。

## 挡在前面的三件事

### 1. A12 不在 checkm8 范围 —— 现有启动链走不通，要换 usbliter8

Refract 现在的启动链在 `core/flow.py` 的 `send_chain()` / `_send_chain_once()`：
`gaster pwn` → irecovery 发 iBSS → iBEC → DT → TrustCache → KernelCache → `bootx`。
`gaster` 用的是 checkm8，只覆盖到 A11；**iPad Air 3 是 A12，pwn 不了**。

2026-06-18 公开的 **usbliter8** 是 A12/A13 的 SecureROM exploit（同一类 checkm8 式子，USB 控制器漏洞），
能在 A12 上拿到 PWND DFU。它不是纯软件：需要一块 **RP2350 板**（Waveshare RP2350 USB-A 等）和
Lightning→USB-A 线（USB-C 线常因脚位不同不可用）。当前这台 Mac 的 USB 上没有 RP2350 板
（ioreg 里只有 iPad、USB2.1 Hub、键鼠和 LDR2001 声卡），设备也没有进 DFU。

可参考的配套（放在 `references/`，只读）：`usbliter8`（exploit 本体）、`usbliter8ra1n`（iBoot/SPTM/TXM/
kernel patchfinder + SSH ramdisk）、`usbliter8-iboot-patchfinder`、`usbliter8-kernel-patchfinder`、
`ICH_A12_plus_Ramdisk`。`usbliter8ra1n` 的 README 设备表列了 iPad Mini 5 / iPad Air 3（A12, 26.5），
但该仓库自己也写着 full chain 还在等 RP2350 硬件；它的 patchfinder 是 pattern-based，声称覆盖 iOS 17–27。

要做的事：
1. 接 RP2350 板 → 设备进 DFU（**不要**用弄坏 LLB 的方式进 DFU）→ usbliter8 → 拔插回 Mac → 看到
   `CPID:8020 … PWND:[usbliter8]`；
2. 15.7 的 iBSS/iBEC 已有 image4 bypass；还要按 15.7 适配 CTRR / boot-args 的 iBoot 补丁（现在的 patchfinder 没匹配上）；
3. 改 `send_chain` 的 DFU 段：usbliter8ctl boot patched iBSS → iBEC → 其余沿用（或按 usbliter8ra1n 的 SSH ramdisk）；
4. 现有 `im4m` / APTicket 签名要不要保留，要看 usbliter8 这条链的校验流程。

### 2. native 对不上：设备是 26.7.3，底座要 15.7

`context.verify_device_system()` 会读设备 SystemA 的 `SystemVersion.plist`，并要求
`ProductBuildVersion == ctx.t["native"]["build"]`（这里是 19H12）。设备现在是 23H131，直接过不了；
`slots` 的 `VERSION_BY_BUILD` 也把 19H12 当作 native「15」。另外 15.7 已停止签名（ipsw.me signed=false），
正常恢复也回不到 15.7。

所以下一步要先选一条路并改流程：
- **A. 把设备弄回 15.7 / 用 15.7 当原机底座**：需要 usbliter8 绕过签名装载 15.7 的启动链，再用 Refract 装到卷上；
  没有 SHSH 时怎么做还要设计、验证。
- **B. 不依赖设备上的 15.7**：从 15.7 IPSW 直接生成 donor 快照（不读 SystemA），放宽 `verify_device_system`
  与 `slots` 对 native build 的假设。改动会更散。

### 3. j81 的补丁不能直接搬到 t8020

`patches/device/t7001/macos12` 共 63 个 `.py`、170 个不同的 `0xfffffff…` 虚拟地址。拿 j217 15.7 内核核对：

| 核对 | 结果 |
| --- | --- |
| t7001 `xnu_sites` 21 个挂点 | 14 个在 j217 内核 file-backed 段内，**0 个原指令字匹配**（7 个地址根本不在段内） |
| `xnu_sites.WORDS` 2 条 | 0 条匹配 |
| 170 个地址字面量 | 99 个落在 j217 内核段范围（范围一致不代表含义一致） |

也就是说 `kc.hw_model_identifier`、`kc.vm_max_address`、`kc.amfi_map_jit`、`xnu_sites`、kextport 的宿主
挂钩点、DT 补丁……全都要按 15.7 t8020 内核重新定位。设备树的机型值也要换（例如 `product` 没有
`product-soc-name`，CPU 是 2×vortex + 4×tempest，GPU 是 G11P）。

反过来，j81 为了 A8X 写的 LSE/PAC 陷入模拟、arm64e→arm64 改写，A12 原生支持（arm64e）——
这些可能要整段跳过，能省掉一部分工作；具体要逐项确认。

## 后续移植清单

- [ ] usbliter8/RP2350 拿到 PWND DFU（设备侧验证）
- [ ] 15.7 iBSS/iBEC 解密 + iBoot patchfinder 补丁 + 新启动链
- [ ] `xnu_sites`（t7001 的那个不能抄）：先拿 15.7 内核的符号 / 字符串 / 调用关系定位
- [ ] t8020 kernel 补丁：`kc.hw_model_identifier`、`vm_max_address`、`amfi_map_jit`、kext 集合种类、
      `apfs_*`、`rootfs` 相关…… 逐项重定位，写 t7001 同等模块
- [ ] t8020 DT 补丁：机身份、soc 名称、核心数、dram-type、蓝牙、背光
- [ ] macOS 12.6 rootfs / DSC / kextport 移植（system/macos12 的基础还在，但宿主挂钩点要新）
- [ ] `ramdisk_kernel`（j81 的 SSHRD 内核补丁不能直接用）
- [ ] slices 与 `slots identify` 实机确认（现在是照 j81 的 15 布局占位）
- [ ] 上机跑 `all` 和 `boot`，更新本文的可用/不可用表

## 现在怎么复现 / 验证

```sh
cd /Users/jill/Documents/workspace/project3/refract
.venv/bin/python tools/doctor.py --target j217-macos12      # 环境 audit，应 exit 0（iPhoneOS SDK 只是 WARN）
.venv/bin/python refract.py --device j217 list --target j217-macos12
```

预期 `list` 输出：

```text
[*] 目标 j217-macos12  features=[]
  [dt    ] base      core      dt.base
  [kc    ] base      core      kc.j217_clean
```

## 文件

- `devices/j217.py` — 机型 / native(15.7) / slices（占位） / ramdisk
- `ports/j217.py` — WIP port：`patch_groups=["device/t8020/macos12"]`、`features=[]`、derived 输入路径
- `patches/device/j217/donor_whitelist.py` — 照 j81 占位
- `patches/device/t8020/macos12/inputs.py` — 15.7 DT/KC + macOS KC 的派生
- `patches/device/t8020/macos12/impl/native.py` — 按 DeviceClass `j217ap` 从 BuildManifest 取组件
- `patches/device/t8020/macos12/dt/base.py` — `dt.base`
- `patches/device/t8020/macos12/kc/j217_clean.py` — `kc.j217_clean`