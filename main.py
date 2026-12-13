"""The Cat Is Innocent — entrypoint for make.fun's one-image bounty.

Copies the bundled entry.png to the output directory the grader reads
(/output by default, MAKEFUN_OUTPUT_DIR overrides it) and validates the
image against the gate: a whole PNG, at most 1024x1024, at most 1 MiB.
"""

import hashlib
import os
import shutil
import struct
import sys

MAX_BYTES = 1_048_576
MAX_SIDE = 1024
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def resolve_output_path() -> str:
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    return os.path.join(out_dir, "entry.png")


def check_png(path: str) -> tuple[int, int, int]:
    size = os.path.getsize(path)
    if size > MAX_BYTES:
        raise ValueError(f"entry.png is {size} bytes, over the {MAX_BYTES} gate")
    with open(path, "rb") as fh:
        header = fh.read(24)
    if len(header) < 24 or not header.startswith(PNG_SIGNATURE):
        raise ValueError("entry.png is not a PNG file")
    width, height = struct.unpack(">II", header[16:24])
    if width > MAX_SIDE or height > MAX_SIDE:
        raise ValueError(f"entry.png is {width}x{height}, over {MAX_SIDE}x{MAX_SIDE}")
    return width, height, size


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    width, height, size = check_png(source)
    target = resolve_output_path()
    os.makedirs(os.path.dirname(target), exist_ok=True)
    shutil.copyfile(source, target)
    # Read-back verification: the copied file must be byte-identical to the
    # source and still pass the gate checks at its destination.
    def digest(path: str) -> str:
        h = hashlib.sha256()
        with open(path, "rb") as fh:
            for chunk in iter(lambda: fh.read(65536), b""):
                h.update(chunk)
        return h.hexdigest()

    if digest(source) != digest(target):
        raise ValueError("copied entry.png does not match the source bytes")
    check_png(target)
    print(target)
    print(f"entry.png {width}x{height}, {size} bytes", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
