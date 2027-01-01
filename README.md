<div align="center">

<img src="assets/icon.png" alt="Blood NX Batch icon" width="112">

# Blood NX Batch

**English** · [简体中文](README.zh-CN.md)

</div>

Blood NX Batch is a native desktop and command-line app written completely in [Blood 0.0.30](https://github.com/anomalyco/blood/releases/tag/v0.0.30) for converting, compressing, splitting, joining, patching, and verifying XCI and NSP files in batches. Queue multiple operations in one window while keeping every source file intact. It runs on Linux x64, macOS 15+ on Apple silicon, and Windows x64 (Blood's Windows support is experimental).

- **100% Pure Blood — zero external converter:** Every single one of the 21 operations — including FIPS 197 AES-128 (ECB/CTR/XTS), RFC 3720 CRC-32C, Nintendo Switch key derivation, PFS0/HFS0/XCI/NCA3/NCA2/CNMT/BKTR container handling, NCZ v1 compression & keyless solid/`NCZBLOCK` v2 decompression, NUPv1 (with content deduplication and OunceCake multi-package layout), clean-room NX (`NXAR` v0.2/v0.3), desktop UI, CLI, atomic publisher, icon generator, packager, Windows cross-builder, tests, and benchmarks — is implemented natively in Blood with zero bundled third-party binaries and zero C, C++, Rust, shell, or Python code.
- **Appearance & themes:** Dark mode by default with instant **Auto / Dark / Light** switching (including native window chrome and system theme detection for Auto) and three selectable theme colors — **Blood Red** (default, `#DC1F3A`), **Green**, and **Blue** — all verified against WCAG AA contrast ratios.
- **Automatic & live bilingual UI:** Follows the system display language by default — Simplified Chinese on Chinese locales (including Traditional Chinese) and English for all other or unknown locales — plus instant **Auto / English / 中文** switching inside the top-right gear popover. Tool IDs, command-line options, filenames, and saved settings stay consistent across languages.

![Blood NX Batch in default Blood Red dark mode](docs/window-en.png)

![Blood NX Batch in Light mode with the gear settings popover open](docs/window-light-en.png)

## Quick start

Download the portable package for your platform from [Releases](https://github.com/ywenhao/blood-nx-batch/releases/latest), verify it against `SHA256SUMS`, and keep the extracted folder together.

| Platform | Launch | Requirements |
| --- | --- | --- |
| Linux x64 (`.tar.xz`) | `blood-nx-batch` | Vulkan and KDialog or Zenity for file selection (no WebKitGTK or external converter required) |
| macOS 15+ on Apple silicon (`.zip`) | `Blood NX Batch.app` | Ad hoc signed without Apple notarization |
| Windows x64 (`.zip`) | `blood-nx-batch.exe` | Self-contained executable (no external converter required) |

1. Click the gear button next to **Parallel jobs** to switch **Auto / Dark / Light** appearance (defaults to Dark), choose a theme color (**Red**, **Green**, or **Blue**), or pick **Auto / English / 中文** language.
2. Select an operation under **XCI**, **NSP**, or **Tools**. Click **Add files** for multiple files or **Add folder** to scan recursively. You can switch tools and keep adding jobs — every queued job retains its original operation.
3. Choose the **Output folder** and **Parallel jobs**, then click **Start batch**. By default, outputs go into a `Blood NX Batch` folder beside each source file. Jobs capture the output folder, compression level, and thread budget when they start.
4. Click a filename or status to inspect details. Click **Show** to locate finished outputs. **Pause queue** lets active jobs finish while holding queued items. Cancel individual jobs or the whole queue, and retry failed or canceled items at any time.

![Three parallel jobs running with a fourth queued in Blood NX Batch](docs/queue-en.png)

Blood NX Batch stages every job inside a private temporary directory inside the output folder and publishes finished files or directories exclusively without overwriting existing targets (`renameat2(RENAME_NOREPLACE)` on Linux, `renamex_np(RENAME_EXCL)` on macOS, `MoveFileW` on Windows). If a destination already exists, the job fails and preserves the existing file. Failed or canceled jobs clean up their staging directories automatically.

## Compression and parallel jobs

| Setting | Range | Default | When to change it |
| --- | --- | --- | --- |
| Compression level | 1–19 | **18** | Standard (18) generally saves more space. Fast (3) shortens compression time. Decompression ignores this setting. |
| Parallel jobs | 1–10 | **3** | Start at 1 on a single HDD. On an SSD, tune based on CPU cores, memory, and disk throughput. |

![Compression level tooltip comparing Fast (3) and Standard (18)](docs/level-help-en.png)

Preferences (theme, accent color, language mode, compression level, parallel limit, and output directory) are saved atomically in `blood-nx-batch/settings.json` under your system configuration directory (automatically migrating existing `nx-batch/settings.json` settings on first launch). The CLI always follows the system locale and uses independent option defaults.

Both [nsz](https://github.com/nicoboss/nsz/blob/9223a3ad2d1a2c9cd5501ad45c5f49f78f8cec6b/nsz/ParseArguments.py#L9-L37) and [rom-converto](https://github.com/DevYukine/rom-converto/blob/b0a14ba06d71d7274dbb22702ebb7d23b869c388/docs/consoles/switch.md) default to level 18 for NSP/XCI compression. Blood NX Batch maps levels 1–19 to native Blood `std.compress.zstd` window sizes (`window_log` 12–23) with level 3 as the fast preset and level 18 as the standard preset.

Installer compatibility depends on format and compression mode. Keep backups and only process files you have permission to use.

## Operations

| Tool | What it does |
| --- | --- |
| XCI / NSP | Convert XCI ↔ XCZ, NSP ↔ NSZ, or XCI ↔ NSP. |
| Split and join | Stream numbered parts up to 4,294,901,760 bytes for FAT32 into `<filename>.parts` with a `.blood-nx-batch.json` manifest (legacy `.nx-batch.json` manifests are also supported). Joining accepts the folder, part `00`, `.xc0`, `.ns0`, `.xci.00`, `.nsp.00`, or `.001`. |
| Merge updates & DLC | Combine the base image with updates and DLC into a single container. Add each title group separately to queue multiple merges. |
| Extract update files | Parse the XCI `update` partition as HFS0 and extract original files safely (rejecting path traversal and malformed tables). |
| Other tools | Split multi-title NSPs, verify containers, generate `.sha256` files, apply standard IPS patches (including RLE and EOF truncation) to copies, and create or extract NUP / NX archives. |

All 21 operations run natively in pure Blood with no bundled converter binary (see [third-party notices](docs/NOTICE.md)). Decompression (`unnsz`, `unxcz`), container re-packing (`xci-nsp`, `nsp-xci`), splitting, joining, HFS0 firmware extraction, container verification (`verify`), SHA-256 hashing, IPS patching, and NUP/NX packing & unpacking work **completely keyless**. Operations that decrypt NCA headers or content (`nsz`, `xcz`, `pack-nsp`, `pack-xci`, `unpack`) look for your local `prod.keys` (or `keys.txt`) and optional `title.keys` in `BLOOD_NX_BATCH_KEYS` / `BLOOD_NX_BATCH_TITLE_KEYS` (file or folder), the current directory, the executable directory, and `~/.switch/`. This repository contains no games, firmware, or keys.

## Command line

```sh
blood-nx-batch --version
blood-nx-batch --help
blood-nx-batch --run sha256 --jobs 3 --out ./sums ./files
blood-nx-batch --run split-nsp --out ./volumes ./source
blood-nx-batch --run join-nsp --out ./restored ./volumes
blood-nx-batch --run nsz --level 18 --jobs 3 --out ./compressed ./source
blood-nx-batch --run ips --ips ./change.ips --out ./patched ./sample.bin
```

Pass multiple input paths to one command and use `--part-size` to override the FAT32 split size.

| Exit code | Meaning |
| --- | --- |
| `0` | All jobs succeeded. |
| `1` | A job failed or some inputs could not be read. |
| `2` | Invalid arguments or no matching inputs. |

## Build, test, and benchmark

Install [Blood 0.0.30](https://github.com/anomalyco/blood/releases/tag/v0.0.30) and the [native dependencies for `pkg/ui`](https://github.com/anomalyco/blood/blob/v0.0.30/pkg/ui/README.md#add-it-to-a-project).

- **Linux:** Clang 19+, LLD (`lld`), Wayland, XCB, xkbcommon, FreeType, HarfBuzz, Fontconfig, D-Bus, wgpu-native v29, Vulkan drivers, `curl`, `tar`, `xz-utils`, `unzip`, `patchelf`, `binutils` (`strip`), and KDialog or Zenity. Run `blood run scripts/portable.blood -- --renderer-only` to download and verify wgpu-native before building. Noto Sans CJK SC is recommended for Chinese text.
- **macOS:** Xcode Command Line Tools 16.3 or later (Apple Clang 17+).
- **Windows x64:** Because upstream `ui.desktop` hits [anomalyco/blood#214](https://github.com/anomalyco/blood/issues/214) under MSVC Clang, x64 Linux cross-builds `build/blood-nx-batch.exe` (with the Blood-generated Windows PE `VERSIONINFO` and embedded `assets/icon.ico` resource) using `blood run scripts/windows_cross.blood`. On Windows with Blood 0.0.30 and LLVM installed, package and verify with `blood run scripts/portable.blood` and `blood run tests/roundtrip.blood -- dist/blood-nx-batch-windows-x86_64/blood-nx-batch.exe`.

Run the full verification, benchmark, build, and packaging pipeline:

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

To regenerate the Blood-aligned icon assets (`assets/icon.png`, `assets/icon.ico`, `assets/AppIcon.icns`) in pure Blood:

```sh
blood run scripts/icon.blood --release -- assets
```

The test suite covers unit tests across every module, WCAG 2.1 contrast assertions across all 6 theme/accent palettes, zero-allocation `@budget(max_heap_allocs: 0)` icon painting checks, headless UI rendering across all 12 visual/language states, `pkg/verify` property-based tests, exhaustive finite-state model checking of the O(1)-indexed queue state machine, `std.sim.sim_fs_cut_sweep` power-loss crash-consistency sweeps, and full packaged binary round-trip tests in the [three-platform workflow](.github/workflows/native.yml).
