# 拯救者 R9000P 2021H · Ventura 13.7.8

这台 82JQ 使用 Ryzen 7 5800H、AMD 核显和 Intel AX200。雷克沙 ARES 512GB 上运行 macOS，三星 PM981a 留给 Windows 11。ASUS adol U300 只提供备用引导和恢复环境。

## 日常开机

1. 原厂 BIOS GKCN65WW 保留 Dynamic Graphics、UMA Frame Buffer Size 4G、Secure Boot Disabled、USB Boot Enabled。UMA 选项在切换为混合显卡后才显示。
2. 日常可从雷克沙启动。需要临时切换时按 F12 或 Fn+F12，备用盘选 ASUS adol U300，Windows 选 Windows Boot Manager。
3. OpenCore 图形菜单选择 macOS 或 Macintosh HD。macOS Install 只用于续装，OPENCORE (external) (dmg) 是恢复镜像。不要选 OPENCORE (external)，它会再次进入自身并报 Already started。

## 直启布局与排障

两处都采用 EFI/BOOT 直启。BOOTx64.efi 与 OpenCore.efi 内容相同。标准 Bootstrap 曾触发 Already started。config.plist、ACPI、Drivers、Kexts、Resources 和 Tools 都跟主程序放在 EFI/BOOT 下，单独复制入口会找不到配置。保留屏蔽独显与三星盘的 SSDT。不要覆盖 Microsoft 引导目录。

菜单为 OpenCanopy GoldenGate，显示辅助项，等待 15 秒。保留 -v、keepsyms=1、debug=0x100，开机滚字正常。记录中的睡眠唤醒、高刷、外接视频和部分应用滚轮行为仍需单独验证。

## 配置演变

| Git 标签 | 对应的本机私有备份 | 变化 |
|---|---|---|
| heliport | heliport.zip | 205 个文件。NootedRed 与 itlwm 2.3.0，使用 HeliPort。早期 AirportItlwm 2.3.0 曾卡启动。 |
| lexar-snapshot | lexar-snapshot.zip | 207 个文件。改用 AirportItlwm22.kext 2.2.0，限制 Darwin 22，停用 itlwm。部署记录显示雷克沙写入成功，后续已确认拔 U 盘启动。 |
| usb-airpods | usb-airpods.zip | 209 个文件。加入社区 BlueToolFixup273.kext，切换至 2.7.3 并增加 -btlfxa2dpcheck。保留 2.7.2 文件。实际听音和重连仍待确认。 |

2026-12-27 运行中的系统加载 NootedRed 0.9.0、AirportItlwm 2.2.0 和 BlueToolFixup 2.7.3。该次启动参数与 U 盘一致。U 盘进展报告的 HeliPort 阶段早于移动硬盘 R9000P_Lab 的内置部署和蓝牙测试记录。归档提交按演变顺序整理，提交时间为归档时间。

## 备份与回退

Git 中的 config.example.plist 已移除本机身份和部分私有字段，不能直接引导。files.sha256 只记录配置以外的文件。用 git diff lexar-snapshot usb-airpods 查看最后一次变更。snapshot.py 会在当前目录重新生成模板和清单，请在空目录运行。

完整 ZIP 在仓库同级 R9000P-private 中，含设备身份，未加密，不要公开。进入该目录执行 shasum -a 256 -c SHA256SUMS。另保留一份离线副本。备份不包含 macOS 系统、用户数据或恢复镜像。

如果两边同步后都不能启动，使用 Windows Boot Manager 进入 Windows。先保留 U 盘现状，再把已核验的 lexar-snapshot.zip 解压到临时目录，将其中 EFI/BOOT 整目录恢复到 ASUS 启动盘相同位置，保留恢复镜像。关机后 F12 选 ASUS，确认能进桌面再处理内置引导。不要依赖固定磁盘号、重置 NVRAM 或格式化系统盘。以后测试新驱动先改一处，验证后再同步。

## 2026-12-27 两处引导已同步

雷克沙内置 EFI 与 ASUS U 盘统一采用 unified-ventura 配置。同步前从内置盘回读的 207 个文件与 lexar-snapshot 全部一致，已存入同级私有目录 before-sync.zip。新增 BlueToolFixup273.kext 的两个文件并替换 config.plist 后，两边 EFI/BOOT 的 209 个文件 SHA-256 逐一相同，目录递归比较无差异，plist 语法通过。已卸载内置 EFI 分区。同步后用户已确认拔掉 U 盘可以从内置盘启动 macOS。今后仅凭驱动版本或启动参数无法区分引导来源。
