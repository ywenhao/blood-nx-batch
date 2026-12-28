"""Cross-platform smoke tests using disposable data. No ROM inputs or keys."""

import hashlib
import os
from pathlib import Path
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory


APP = Path(sys.argv[1]).resolve()


def run(*args, expected=0):
    proc = subprocess.run(
        [str(APP), "--run", *map(str, args)],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        timeout=60,
        check=False,
    )
    assert proc.returncode == expected, (args, proc.returncode, proc.stdout)
    return proc.stdout


def hfs(name, content):
    names = name.encode() + b"\0"
    header = struct.pack("<4sIII", b"HFS0", 1, len(names), 0)
    entry = struct.pack("<QQI44x", 0, len(content), 0)
    return header + entry + names + content


def formats(root):
    folder = root / "样例 A & B"
    folder.mkdir()
    for i in range(6):
        (folder / f"part {i}.nsp").write_bytes(bytes(range(255)) * (100 + i))
    files = sorted(folder.glob("*.nsp"))
    parts = root / "parts"
    output = root / "output"
    run("split-nsp", "--out", parts, "--part-size", 1024, folder)
    run("join-nsp", "--out", output, parts)
    for f in files:
        assert (output / f.name).read_bytes() == f.read_bytes()

    # The last missing volume is detectable only from the manifest.
    volumes = parts / f"{files[0].name}.parts"
    max(volumes.glob("[0-9]*")).unlink()
    run("join-nsp", "--out", root / "incomplete", volumes, expected=1)
    assert not list((root / "incomplete").iterdir())

    first = files[0]
    (output / files[1].name).write_bytes(b"sentinel")
    run("join-nsp", "--out", output, parts / f"{files[1].name}.parts", expected=1)
    assert (output / files[1].name).read_bytes() == b"sentinel"
    run("sha256", "--out", output, "--jobs", 10, folder)
    for f in files:
        result = (output / (f.name + ".sha256")).read_text(encoding="utf-8")
        assert result.startswith(hashlib.sha256(f.read_bytes()).hexdigest() + "  ")
    for key, bad in (("--jobs", 0), ("--jobs", 11), ("--level", 0), ("--level", 20)):
        run("sha256", key, bad, first, expected=2)

    source = root / "sample.xci"
    source.write_bytes(b"0123456789")
    run("split-xci", "--part-size", 4, "--out", parts, source)
    run("join-xci", "--out", output, parts / "sample.xci.parts" / "00")
    assert (output / source.name).read_bytes() == source.read_bytes()

    patch = root / "demo.ips"
    patch.write_bytes(b"PATCH\x00\x00\x01\x00\x02AB\x00\x00\x06\x00\x00\x00\x03XEOF")
    run("ips", "--ips", patch, "--out", output, source)
    assert source.read_bytes() == b"0123456789"
    assert (output / "patched-sample.xci").read_bytes() == b"0AB345XXX9"
    patch.write_bytes(b"PATCH\x00")
    run("ips", "--ips", patch, "--out", root / "invalid", source, expected=1)
    assert not list((root / "invalid").iterdir())

    header = bytearray(512)
    header[256:260] = b"HEAD"
    struct.pack_into("<Q", header, 304, 512)
    image = root / "test.xci"
    image.write_bytes(header + hfs("update", hfs("item.dat", b"original bytes")))
    run("firmware", "--out", output, image)
    assert (output / "test-update" / "item.dat").read_bytes() == b"original bytes"
    image.write_bytes(header + hfs("update", hfs("../escape", b"invalid")))
    run("firmware", "--out", root / "unsafe-name", image, expected=1)
    assert not list((root / "unsafe-name").iterdir())
    assert not list(root.rglob(".nx-batch-*"))


def collisions(root):
    a = root / "a"
    b = root / "b"
    a.mkdir()
    b.mkdir()
    for d in (a, b):
        (d / "same.nsp").write_bytes(d.name.encode() * 1000)
    dest = root / "dedup"
    run("sha256", "--out", dest, a, b, expected=1)
    assert len(list(dest.iterdir())) == 1
    before = (dest / "same.nsp.sha256").read_bytes()
    run("sha256", "--out", dest, a, b, expected=1)
    assert before == (dest / "same.nsp.sha256").read_bytes()


def engine(root):
    folder = root / "homebrew"
    exefs = folder / "exefs"
    exefs.mkdir(parents=True)
    data = os.urandom(200) + bytes(2**20)
    (exefs / "main").write_bytes(data)
    out = root / "packages"
    run("nup", "--out", folder / "nested", folder, expected=1)
    assert not (folder / "nested").exists()
    run("nup", "--level", 3, "--out", out, folder)
    package, = out.glob("*.nup")
    run("verify", package)
    restored = root / "restored"
    run("unnup", "--out", restored, package)
    main, = restored.rglob("main")
    assert main.read_bytes() == data
    assert not list(root.rglob(".nx-batch-*"))


with TemporaryDirectory(prefix="nx-batch-") as directory:
    root = Path(directory)
    formats(root)
    collisions(root)
    if "--engine" in sys.argv[2:]:
        engine(root)
print("Round-trip checks passed.")
