"""Today's news in one image: Sunday 6 December 2026.

Writes the front page (entry.png, a 1024x1024 JPEG: lead story on the
Reko Diq mine siege, then Senate Democrats pressing Iran war limits, the
Fujian tunnel fire, and the MI6 chief's 600,000 Russian death toll — each
with its source and the date 6 December 2026 printed on the page) to
$MAKEFUN_OUTPUT_DIR/entry.png.

The program only ever moves bytes that are already in this repository:
it reads the bundled image once, writes it out, flushes it to disk, and
then reads the copy back and compares it byte for byte with what was
read, so a silent short write or a truncated copy is caught. It uses
nothing but the Python standard library and touches no network, clock
or random source, which is why every run produces the same output.
"""

import os
import sys

IMAGE = "entry.png"


def fail(message):
    print("ERROR: " + message, file=sys.stderr)
    return 1


def run():
    base = os.path.dirname(os.path.realpath(__file__))
    source = os.path.join(base, IMAGE)
    try:
        with open(source, "rb") as handle:
            data = handle.read()
    except OSError as exc:
        return fail("cannot read bundled image %s (%s)" % (source, exc))

    # A whole JPEG starts with the SOI marker and ends with the EOI marker;
    # refuse a truncated bundle instead of copying a broken image.
    if len(data) < 4 or data[:2] != b"\xff\xd8" or data[-2:] != b"\xff\xd9":
        return fail("bundled image %s is not a whole JPEG" % source)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError as exc:
        return fail("cannot create output dir %s (%s)" % (out_dir, exc))

    target = os.path.join(out_dir, IMAGE)
    try:
        with open(target, "wb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(target, 0o644)
    except OSError as exc:
        return fail("cannot write output image %s (%s)" % (target, exc))

    try:
        with open(target, "rb") as handle:
            written = handle.read()
    except OSError as exc:
        return fail("cannot read back output image %s (%s)" % (target, exc))

    if written != data:
        return fail("output differs from bundled image (got %d bytes, expected %d)"
                    % (len(written), len(data)))

    print("wrote %s (%d bytes, verified identical)" % (target, len(data)))
    return 0


if __name__ == "__main__":
    sys.exit(run())
