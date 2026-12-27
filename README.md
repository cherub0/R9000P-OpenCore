# 拯救者 R9000P 2021H · Ventura 13.7.8

这台 82JQ 使用 Ryzen 7 5800H、AMD 核显和 Intel AX200。雷克沙 ARES 512GB 上运行 macOS，三星 PM981a 留给 Windows 11。ASUS adol U300 只提供备用引导和恢复环境。

**已验证拔掉 U 盘从内置盘启动。** 本文记录 82JQ、Ryzen 7 5800H（8 核）、RTX 3060 Laptop、AX200 和 Ventura 13.7.8 的组合。公开仓库只提供脱敏配置与文件校验清单，不能直接复制到 U 盘启动。其他机型要重新核对 ACPI 路径、核心数和网卡。

## BIOS 设置与注意事项

本机原厂 BIOS 为 GKCN65WW。开机时按 F2 或 Fn+F2 进入设置，先拍照记录原值。若 Windows 启用了 BitLocker 或设备加密，先确认自己能取回恢复密钥。切换安全启动状态可能触发恢复验证。

| 菜单 | 本机取值 | 注意事项 |
|---|---|---|
| Configuration → Graphics Device | **Dynamic Graphics** | 从 Discrete Graphic 切到混合显卡，给 macOS 使用 AMD 核显。RTX 3060 在这套 EFI 中禁用，先用内屏。 |
| Configuration → UMA Frame Buffer Size | **4G** | 切换到 Dynamic Graphics 后才出现。本机原厂菜单即可设置，无需刷 BIOS 或使用 UMAF。 |
| Security → Secure Boot | **Disabled** | 这是固件安全启动。关闭会降低启动链保护，也可能影响要求安全启动的 Windows 游戏。OpenCore 另有 SecureBootModel，本配置为 Disabled。 |
| Security → Device Guard | Disabled | 本机原值，未验证是否必须关闭。 |
| Boot → USB Boot | Enabled | 保留从备用盘进入 OpenCore 的能力。先用一次性启动菜单测试。 |

保存设置后再启动。不要为了显示 UMA 选项清除安全启动密钥、重置 TPM、改动 AMD PSP 或设置固件密码。若找不到启动项，先核对 USB Boot、分区表和入口文件，不要删除 Windows Boot Manager。

## 制作与安装顺序

1. **核对机型和磁盘。** 本机是 Legion 5 Pro 16ACH6H 对应的 R9000P 2021H，早期误选过 15ACH6H。先备份数据和原有 EFI。原装三星 PM981a 保留 Windows，用第二槽雷克沙装 macOS。两盘都是 512 GB，按型号确认目标，不能只看容量和磁盘号。本机通过 SSDT-DISABLE-NVME 屏蔽三星盘，其他机器先核对设备路径。
2. **按上表设置 BIOS，准备空 U 盘。** 本机 ASUS adol U300 32 GB 出厂 MBR 在固件菜单选中后会退回，备份盘内资料后改为 GPT 分区表和 FAT32 文件系统，卷标 OPENCORE。重新分区会清空目标盘。
3. **准备恢复环境。** 使用 OpenCorePkg 的 Utilities/macrecovery 获取 Ventura 恢复文件。本机安装结果为 13.7.8。把 BaseSystem.dmg 和 BaseSystem.chunklist 放到 U 盘根目录的 com.apple.recovery.boot 下。恢复安装需要联网，提前准备可用的有线网络。
4. **组装 EFI。** 以同机型配置为起点，核对 AMD 核心数补丁为 8 核，检查显卡和 NVMe 屏蔽表。自行生成本机 SMBIOS 信息，本机机型标识为 MacBookPro16,3。不要把公开模板改名后直接启动。核对每个启用项的文件路径，用同版 OpenCorePkg 的 Utilities/ocvalidate 检查完整的本地 config.plist。
5. **按本机直启布局放置文件。** 本机绕过 Bootstrap 的原因见下文。先在 U 盘完成验证，保留已知可启动的副本。

```text
OPENCORE/
├── EFI/BOOT/
│   ├── BOOTx64.efi       ← OpenCore.efi 主程序的副本
│   ├── OpenCore.efi
│   ├── config.plist      ← 本机完整配置
│   ├── ACPI/
│   ├── Drivers/
│   ├── Kexts/
│   ├── Resources/
│   └── Tools/
└── com.apple.recovery.boot/
    ├── BaseSystem.dmg
    └── BaseSystem.chunklist
```

