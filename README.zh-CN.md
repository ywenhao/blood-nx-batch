# NX Batch

[English](README.md) · **简体中文**

用 Blood 0.0.25 和 `pkg/ui` 编写的本地批处理工具。支持 Windows x64、macOS 15 及以上的 Apple Silicon 设备和 Linux。Blood 的 Windows 支持仍处于实验阶段。

界面和命令行在启动时读取系统的首选显示语言。中文环境（包括简体和繁体）显示简体中文，其他语言和无法识别的语言显示英文。修改系统语言后重新打开程序即可。工具标识、参数、文件名和已保存的设置保持不变。

![三栏工具和批量队列](docs/window.png)

## 使用

从 v0.1.1 起，所有平台的发布包都包含简体中文和英文。

1. 在 [Releases](https://github.com/ywenhao/nx-batch/releases/latest) 下载对应系统的便携包，解压后保留整个目录。Linux 运行 `nx-batch`，Windows 运行 `nx-batch.exe`，macOS 打开 `NX Batch.app`。macOS 包采用本机签名，未做 Apple 公证。Linux 转换容器需要 WebKitGTK 4.1，选择文件需要 KDialog 或 Zenity。
2. 在 XCI、NSP 或工具栏里选择操作，点击 **添加文件** 多选，或用 **添加文件夹** 递归扫描。可以切换工具继续添加，已入队的任务保留原有操作。
3. 选择输出目录和并发数，点击 **开始处理**。默认把结果放进源文件旁的 `NX Batch` 文件夹。每项任务在启动时读取当时的输出目录、压缩等级和线程预算。
4. 点文件名或状态查看详情，完成后点 **定位** 打开输出位置。暂停队列会停止派发新任务。取消会中断选定的任务，取消和失败的任务均可重试。

![四个生成的样例文件，三个运行，一个等待](docs/queue.png)

原文件始终保留。转换先写到输出目录内独立的临时文件夹，成功后再用系统提供的独占重命名发布结果。同名冲突会报错。正常取消和失败会清理临时目录。断电或强制结束进程可能留下 `.nx-batch-*` 目录。

## 压缩与并发

| 设置 | 范围 | 默认值 | 选择建议 |
| --- | --- | --- | --- |
| 压缩等级 | 1–19 | **18** | 标准 18 级通常更省空间。想缩短等待时间可调到 3 级。解压不传等级。 |
| 并发任务 | 1–10 | **3** | 单块机械硬盘建议从 1 开始。SSD 可按 CPU、内存和实际吞吐调整。 |

![鼠标移到压缩等级旁的问号即可查看说明](docs/level-help.png)

压缩等级是全局设置，适用于压缩和创建归档。调整并发数时不会中断正在运行的任务。每个新压缩任务会按可用处理器数和并发上限分配线程预算。界面设置保存在系统配置目录下的 `nx-batch/settings.json`，命令行独立使用默认值。

[nsz 的参数说明](https://github.com/nicoboss/nsz/blob/9223a3ad2d1a2c9cd5501ad45c5f49f78f8cec6b/nsz/ParseArguments.py#L9-L37) 和 [rom-converto 的 Switch 文档](https://github.com/DevYukine/rom-converto/blob/b0a14ba06d71d7274dbb22702ebb7d23b869c388/docs/consoles/switch.md) 都把 NSP/XCI 压缩默认等级设为 18。这里使用的 [转换工具会把高于 19 的等级限制到 19](https://github.com/DeLFuS77/NXPress/blob/1.7.45/internal/jobs/options.go#L596-L599)，因而界面和命令行只接受 1–19。[快速预设为 3 级](https://github.com/DeLFuS77/NXPress/blob/1.7.45/frontend/js/09-options.js#L94-L99)。

安装器能否读取压缩包还取决于格式和压缩模式。无损压缩也无法保证每个工具重建的容器头、填充和附属内容逐字节一致。请保留原始备份，并仅处理有权使用的数据。

## 操作

| 工具 | 行为 |
| --- | --- |
| XCI / NSP | XCI ↔ XCZ、NSP ↔ NSZ、XCI ↔ NSP。格式转换和压缩由独立的 NXPress 命令行程序完成。 |
| FAT32 分卷 | 流式拆成最大 4,294,901,760 字节的编号文件，保存到 `原文件名.parts` 文件夹，包含卷数和长度清单。合并时选择文件夹或首卷，也支持常用的 `.xc0`、`.ns0`、`.xci.00`、`.nsp.00`。外部分卷若没有清单，无法检测缺失的最后一卷。 |
| 合入更新与 DLC | 同一次选择的本体、更新和 DLC 合成一个容器。每款游戏单独添加一次，可排队处理多组。 |
| 提取更新分区 | 按 HFS0 结构读取 XCI 更新分区并复制原始文件。 |
| 其他工具 | 拆解多标题 NSP、校验容器、生成 SHA-256 文件、在副本上应用标准 IPS 补丁、创建和解包 NUP / NX。打包时选择一个带有程序目录结构的文件夹，输出位置必须在该文件夹之外。 |

分卷、合并分卷、SHA-256、IPS 和读取更新分区由 Blood 直接实现。其余容器处理调用独立的 [NXPress 1.7.45](https://github.com/DeLFuS77/NXPress/releases/tag/1.7.45)。程序依次使用环境变量 `NX_BATCH_ENGINE`、与主程序同目录的转换程序和系统 PATH。便携包已包含相应平台的转换程序和[第三方声明](docs/NOTICE.md)。仓库和便携包都不提供游戏、固件或密钥。受保护容器需要满足上游工具的本地读取条件。

本项目专注于文件处理。没有磁盘格式化、eMMC 存档导出、NRO 转发器生成或绕过系统版本检查的功能。

## 命令行

```sh
nx-batch --help
nx-batch --run sha256 --jobs 3 --out ./sums ./files
nx-batch --run split-nsp --out ./volumes ./source
nx-batch --run join-nsp --out ./restored ./volumes
nx-batch --run nsz --level 18 --jobs 3 --out ./compressed ./source
nx-batch --run ips --ips ./change.ips --out ./patched ./sample.bin
```

退出码 0 表示所有任务成功，1 表示存在处理错误或部分输入无法读取，2 表示参数无效或无匹配输入。命令行接受多条输入路径，`--part-size` 可指定分卷字节数。合入更新与 DLC 时，若有输入无法读取，整组将停止，避免生成缺少内容的包。

## 构建和测试

桌面界面、命令行、[打包脚本](scripts/portable.blood)和[端到端测试](tests/roundtrip.blood)都使用 Blood 编写。GitHub 的 [Linguist 语言列表](https://github.com/github-linguist/linguist/blob/main/lib/linguist/languages.yml)目前没有收录 `.blood`，因此仓库语言栏只统计了 C 平台适配代码和 Windows 交叉编译脚本。

安装 [Blood 0.0.25](https://github.com/anomalyco/blood/releases/tag/v0.0.25) 及 [pkg/ui 所需的原生依赖](https://github.com/anomalyco/blood/blob/v0.0.25/pkg/ui/README.md#add-it-to-a-project)。打包使用 `curl` 和系统归档工具。构建、测试和运行均无需安装 Python。

- Linux 需要 Clang 19+、Wayland、XCB、xkbcommon、FreeType、HarfBuzz、Fontconfig 的开发文件，以及 wgpu-native v29 和 Vulkan 驱动。建议安装 Noto Sans CJK SC。文件对话框使用 KDialog 或 Zenity。容器转换需要 WebKitGTK 4.1，例如 Ubuntu 的 libwebkit2gtk-4.1-0 或 Fedora 的 webkit2gtk4.1。打包需要 `tar`、`unzip` 和 `patchelf`。构建前可运行 `blood run scripts/portable.blood -- --renderer-only` 下载并校验 wgpu-native 压缩包。
- macOS 需要 Xcode Command Line Tools 16.3 或更新版本。
- Windows x64 使用 Linux 交叉编译。Blood 0.0.25 在原生 Windows 构建时会遇到 [ui.desktop 的上游问题](https://github.com/anomalyco/blood/issues/214)。在 x86-64 Linux 安装 Blood，执行 `blood pkg fetch` 和 `bash scripts/windows-cross.sh`。脚本校验 LLVM-MinGW 的 SHA-256，编译 Blood 导出的 Windows IR 和原生 C 源码。将 `build/nx-batch.exe` 放入 Windows 检出目录的同名位置。在安装了 Blood 0.0.25、LLVM 和 Windows SDK 的 x64 开发者终端中执行 `blood run scripts/portable.blood` 和 `blood run tests/roundtrip.blood -- dist/nx-batch-windows-x86_64/nx-batch.exe --engine`。这两个脚本可独立运行，无需链接 `ui.desktop`。

```sh
blood pkg fetch
blood check --frozen
blood lint --frozen
blood test --frozen
mkdir -p build
blood build --frozen --release --opt 3 -o build/nx-batch
blood run tests/roundtrip.blood -- build/nx-batch
blood run scripts/portable.blood
```

打包脚本从官方发布页下载固定版本的运行时依赖并校验 SHA-256，在 `dist/` 下生成便携目录和压缩包。用 `blood run scripts/portable.blood -- --binary 路径` 可指定其他构建产物。用 `blood run tests/roundtrip.blood -- <便携包内的主程序路径> --engine` 可同时测试 NUP 打包、校验及解包。所有测试均使用临时生成的输入。[三端自动构建流程](.github/workflows/native.yml)会解压生成的发布包，再运行上述测试。
