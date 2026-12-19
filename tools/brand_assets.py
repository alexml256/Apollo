"""Derive the header mark and the application icons from the Apollo logo.

assets/branding/apollo-logo.png is the artwork itself and is never rewritten here.
Every other file is that square image resized with a Lanczos filter: nothing is
cropped, padded, recoloured, or inverted, and one image serves every theme.

usage: python tools/brand_assets.py
"""
import struct
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
BRAND = ROOT / "assets/branding"
LOGO = BRAND / "apollo-logo.png"
MARK = BRAND / "apollo-mark.png"
FAVICON = BRAND / "apollo-favicon.ico"
ICON = ROOT / "crates/app/assets/apollo.ico"
# The desktop renderer samples images without mipmaps, so the mark keeps a 2:1
# ratio to the 40 px it occupies in the header at 100% scaling.
MARK_SIZE = 80
ICON_SIZES = (16, 20, 24, 32, 40, 48, 64, 128, 256)
FAVICON_SIZES = (16, 32, 48)


def frame(logo, size):
    return logo.resize((size, size), Image.LANCZOS).convert("RGB")


def ico(images):
    """Pack RGB frames into a Windows icon of uncompressed 32-bit bitmaps."""
    bitmaps, entries, offset = [], [], 6 + 16 * len(images)
    for image in images:
        size = image.width
        # BITMAPINFOHEADER, then BGRA rows bottom to top, then an all-opaque AND mask.
        header = struct.pack("<IiiHHIIiiII", 40, size, size * 2, 1, 32, 0, size * size * 4, 0, 0, 0, 0)
        pixels = image.transpose(Image.Transpose.FLIP_TOP_BOTTOM).tobytes("raw", "BGRX")
        mask = b"\x00" * (((size + 31) // 32) * 4 * size)
        bitmaps.append(header + pixels + mask)
        entries.append(struct.pack("<BBBBHHII", size % 256, size % 256, 0, 0, 1, 32, len(bitmaps[-1]), offset))
        offset += len(bitmaps[-1])
    return struct.pack("<HHH", 0, 1, len(images)) + b"".join(entries) + b"".join(bitmaps)


def main():
    logo = Image.open(LOGO)
    if logo.size != (logo.width, logo.width):
        raise SystemExit("The logo must be square")
    frame(logo, MARK_SIZE).save(MARK, optimize=True)
    FAVICON.write_bytes(ico([frame(logo, size) for size in FAVICON_SIZES]))
    ICON.write_bytes(ico([frame(logo, size) for size in ICON_SIZES]))
    print(f"{MARK.relative_to(ROOT)} {MARK_SIZE} px, favicon {FAVICON_SIZES}, icon {ICON_SIZES}")


if __name__ == "__main__":
    main()