6. **首次安装。** 用 F12 或 Fn+F12 选 ASUS，再选带 (dmg) 的恢复项。仅在首次安装且目标为空盘时，在磁盘工具中显示所有设备，确认雷克沙型号后使用 GUID 分区图与 APFS。已有系统只做引导维护时跳过抹盘和安装。重启后先选 macOS Install 续装，安装完成再选 macOS。
7. **按阶段排障。** 本机曾在安装恢复阶段关闭 NootedRed。进入已安装系统时启用 NootedRed，先禁用曾卡住的 AirportItlwm 2.3.0，确认桌面可用后再调网络。先用 itlwm + HeliPort 联网，再换为 Ventura 版 AirportItlwm 2.2.0，最后单独测试蓝牙。两种无线驱动不要同时启用。
8. **迁移到内置盘。** 在 U 盘验证启动、显示、键鼠和联网后，备份雷克沙 EFI 分区。把 U 盘的 EFI/BOOT 整目录复制到该分区的 EFI/BOOT，遇到已有同名文件先停下比对。不要把恢复镜像复制到内置 EFI，也不要操作三星盘的 Microsoft 目录。逐文件核验后关机，拔掉 U 盘，用 F12 选雷克沙，再选 macOS。最后分别验证 Windows Boot Manager 和备用 U 盘。

## 上游仓库与版本

同机型配置链接固定到本地参考副本对应的提交。组件版本取自本机归档和构建记录，项目主页用于追溯源码。实验构建即使版本号相同，二进制也可能不同，可对照 [文件哈希清单](files.sha256)。

