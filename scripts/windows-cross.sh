#!/usr/bin/env bash
# Run from the project root on x86-64 Linux with Blood 0.0.25 installed.
# The Windows SDK includes inline assembly in the preprocessed ui.desktop
# headers (anomalyco/blood#214). Build the official Windows IR and C sources
# with LLVM-MinGW's Windows headers and UCRT instead.
set -euo pipefail

root="$PWD"
build="$root/build"
mkdir -p "$build"
work="$(mktemp -d "${TMPDIR:-/tmp}/nx-batch-windows.XXXXXX")"
trap 'rm -rf "$work"' EXIT
sdk="${LLVM_MINGW_ROOT:-}"
if [[ -z "$sdk" ]]; then
    version=20261215
    name="llvm-mingw-$version-ucrt-ubuntu-22.04-x86_64.tar.xz"
    url="https://github.com/mstorsjo/llvm-mingw/releases/download/$version/$name"
    curl -fsSL --retry 3 -o "$work/toolchain.tar.xz" "$url"
    digest=7f4e94c4c3a22644d55d161c15c3c0cb4aae2373a83af87e460bb8c0af7058be
    echo "$digest  $work/toolchain.tar.xz" | sha256sum --check
    sdk="$work/llvm"
    mkdir -p "$sdk"
    tar -xJf "$work/toolchain.tar.xz" --strip-components=1 -C "$sdk"
fi

export CC_WIN="$(realpath "$sdk/bin")/x86_64-w64-mingw32-clang"
blood build --frozen --emit ir \
    --target x86_64-pc-windows-msvc -o "$work/ir"
cd "$work/ir"
mkdir obj
find . -maxdepth 1 -name '*.ll' -print0 | xargs -0 -P 6 -n 1 bash -ec '
    "$CC_WIN" -O3 -Wno-override-module -ffp-contract=off -ffunction-sections \
        -fdata-sections -c "$1" -o "obj/$(basename "$1").o"
' _
while read -r _ src _; do
    flags=(-std=c23 -O2 -D_WIN32_WINNT=0x0A00 -DWINVER=0x0A00 -DNTDDI_VERSION=0x0A000006)
    if [[ "$src" != */publish.c ]]; then
        flags+=(-DWIN32_LEAN_AND_MEAN -DNOMINMAX -DUNICODE -D_UNICODE -DCOBJMACROS)
    fi
    "$CC_WIN" "${flags[@]}" -Inative/p0001 -Inative/p0001/win -Inative/p0002 \
        -c "$src" -o "obj/$(basename "$src").o"
done < <(grep '^native-src:' MANIFEST.txt)

"$CC_WIN" -O3 -Wl,--gc-sections,--stack,8388608 -Wl,-s -o "$build/nx-batch.exe" \
    obj/*.o blood0.res -lkernel32 -lsynchronization -lbcrypt -lws2_32 -ld3d12 \
    -ldxgi -ldwrite -ldcomp -ldwmapi -limm32 -lole32 -loleaut32 -ldxguid \
    -luser32 -lgdi32 -lshell32 -luuid
