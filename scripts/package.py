"""Build a portable folder from the release binary. Requires Python 3.10+."""

import argparse
import hashlib
from pathlib import Path
import platform
import shutil
import subprocess
import tarfile
import tempfile
import urllib.request
import zipfile


ROOT = Path(__file__).resolve().parents[1]
SYSTEM = platform.system()
ARCH = {"amd64": "x86_64", "aarch64": "arm64"}.get(
    platform.machine().lower(), platform.machine().lower()
)
ENGINE = "1.7.45"
WGPU = "v29.0.1.1"

ENGINES = {
    ("Linux", "x86_64"): (
        f"nxpress-{ENGINE}-linux-x64.tar.gz",
        "569389f66ad7e40249250f2d3ffbe43575614de28241456bf7138d12cae03e35",
    ),
    ("Linux", "arm64"): (
        f"nxpress-{ENGINE}-linux-arm64.tar.gz",
        "fd25943778557846bb5dfa73431b80dea5a292a85f7fd5de93a334c57c253a1b",
    ),
    ("Darwin", "arm64"): (
        f"nxpress-{ENGINE}-macos-apple-silicon.tar.gz",
        "9d5d98189977cb6456294e44fa0ebdc01f8e9836c1f40c5ae26c07d9fd05ccee",
    ),
    ("Windows", "x86_64"): (
        "nxpress.exe",
        "cc34eb47fc8a2acf0e25020bad2fcb6364dbffd881d3571867e1897ecb2915db",
    ),
}
RENDERERS = {
    "x86_64": (
        "wgpu-linux-x86_64-release.zip",
        "95a4d90c071005a98d03eab348beaa6b07e16eb00d1dcdb9f8348f75eb97ec5a",
    ),
    "arm64": (
        "wgpu-linux-aarch64-release.zip",
        "015fcdf1dbae82e614a783cc38017e5399ae0927a889fe9b69c9b664bc61b47a",
    ),
}


def download(repo, tag, asset):
    name, expected = asset
    dest = ROOT / "build" / "downloads" / name
    dest.parent.mkdir(parents=True, exist_ok=True)
    if not dest.is_file():
        url = f"https://github.com/{repo}/releases/download/{tag}/{name}"
        with tempfile.TemporaryDirectory(dir=dest.parent) as temp:
            path = Path(temp) / name
            with urllib.request.urlopen(url, timeout=120) as response, path.open("wb") as f:
                shutil.copyfileobj(response, f)
            if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
                raise RuntimeError(f"Checksum mismatch for {name}")
            path.replace(dest)
    if hashlib.sha256(dest.read_bytes()).hexdigest() != expected:
        raise RuntimeError(f"Checksum mismatch for {dest}")
    return dest


def renderer():
    return download("gfx-rs/wgpu-native", WGPU, RENDERERS[ARCH])


def copy_engine(folder):
    asset = download("DeLFuS77/NXPress", ENGINE, ENGINES[SYSTEM, ARCH])
    if SYSTEM == "Windows":
        shutil.copyfile(asset, folder / "nxpress.exe")
        return
    with tarfile.open(asset) as tar:
        executable, = [
            member for member in tar
            if member.isfile() and Path(member.name).name == "nxpress"
        ]
        path = folder / "nxpress"
        with tar.extractfile(executable) as src, path.open("wb") as target:
            shutil.copyfileobj(src, target)
        path.chmod(0o755)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path)
    parser.add_argument("--renderer-only", action="store_true")
    args = parser.parse_args()
    if args.renderer_only:
        print(renderer())
        return

    name = "nx-batch.exe" if SYSTEM == "Windows" else "nx-batch"
    binary = args.binary or ROOT / "build" / name
    system = "macos" if SYSTEM == "Darwin" else SYSTEM.lower()
    dest = ROOT / "dist" / f"nx-batch-{system}-{ARCH}"
    dest.parent.mkdir(parents=True, exist_ok=True)
    # Archive only this build. A previously unpacked app may contain local data.
    with tempfile.TemporaryDirectory(dir=dest.parent) as temp:
        dist = Path(temp) / dest.name
        dist.mkdir()
        folder = dist
        if SYSTEM == "Darwin":
            app = dist / "NX Batch.app"
            folder = app / "Contents" / "MacOS"
            folder.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / "scripts" / "Info.plist", app / "Contents" / "Info.plist")
        exe = folder / name
        shutil.copy2(binary, exe)
        copy_engine(folder)
        if SYSTEM == "Linux":
            with zipfile.ZipFile(renderer()) as archive:
                (folder / "libwgpu_native.so").write_bytes(archive.read("lib/libwgpu_native.so"))
            subprocess.run(["patchelf", "--set-rpath", "$ORIGIN", exe], check=True)
        if SYSTEM == "Darwin":
            subprocess.run(["codesign", "--force", "--sign", "-", app], check=True)

        (dist / "licenses").mkdir()
        for notice in ("blood.txt", "nxpress.txt", "unicode.txt", "wgpu-native.txt"):
            shutil.copyfile(ROOT / "docs" / "licenses" / notice, dist / "licenses" / notice)
        shutil.copyfile(ROOT / "docs" / "NOTICE.md", dist / "NOTICE.md")
        subprocess.run([exe, "--help"], check=True)
        if SYSTEM == "Darwin":
            package = dist.with_suffix(".zip")
            subprocess.run(["ditto", "-c", "-k", "--keepParent", dist, package], check=True)
        else:
            fmt = "zip" if SYSTEM == "Windows" else "gztar"
            package = Path(shutil.make_archive(str(dist), fmt, dist.parent, dist.name))
        shutil.copytree(dist, dest, dirs_exist_ok=True)
        package.replace(dest.parent / package.name)
        print(f"Ready: {dest / exe.relative_to(dist)}")


if __name__ == "__main__":
    main()