| 来源 | 本机用途 |
|---|---|
| [williamgoods · R9000P NootedRed](https://github.com/williamgoods/Lenovo-R9000P2021H-Hackintosh-NootedRed/tree/035ac95903204d86199f81067850c1a5626dd6f8) · [long-zuyang · R9000P](https://github.com/long-zuyang/Lenovo-R9000P2021H-Hackintosh/tree/e2dd44459612eafb398c1443aac92a3dfa5ad0ae) | Ventura 版 EFI 基础与同机型上游，参考 ACPI、驱动和配置。 |
| [OpenCorePkg 1.0.8](https://github.com/acidanthera/OpenCorePkg/releases/tag/1.0.8) · [AMD Vanilla](https://github.com/AMD-OSX/AMD_Vanilla) | 引导核心、OpenRuntime、OpenCanopy、恢复与校验工具，以及 AMD 内核补丁参考。 |
| [Lilu](https://github.com/acidanthera/Lilu) · [NootedRed](https://github.com/ChefKissInc/NootedRed) | Lilu 1.7.3 与 NootedRed 0.9.0 实验组合，驱动 AMD 核显。 |
| [VirtualSMC](https://github.com/acidanthera/VirtualSMC) · [SMCAMDProcessor](https://github.com/trulyspinach/SMCAMDProcessor) | VirtualSMC 1.3.7、电池与光线传感器插件、AMD 处理器监控和电源管理。 |
| [AppleALC](https://github.com/acidanthera/AppleALC) · [BrightnessKeys](https://github.com/acidanthera/BrightnessKeys) | AppleALC 1.9.7，ALC287 使用 layout-id 13。BrightnessKeys 1.0.3 处理亮度键。 |
| [VoodooPS2](https://github.com/acidanthera/VoodooPS2) · [VoodooI2C](https://github.com/VoodooI2C/VoodooI2C) · [VoodooI2CHID](https://github.com/VoodooI2C/VoodooI2CHID) | PS/2 键盘与 I²C 触控板，主驱动分别为 2.3.7 和 2.9.1。 |
| [GUX-RyzenXHCIFix](https://github.com/RattletraPM/GUX-RyzenXHCIFix) · [RealtekRTL8111](https://github.com/Mieze/RTL8111_driver_for_OS_X) | Ryzen USB 初始化与 Realtek 有线网络。 |
| [AirportItlwm 2.2.0](https://github.com/OpenIntelWireless/itlwm/releases/tag/v2.2.0) | 当前 AX200 方案，使用 Ventura 构建，目录名 AirportItlwm22.kext，限定 Darwin 22。 |
| [pankrashin · Legion 5](https://github.com/pankrashin/legion-5-hackintosh/tree/80b579f16d269cec1f744a9d8b7cd8d68aea53fa) · [HeliPort](https://github.com/OpenIntelWireless/HeliPort) | 早期备用方案的 itlwm 2.3.0 来源与 HeliPort 1.5.0 客户端。 |
| [IntelBluetoothFirmware](https://github.com/OpenIntelWireless/IntelBluetoothFirmware) · [BlueToolFixup-FixA2DP 2.7.3](https://github.com/hexxyan/BlueToolFixup-FixA2DP/releases/tag/2.7.3) | IntelBluetoothFirmware 与 IntelBTPatcher 2.4.0。AirPods 测试使用社区分支及 -btlfxa2dpcheck，尚待听音验证。 |
| [RestrictEvents](https://github.com/acidanthera/RestrictEvents) · [FeatureUnlock](https://github.com/acidanthera/FeatureUnlock) | 已启用的 Lilu 插件，分别为 1.1.6 和 1.1.8。 |

## 日常开机

1. 日常可从雷克沙启动。需要临时切换时按 F12 或 Fn+F12，备用盘选 ASUS adol U300，Windows 选 Windows Boot Manager。
2. OpenCore 图形菜单选择 macOS 或 Macintosh HD。macOS Install 只用于续装，OPENCORE (external) (dmg) 是恢复镜像。不要选 OPENCORE (external)，它会再次进入自身并报 Already started。

## 直启布局与排障

两处都采用 EFI/BOOT 直启。BOOTx64.efi 与 OpenCore.efi 内容相同。标准 Bootstrap 曾触发 Already started。config.plist、ACPI、Drivers、Kexts、Resources 和 Tools 都跟主程序放在 EFI/BOOT 下，单独复制入口会找不到配置。保留屏蔽独显与三星盘的 SSDT。不要覆盖 Microsoft 引导目录。

菜单为 OpenCanopy GoldenGate，显示辅助项，等待 15 秒。保留 -v、keepsyms=1、debug=0x100，开机滚字正常。记录中的睡眠唤醒、高刷、外接视频和部分应用滚轮行为仍需单独验证。

## 配置演变

| Git 标签 | 对应的本机私有备份 | 变化 |
|---|---|---|
| heliport | heliport.zip | 205 个文件。NootedRed 与 itlwm 2.3.0，使用 HeliPort。早期 AirportItlwm 2.3.0 曾卡启动。 |
| lexar-snapshot | lexar-snapshot.zip | 207 个文件。改用 AirportItlwm22.kext 2.2.0，限制 Darwin 22，停用 itlwm。部署记录显示雷克沙写入成功，后续已确认拔 U 盘启动。 |
| usb-airpods | usb-airpods.zip | 209 个文件。加入社区 BlueToolFixup273.kext，切换至 2.7.3 并增加 -btlfxa2dpcheck。保留 2.7.2 文件。实际听音和重连仍待确认。 |
| unified-ventura | usb-airpods.zip | 雷克沙与 U 盘统一配置，已确认拔掉 U 盘启动。 |

2026-12-27 运行中的系统加载 NootedRed 0.9.0、AirportItlwm 2.2.0 和 BlueToolFixup 2.7.3。该次启动参数与 U 盘一致。U 盘进展报告的 HeliPort 阶段早于移动硬盘 R9000P_Lab 的内置部署和蓝牙测试记录。归档提交按演变顺序整理，提交时间为归档时间。

## 备份与回退

Git 中的 config.example.plist 已移除本机身份和部分私有字段，不能直接引导。files.sha256 只记录配置以外的文件。用 git diff lexar-snapshot usb-airpods 查看最后一次变更。snapshot.py 会在当前目录重新生成模板和清单，请在空目录运行。

完整 ZIP 在仓库同级 R9000P-private 中，含设备身份，未加密，不要公开。进入该目录执行 shasum -a 256 -c SHA256SUMS。另保留一份离线副本。备份不包含 macOS 系统、用户数据或恢复镜像。

如果两边同步后都不能启动，使用 Windows Boot Manager 进入 Windows。先保留 U 盘现状，再把已核验的 lexar-snapshot.zip 解压到临时目录，将其中 EFI/BOOT 整目录恢复到 ASUS 启动盘相同位置，保留恢复镜像。关机后 F12 选 ASUS，确认能进桌面再处理内置引导。不要依赖固定磁盘号、重置 NVRAM 或格式化系统盘。以后测试新驱动先改一处，验证后再同步。

## 2026-12-27 两处引导已同步

雷克沙内置 EFI 与 ASUS U 盘统一采用 unified-ventura 配置。同步前从内置盘回读的 207 个文件与 lexar-snapshot 全部一致，已存入同级私有目录 before-sync.zip。新增 BlueToolFixup273.kext 的两个文件并替换 config.plist 后，两边 EFI/BOOT 的 209 个文件 SHA-256 逐一相同，目录递归比较无差异，plist 语法通过。已卸载内置 EFI 分区。同步后用户已确认拔掉 U 盘可以从内置盘启动 macOS。今后仅凭驱动版本或启动参数无法区分引导来源。
