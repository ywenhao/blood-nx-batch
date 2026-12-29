# NX Batch

**English** · [简体中文](README.zh-CN.md)

NX Batch is a desktop app for converting, compressing, splitting and verifying XCI and NSP files in batches. Queue several operations in one window and keep your source files intact. It runs on Linux, macOS 15 or later on Apple silicon, and Windows x64. Blood's Windows support is experimental.

At startup, the app and command line use **Simplified Chinese** when the system's primary display language is Chinese, including Traditional Chinese locales. All other languages, including unknown locales, use **English**. Restart the app after changing the system language. Tool IDs, command-line options, filenames and saved preferences stay the same.

![NX Batch with the XCI, NSP and Tools panels above the queue](docs/window-en.png)

## Quick start

Download the package for your platform from [Releases](https://github.com/ywenhao/nx-batch/releases/latest). Version 0.1.1 and later include both English and Simplified Chinese. Extract the package and keep the entire folder together.

| Platform | Launch | Requirements |
| --- | --- | --- |
| Linux x64 | `nx-batch` | Vulkan, WebKitGTK 4.1 for conversions, and KDialog or Zenity for file selection |
| macOS 15+ on Apple silicon | `NX Batch.app` | The app is ad hoc signed and has no Apple notarization. |
| Windows x64 | `nx-batch.exe` | Keep the bundled converter next to the executable. |

1. Choose an operation under **XCI**, **NSP** or **Tools**. Use **Add files** for multiple files or **Add folder** to scan a directory recursively. You can switch tools and add more jobs. Each queued job keeps its original operation.
2. Choose the **Output folder** and **Parallel jobs**, then click **Start batch**. By default, each result goes in an `NX Batch` folder next to its source. Jobs use the output folder, compression level and thread budget in effect when they start.
3. Click a filename or status to see details. Click **Show** to locate the result. **Pause queue** lets active jobs finish and holds the rest. You can cancel individual jobs or the whole queue, then retry failed or canceled jobs.

![Three sample files running in parallel and a fourth waiting in the queue](docs/queue-en.png)

NX Batch writes each job to a temporary directory inside the output folder. After the job succeeds, an exclusive rename places the result in its final location. If a file with the same name exists, the job fails and preserves that file. Failed or canceled jobs clean up their temporary data. A power loss or forced exit may leave `.nx-batch-*` directories behind.

## Compression and parallel jobs

| Setting | Range | Default | When to change it |
| --- | --- | --- | --- |
| Compression level | 1–19 | **18** | Standard (18) generally saves more space. Use Fast (3) for shorter compression times. Decompression ignores this setting. |
| Parallel jobs | 1–10 | **3** | Try 1 on a single hard disk. On an SSD, adjust based on CPU load, memory and throughput. |

![Hover over the question mark to compare Fast and Standard compression](docs/level-help-en.png)

The compression level applies to compression and archive creation. Changing the parallel job limit leaves running jobs alone. Each new compression job gets a thread budget based on the processor count and job limit. The desktop app stores preferences in `nx-batch/settings.json` under the system configuration directory. The command line uses independent defaults.

Both [nsz](https://github.com/nicoboss/nsz/blob/9223a3ad2d1a2c9cd5501ad45c5f49f78f8cec6b/nsz/ParseArguments.py#L9-L37) and [rom-converto](https://github.com/DevYukine/rom-converto/blob/b0a14ba06d71d7274dbb22702ebb7d23b869c388/docs/consoles/switch.md) default to level 18 for NSP/XCI compression. The bundled converter [caps the level at 19](https://github.com/DeLFuS77/NXPress/blob/1.7.45/internal/jobs/options.go#L596-L599) and uses [level 3 for its fast preset](https://github.com/DeLFuS77/NXPress/blob/1.7.45/frontend/js/09-options.js#L94-L99).

Installer support depends on the format and compression mode. Even with lossless compression, tools may reconstruct headers, padding or extra content differently. Keep backups and only process data you have permission to use.

## Operations

| Tool | What it does |
| --- | --- |
| XCI / NSP | Convert XCI ↔ XCZ, NSP ↔ NSZ or XCI ↔ NSP. |
| Split and join | Stream numbered parts of up to 4,294,901,760 bytes for FAT32. The `<filename>.parts` folder includes a manifest with the part count and sizes. To join, select the folder or first part. Common external suffixes include `.xc0`, `.ns0`, `.xci.00` and `.nsp.00`. Without a manifest, a missing last part may go undetected. |
| Merge updates & DLC | Select the base, updates and DLC together to produce one container. Add each title separately to queue multiple groups. |
| Extract update files | Read the XCI update partition as HFS0 and copy its original files. |
| Other tools | Split multi-title NSPs, verify containers, generate SHA-256 files, apply standard IPS patches to copies, and create or extract NUP and NX archives. To create an archive, choose a folder with the expected application structure and an output location outside it. |

NX Batch implements splitting, joining, SHA-256, IPS patching and update partition extraction directly in Blood. Other operations use the standalone [NXPress 1.7.45](https://github.com/DeLFuS77/NXPress/releases/tag/1.7.45) command-line converter. The app checks `NX_BATCH_ENGINE` first, then the executable directory, then the system `PATH`. Portable packages include the converter and [third-party notices](docs/NOTICE.md). The repository and packages contain no games, firmware or keys. Protected containers require the local prerequisites of the upstream tool.

The app is limited to file operations. Disk formatting, eMMC save export, NRO forwarder creation and bypassing system version checks are outside its scope.

## Command line

```sh
nx-batch --help
nx-batch --run sha256 --jobs 3 --out ./sums ./files
nx-batch --run split-nsp --out ./volumes ./source
nx-batch --run join-nsp --out ./restored ./volumes
nx-batch --run nsz --level 18 --jobs 3 --out ./compressed ./source
nx-batch --run ips --ips ./change.ips --out ./patched ./sample.bin
```

Pass multiple input paths to one command. Use `--part-size` to specify the number of bytes per part. When merging updates and DLC, an unreadable input stops the whole group to avoid producing an incomplete container.

| Exit code | Meaning |
| --- | --- |
| `0` | All jobs succeeded. |
| `1` | A job failed or some inputs could not be read. |
| `2` | Invalid arguments or no matching inputs. |

## Build and test

The desktop UI, CLI, [packager](scripts/portable.blood) and [end-to-end tests](tests/roundtrip.blood) are written in Blood. GitHub's [Linguist language list](https://github.com/github-linguist/linguist/blob/main/lib/linguist/languages.yml) currently omits `.blood` files, so the language bar only counts the C platform helpers and the Windows cross-build script.

Install [Blood 0.0.25](https://github.com/anomalyco/blood/releases/tag/v0.0.25) and the [native dependencies for `pkg/ui`](https://github.com/anomalyco/blood/blob/v0.0.25/pkg/ui/README.md#add-it-to-a-project). Packaging uses `curl` and the system archive tools. Building, testing and running NX Batch require no Python installation.

- **Linux** requires Clang 19+, the development files for Wayland, XCB, xkbcommon, FreeType, HarfBuzz and Fontconfig, plus wgpu-native v29 and a Vulkan driver. Install KDialog or Zenity for file selection and WebKitGTK 4.1 (`libwebkit2gtk-4.1-0` on Ubuntu or `webkit2gtk4.1` on Fedora) for conversions. Packaging uses `tar`, `unzip` and `patchelf`. Run `blood run scripts/portable.blood -- --renderer-only` to download and verify the wgpu-native archive before building. Noto Sans CJK SC is recommended for Chinese text.
- **macOS** requires Xcode Command Line Tools 16.3 or later.
- **Windows x64** uses a Linux cross-build due to an [upstream `ui.desktop` issue](https://github.com/anomalyco/blood/issues/214) in Blood 0.0.25. On x86-64 Linux, run `blood pkg fetch` and `bash scripts/windows-cross.sh`. The script verifies LLVM-MinGW by SHA-256 and compiles the Windows IR and native C sources. Copy `build/nx-batch.exe` to the same path in a Windows checkout. In an x64 developer shell with Blood 0.0.25, LLVM and the Windows SDK, run `blood run scripts/portable.blood` and `blood run tests/roundtrip.blood -- dist/nx-batch-windows-x86_64/nx-batch.exe --engine`. Both scripts run independently of `ui.desktop`.

For Linux or macOS, run the following from the repository root.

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

The packager downloads pinned dependencies from their official releases, verifies SHA-256 digests and writes a portable folder and archive to `dist/`. To package a different build, use `blood run scripts/portable.blood -- --binary PATH`. Run `blood run tests/roundtrip.blood -- <path-to-packaged-executable> --engine` to include NUP creation, verification and extraction. Tests generate disposable inputs. The [three-platform workflow](.github/workflows/native.yml) runs these checks on freshly extracted archives.
