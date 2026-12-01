"""Load individual resources from an authenticated Doku2D asset archive."""

import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import sysconfig
from zipfile import ZipFile, ZIP_STORED
import zlib

MARKER = ".doku2d-pack"
NATIVE_SOURCE = Path(__file__).resolve().parents[1] / "_assets_native.c"


class AssetPack:
    def __init__(self, root):
        name = (root / MARKER).read_text(encoding="utf-8").strip()
        if Path(name).name != name or not name.endswith(".dpk"):
            raise ValueError("Invalid Doku2D asset pack name")
        library = root / ("_doku2d_assets.pyd" if os.name == "nt" else "_doku2d_assets.so")
        if not library.is_file():
            raise FileNotFoundError(f"Missing custom asset reader: {library}")
        spec = importlib.util.spec_from_file_location("_doku2d_assets", library)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        self._decode = module.read_record
        self._archive = ZipFile(root / name)
        try:
            index = json.loads(self._decode(self._archive.read("index"), "index"))
            self._index = {os.path.normcase(path): entry for path, entry in index.items()}
        except Exception:
            self._archive.close()
            raise

    def __contains__(self, path):
        return os.path.normcase(path) in self._index

    def read(self, path):
        entry = self._index.get(os.path.normcase(path))
        if entry is None:
            raise FileNotFoundError(path)
        # ZipFile serializes file seeks and retains the central directory.
        compressed = self._decode(self._archive.read(entry), entry)
        return zlib.decompress(compressed)


def pack_assets(source, destination, name, private, *, excluded=None):
    try:
        from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    except ImportError as error:
        raise RuntimeError("Protected assets require doku2d[protection] on the build machine.") from error
    if not source.is_dir():
        raise FileNotFoundError(f"Asset directory does not exist: {source}")
    destination.mkdir(parents=True, exist_ok=True)
    private.mkdir(mode=0o700, parents=True, exist_ok=True)
    key = AESGCM.generate_key(bit_length=256)
    seal = AESGCM(key)
    index = {}
    pack = destination / f"{name}.dpk"
    with ZipFile(pack, "w", compression=ZIP_STORED) as archive:
        for path in sorted(source.rglob("*")):
            relative = path.relative_to(source)
            if (not path.is_file() or path.is_symlink() or not path.resolve().is_relative_to(source)
                    or path.resolve() == excluded
                    or any(part.startswith(".") or part == "__pycache__" for part in relative.parts)
                    or path.suffix.lower() in {".jks", ".keystore", ".p12", ".pfx", ".pyc", ".dpk"}):
                continue
            entry = f"{len(index):016x}"
            label = entry.encode("ascii")
            asset_key = AESGCM.generate_key(bit_length=256)
            # The pack uses a fresh wrapping key. A counter reserves a unique
            # nonce for every wrapped key, and all-ones is reserved for the index.
            wrap_nonce = len(index).to_bytes(12, "big")
            data_nonce = os.urandom(12)
            wrapped_key = seal.encrypt(wrap_nonce, asset_key, b"w" + label)
            data = AESGCM(asset_key).encrypt(data_nonce, zlib.compress(path.read_bytes()), b"d" + label)
            archive.writestr(entry, wrap_nonce + wrapped_key + data_nonce + data)
            index[relative.as_posix()] = entry
        nonce = b"\xff" * 12
        archive.writestr("index", nonce + seal.encrypt(nonce, json.dumps(index).encode(), b"index"))
    (destination / MARKER).write_text(pack.name, encoding="utf-8")
    # The private header stays inside the build's temporary directory.
    header = private / "doku2d_pack_key.h"
    with open(header, "x", opener=lambda path, flags: os.open(path, flags, 0o600)) as stream:
        stream.write("static const unsigned char doku2d_pack_key[32] = {" +
                     ", ".join(f"0x{byte:02x}" for byte in key) + "};\n")
    shutil.copy2(NATIVE_SOURCE, private / NATIVE_SOURCE.name)


def build_desktop_reader(private, destination):
    source = str(private / NATIVE_SOURCE.name)
    if os.name == "nt":
        if importlib.util.find_spec("ziglang") is None:
            raise RuntimeError("Windows protected asset builds require Zig from doku2d[protection].")
        architecture = {"win-amd64": "x86_64", "win-arm64": "aarch64", "win32": "x86"}.get(sysconfig.get_platform())
        if architecture is None:
            raise RuntimeError(f"Unsupported Windows compiler target: {sysconfig.get_platform()}")
        import_library = Path(sys.base_prefix) / "libs" / f"python{sys.version_info.major}{sys.version_info.minor}.lib"
        env = {**os.environ, "ZIG_LOCAL_CACHE_DIR": str(private / "zig-cache"),
               "ZIG_GLOBAL_CACHE_DIR": str(private / "zig-global-cache")}
        library = private / "_doku2d_assets.pyd"
        subprocess.run([
            sys.executable, "-m", "ziglang", "cc", "-target", f"{architecture}-windows-gnu",
            "-shared", "-O2", "-s", source, "-I", sysconfig.get_path("include"), str(import_library),
            "-lbcrypt", "-o", str(library),
        ], env=env, check=True)
        shutil.copy2(library, destination / library.name)
    elif sys.platform.startswith("linux"):
        from setuptools import Distribution, Extension

        extension = Extension(
            "_doku2d_assets", [source],
            extra_link_args=["-s", "-Wl,-Bstatic", "-lcrypto", "-Wl,-Bdynamic", "-pthread"],
        )
        build = Distribution({"ext_modules": [extension]}).get_command_obj("build_ext")
        build.build_temp = str(private / "objects")
        build.build_lib = str(private / "extensions")
        build.ensure_finalized()
        build.run()
        shutil.copy2(build.get_ext_fullpath(extension.name), destination / "_doku2d_assets.so")
    else:
        raise RuntimeError("Protected desktop asset builds support Windows and Linux.")
