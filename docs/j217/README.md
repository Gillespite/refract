# iPad Air 3（J217AP）

iPad Air 3 Wi‑Fi（`iPad11,3` / `J217AP`，A12 `t8020`）。**在研，未上机**：只有设备和输入层的骨架，macOS 12.6 的补丁还没有移植。进度与阻塞见 [macos12.md](macos12.md)。

## 硬件（从 iPadOS 15.7 的 DeviceTree 读）

| 项目 | 值 |
| --- | --- |
| 商品名 / 型号 | iPad Air（第 3 代） / `iPad11,3` |
| 板号 | `J217AP`（BoardId 28，ChipID 32800 / 0x8020） |
| SoC | A12 `t8020`，2 × `apple,vortex` + 4 × `apple,tempest`，`arm64e` |
| GPU | `gpu,t8020`（G11P），featureset `APPLE5` |
| 内存 | 3 GB |
| 显示 | `parade,DP825` + `lcd,edp`，10.5" 2224×1668 |
| PMU | `pmu,d2652`（`pmu,spmi`） |
| 音频 codec | `cs42l83`，扬声器功放 `max98728`，Mikey `cs46l10` |
| 充电 IC | `d2355` |
| Wi‑Fi / 蓝牙 | `bcm4377`（PCIe） |
| 触摸 | `hid-merge-personality` = `K1F19,5`（字段先占位，尚未确认对应驱动） |

## 需要的 IPSW

| 用途 | 文件 | 大小 | sha256 |
| --- | --- | ---: | --- |
| 移植底座（iPadOS 15.7 / 19H12） | `iPad_Spring_2019_15.7_19H12_Restore.ipsw` | 5,857,794,467 | `336549f8c27f475679c05aa9d757b93987d3f215244059697bf9ca69719eec39` |
| 用户态（macOS 12.6 / 21G115） | `UniversalMac_12.6_21G115_Restore.ipsw` | 14,081,739,387 | `5113f8d3c77fd725ea6357ced5764bc57183d2d388492c58c46ff2729d0658e5` |

15.7 是 iPad Air 3 能装的最后一个 iPadOS 15（15.8.8 不发给它）。15.7 的 `kernelcache.release.ipad11` 是
`xnu-8020.241.2~1 RELEASE_ARM64_T8020`，与 j81 15.8.8 的 `xnu-8020.241.44~1 RELEASE_ARM64_T7000`
同属 xnu-8020，是目前最接近 j81 macOS 12.6 补丁的底座。

本机现在装的是 iPadOS 26.7.3（23H131），**不是** 15.7。要跑 j81 那种流程，这一层要先解决（见 macos12.md）。

## 关键设备信息（实机读到的）

- ProductType `iPad11,3`，HardwareModel `J217AP`，HardwarePlatform `t8020`，CPUArchitecture `arm64e`
- ECID `00000000001904e21489002e`（十进制 7042243471409198），UDID `00008020-001904E21489002E`
- 序列号 `DMPZWAQALMPD`，型号 `MUUJ2`（CH/A）
- iPadOS 26.7.3 / 23H131，已激活（Activated）；当前 USB 是正常模式（idProduct 0x12ab），不在 DFU
- DeviceTree（15.7）: `compatible` 里能看到 `arm-io,t8020`、`pmu,d2652`、`audio-control,cs42l83`、`charger,d2355`、`gpu,t8020`、`wlan-pcie,bcm4377`、`lcd,edp`。

## 文件

- `devices/j217.py` — 机型、native 底座、slices（照 j81 占位，待实机 `slots identify` 确认）
- `ports/j217.py` — macOS 12 的 WIP port（目前只有 base 补丁，`features=[]`）
- `patches/device/j217/donor_whitelist.py` — 快照白名单（照 j81 占位）
- `patches/device/t8020/macos12/inputs.py` — 从两份 IPSW 派生的输入
- `patches/device/t8020/macos12/{dt/base.py,kc/j217_clean.py}` — DT / KC 基底
