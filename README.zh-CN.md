<div align="center">

<img src="assets/icon.png" alt="Blood NX Batch 图标" width="112">

# Blood NX Batch

[English](README.md) · **简体中文**

</div>

Blood NX Batch 是一款完全使用 [Blood 0.0.30](https://github.com/anomalyco/blood/releases/tag/v0.0.30) 与 `pkg/ui` 编写的本地桌面与命令行批处理工具，用于批量转换、压缩、拆分、合并、打补丁和校验 XCI 与 NSP 文件。支持 Linux x64、macOS 15+（Apple Silicon）和 Windows x64（Blood 的 Windows 支持仍处于实验阶段）。

- **100% 纯 Blood 实现，零外部转换器：** 全部 21 项功能——包括查表加速的 FIPS 197 AES-128（ECB/CTR/XTS）、Slicing-by-4 RFC 3720 CRC-32C、Switch 密钥派生、PFS0/HFS0/XCI/NCA3/NCA2/CNMT/BKTR 容器解析与构建、NCZ v1 压缩与无密钥解压（支持实心 Zstd 与 `NCZBLOCK` v2 随机块）、NUPv1（支持内容去重与 OunceCake 多包目录结构）、净室实现 NX（`NXAR` v0.2/v0.3）、桌面界面、命令行、原子发布、图标生成器、三端打包脚本、Windows 交叉编译脚本、全套测试与性能基准——全部由纯 Blood 原生实现，不再捆绑任何第三方可执行文件，零 C/C++/Rust/Shell/Python 代码。
- **暗色 / 浅色 / 跟随系统与多主题色：** 默认使用暗色模式与贴合 Blood 品牌的**血红色（`#DC1F3A`）**主题，支持一键切换 **系统 / 暗色 / 浅色** 外观模式（同步原生窗口标题栏外观），并在**血红、绿色、蓝色**三种主题色间自由切换，全部配色均通过 WCAG AA 对比度自动化校验。
- **系统语言自动识别与即时切换：** 启动默认跟随系统显示语言——中文系统（包含简体和繁体）自动显示简体中文，其他所有语言及无法识别的语言全部使用英文；同时可在右上角齿轮弹窗内即时切换**系统 / English / 中文**。工具标识、命令行参数、文件名和配置字段在语言切换后保持一致。

![Blood NX Batch 默认血红暗色界面](docs/window.png)

![Blood NX Batch 浅色主题与齿轮设置弹窗](docs/window-light.png)

## 快速开始

前往 [Releases](https://github.com/ywenhao/blood-nx-batch/releases/latest) 下载对应系统的便携包，使用 `SHA256SUMS` 校验完整性，解压后保留整个目录。

| 平台 | 启动程序 | 运行要求 |
| --- | --- | --- |
| Linux x64（`.tar.xz`） | `blood-nx-batch` | Vulkan、文件选择需要 KDialog 或 Zenity（无需 WebKitGTK 或任何外部转换器） |
| macOS 15+（Apple Silicon，`.zip`） | `Blood NX Batch.app` | 采用本机 Ad Hoc 签名，未进行 Apple 公证 |
| Windows x64（`.zip`） | `blood-nx-batch.exe` | 单文件自包含，无需外部转换器 |

1. 点击 **并发任务** 右侧的齿轮图标打开轻量设置弹窗，可随时切换**系统 / 暗色 / 浅色**外观模式（默认暗色）、选择**血红 / 绿色 / 蓝色**主题色，或切换**系统 / English / 中文**界面语言。
2. 在 **XCI**、**NSP** 或 **工具** 栏中选择操作，点击 **添加文件** 多选，或用 **添加文件夹** 递归扫描。可随时切换工具继续入队，已入队任务保留原有操作。
3. 设置 **输出目录** 与 **并发任务** 上限，点击 **开始处理**。默认输出至源文件旁的 `Blood NX Batch` 文件夹。每个任务在启动时锁定当时的输出目录、压缩等级与线程预算。
4. 点击文件名或状态查看详情，完成后点击 **定位** 打开结果目录。**暂停队列** 会让运行中的任务自然完成并暂停派发后续任务；支持单独取消、取消全部以及重试失败或已取消任务。

![Blood NX Batch 并行运行 3 个任务与等待队列](docs/queue.png)

原文件始终保持不变。每项任务先写入输出目录内的私有临时目录，完成后通过系统原子独占重命名发布结果（Linux 使用 `renameat2(RENAME_NOREPLACE)`，macOS 使用 `renamex_np(RENAME_EXCL)`，Windows 使用 `MoveFileW`）。同名冲突会报错并保留原有文件；失败或取消的任务会自动清理临时目录。

## 压缩与并发

| 设置 | 范围 | 默认值 | 选择建议 |
| --- | --- | --- | --- |
| 压缩等级 | 1–19 | **18** | 标准 18 级通常更省空间；想缩短压缩时间可调至快速 3 级。解压操作忽略该设置。 |
| 并发任务 | 1–10 | **3** | 单块机械硬盘建议从 1 开始；SSD 可结合 CPU 核心数、内存和磁盘吞吐调整。 |

![压缩等级说明浮层，对比快速 3 级与标准 18 级](docs/level-help.png)

界面偏好（系统/暗色/浅色、主题色、语言模式、压缩等级、并发上限与输出目录）以原子写入方式保存在系统配置目录下的 `blood-nx-batch/settings.json`（首次启动自动兼容读取旧版 `nx-batch/settings.json`）。命令行始终跟随系统语言并使用独立默认参数。

[nsz](https://github.com/nicoboss/nsz/blob/9223a3ad2d1a2c9cd5501ad45c5f49f78f8cec6b/nsz/ParseArguments.py#L9-L37) 与 [rom-converto](https://github.com/DevYukine/rom-converto/blob/b0a14ba06d71d7274dbb22702ebb7d23b869c388/docs/consoles/switch.md) 均将 NSP/XCI 压缩默认等级设为 18。Blood NX Batch 将 1–19 级映射到 Blood 原生 `std.compress.zstd` 窗口大小（`window_log` 12–23），其中 3 级为快速预设、18 级为标准预设。

请务必保留原始备份，并仅处理您有权使用的数据。

## 操作说明

| 工具 | 功能 |
| --- | --- |
| XCI / NSP | 支持 XCI ↔ XCZ、NSP ↔ NSZ、XCI ↔ NSP 批量转换与压缩。 |
| FAT32 分卷与合并 | 流式拆分为最大 4,294,901,760 字节的编号分卷，保存至 `原文件名.parts` 并生成 `.blood-nx-batch.json` 清单（兼容读取旧版 `.nx-batch.json`）。合并支持选择文件夹、首卷 `00`、`.xc0`、`.ns0`、`.xci.00`、`.nsp.00` 及 `.001`。 |
| 合入更新与 DLC | 将同批选择的本体、更新和 DLC 合并为单个容器；可按游戏分批加入队列。 |
| 提取更新分区 | 按 HFS0 结构解析 XCI `update` 分区并安全复制原始文件（严格拒绝路径穿越与异常头结构）。 |
| 其他工具 | 拆解多标题 NSP、校验容器、生成 `.sha256` 校验文件、在副本上应用标准 IPS 补丁（支持 RLE 与 EOF 截断）、打包或解包 NUP / NX 归档。 |

全部 21 项操作均由纯 Blood 原生执行，不再依赖任何外部转换器（详见[第三方声明](docs/NOTICE.md)）。其中解压（`unnsz`、`unxcz`）、容器互转（`xci-nsp`、`nsp-xci`）、分卷与合并、提取更新分区、容器校验（`verify`）、SHA-256、IPS 补丁以及 NUP / NX 打包与解包**完全无需密钥**。需要解密 NCA 头或内容的操作（`nsz`、`xcz`、`pack-nsp`、`pack-xci`、`unpack`）会依次从环境变量 `BLOOD_NX_BATCH_KEYS` / `BLOOD_NX_BATCH_TITLE_KEYS`（支持文件路径或目录）、当前目录、主程序同目录以及 `~/.switch/` 查找本地 `prod.keys`（或 `keys.txt`）与可选的 `title.keys`。本仓库不含任何游戏、固件或密钥。

## 命令行

```sh
blood-nx-batch --version
blood-nx-batch --help
blood-nx-batch --run sha256 --jobs 3 --out ./sums ./files
blood-nx-batch --run split-nsp --out ./volumes ./source
blood-nx-batch --run join-nsp --out ./restored ./volumes
blood-nx-batch --run nsz --level 18 --jobs 3 --out ./compressed ./source
blood-nx-batch --run ips --ips ./change.ips --out ./patched ./sample.bin
```

支持单次传入多条路径，并可通过 `--part-size` 指定分卷字节数。退出码：`0` 表示全部成功，`1` 表示存在任务失败或部分输入不可读，`2` 表示参数无效或无匹配输入。

## 构建、测试与性能基准

安装 [Blood 0.0.30](https://github.com/anomalyco/blood/releases/tag/v0.0.30) 与 [`pkg/ui` 所需的原生依赖](https://github.com/anomalyco/blood/blob/v0.0.30/pkg/ui/README.md#add-it-to-a-project)。

- **Linux：** 需要 Clang 19+、LLD（`lld`）、Wayland、XCB、xkbcommon、FreeType、HarfBuzz、Fontconfig、D-Bus、wgpu-native v29、Vulkan 驱动、`curl`、`tar`、`xz-utils`、`unzip`、`patchelf`、`binutils`（`strip`）以及 KDialog 或 Zenity。建议安装 Noto Sans CJK SC 字体。构建前可执行 `blood run scripts/portable.blood -- --renderer-only` 下载并校验 wgpu-native。
- **macOS：** 需要 Xcode Command Line Tools 16.3 或更新版本（Apple Clang 17+）。
- **Windows x64：** 受上游 `ui.desktop` 在 MSVC Clang 下的 [anomalyco/blood#214](https://github.com/anomalyco/blood/issues/214) 影响，在 x64 Linux 上运行纯 Blood 交叉编译脚本 `blood run scripts/windows_cross.blood` 即可生成带原生 `VERSIONINFO` 与 `assets/icon.ico` 图标资源的 `build/blood-nx-batch.exe`；在 Windows 上运行 `blood run scripts/portable.blood` 和 `blood run tests/roundtrip.blood -- dist/blood-nx-batch-windows-x86_64/blood-nx-batch.exe` 完成打包与测试。

完整验证、基准、构建和打包流程：

```sh
blood pkg fetch
blood check --frozen
blood lint --frozen
blood test --frozen
blood test --frozen --release
blood test --frozen --guard
blood bench --samples 15
mkdir -p build
blood build --frozen --release --opt z --lto full -o build/blood-nx-batch
blood run scripts/portable.blood
blood run tests/roundtrip.blood -- dist/blood-nx-batch-linux-x86_64/blood-nx-batch
```

使用纯 Blood 重新生成全平台图标资源（`assets/icon.png`、`assets/icon.ico`、`assets/AppIcon.icns`）：

```sh
blood run scripts/icon.blood --release -- assets
```

测试体系涵盖全模块单元测试、全部 6 组暗/浅 × 红/绿/蓝配色的 WCAG 2.1 对比度数学验证、`@budget(max_heap_allocs: 0)` 零堆分配矢量图标验证、全部 12 种外观/语言组合的无头 UI 渲染测试、`pkg/verify` 属性测试、O(1) 索引队列状态机的穷举有限状态模型检测、`std.sim.sim_fs_cut_sweep` 断电崩溃一致性扫描，以及[三端自动构建流程](.github/workflows/native.yml)中对解压后真实发布包的完整端到端验证。
