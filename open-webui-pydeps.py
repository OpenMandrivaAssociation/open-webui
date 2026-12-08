#!/usr/bin/python
"""Install vendored sdists, merging namespace packages.

pip install --target skips a top-level directory that already exists,
so a later azure-* or opentelemetry-* sdist would not land. Each sdist
is installed into its own directory and then merged.
"""

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def main() -> None:
    dest = Path(sys.argv[1])
    sdists = Path(sys.argv[2])
    dest.mkdir(parents=True, exist_ok=True)
    rank = sdists / "rank_bm25-0.2.2"
    sources: list[Path] = []
    for archive in sorted(sdists.glob("*.tar.gz")):
        if archive.name.startswith("rank_bm25-"):
            sources.append(rank)
        else:
            sources.append(archive)
    if rank.is_dir() and rank not in sources:
        sources.append(rank)
    if not sources:
        raise SystemExit(f"no sdists in {sdists}")
    for src in sources:
        print(f"install {src.name}", flush=True)
        with tempfile.TemporaryDirectory(prefix="owui-") as tmp:
            subprocess.check_call(
                [
                    sys.executable,
                    "-m",
                    "pip",
                    "install",
                    "--no-deps",
                    "--no-build-isolation",
                    "--ignore-requires-python",
                    "--no-binary",
                    ":all:",
                    "--disable-pip-version-check",
                    "--no-index",
                    "--target",
                    tmp,
                    str(src),
                ]
            )
            for item in Path(tmp).iterdir():
                if item.name == "bin":
                    # pydantic-monty-runtime's worker is an ELF binary.
                    # Other console scripts are not part of the runtime.
                    monty = item / "monty"
                    if monty.is_file():
                        bindir = dest / "bin"
                        bindir.mkdir(exist_ok=True)
                        shutil.copy2(monty, bindir / "monty")
                        (bindir / "monty").chmod(0o755)
                    continue
                target = dest / item.name
                if item.is_dir():
                    shutil.copytree(item, target, dirs_exist_ok=True, symlinks=True)
                else:
                    shutil.copy2(item, target)
    for path in dest.rglob("direct_url.json"):
        path.unlink()


if __name__ == "__main__":
    main()
