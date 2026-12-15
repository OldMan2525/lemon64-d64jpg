#!/usr/bin/env python3
"""
Lemon64 D64-in-JPEG utility.

The original JPEG is left unchanged. The D64 bytes are appended after the
JPEG's EOI marker, followed by a small footer containing lengths and SHA-256.
Most JPEG viewers ignore data after EOI and display the photograph normally.

No third-party Python packages are required.
"""

import argparse
import hashlib
import struct
import sys
from pathlib import Path

MAGIC = b"L64D64J1"                 # 8 bytes
FOOTER = struct.Struct(">QQ32s8s")  # JPEG length, D64 length, SHA-256, magic


class FormatError(Exception):
    pass


def write_output(path: Path, data: bytes, force: bool) -> None:
    try:
        with path.open("wb" if force else "xb") as f:
            f.write(data)
    except FileExistsError:
        raise FormatError(
            f"Output already exists: {path}\nUse --force to overwrite it."
        )


def encode(jpeg_path: Path, d64_path: Path, output_path: Path,
           force: bool) -> None:
    jpeg = jpeg_path.read_bytes()
    d64 = d64_path.read_bytes()

    if len(jpeg) < 4 or not jpeg.startswith(b"\xff\xd8"):
        raise FormatError(f"Not a JPEG file (missing SOI marker): {jpeg_path}")
    if jpeg[-2:] != b"\xff\xd9":
        raise FormatError(
            "The JPEG does not end with an EOI marker. "
            "Use a conventional JPEG with no trailing data."
        )
    if not d64:
        raise FormatError("The D64 file is empty.")

    digest = hashlib.sha256(d64).digest()
    footer = FOOTER.pack(len(jpeg), len(d64), digest, MAGIC)
    combined = jpeg + d64 + footer

    write_output(output_path, combined, force)
    print(f"Created: {output_path}")
    print(f"JPEG:    {len(jpeg):,} bytes")
    print(f"D64:     {len(d64):,} bytes")
    print(f"Total:   {len(combined):,} bytes")
    print("SHA-256 checksum recorded in the JPEG trailer.")


def decode(combined_path: Path, output_path: Path, force: bool) -> None:
    data = combined_path.read_bytes()

    if len(data) < FOOTER.size:
        raise FormatError("File is too small to contain a Lemon64 D64 trailer.")

    jpeg_len, d64_len, expected_digest, magic = FOOTER.unpack(
        data[-FOOTER.size:]
    )

    if magic != MAGIC:
        raise FormatError(
            "Lemon64 D64 trailer not found. The file may not be encoded, "
            "or an image-hosting service may have stripped the appended data."
        )

    expected_size = jpeg_len + d64_len + FOOTER.size
    if expected_size != len(data):
        raise FormatError(
            "Trailer lengths do not match the file size. "
            "The file may have been truncated or modified."
        )

    if jpeg_len < 4 or data[:2] != b"\xff\xd8":
        raise FormatError("The embedded carrier does not begin with a JPEG SOI.")
    if data[jpeg_len - 2:jpeg_len] != b"\xff\xd9":
        raise FormatError("The recorded JPEG boundary has no EOI marker.")

    d64 = data[jpeg_len:jpeg_len + d64_len]
    actual_digest = hashlib.sha256(d64).digest()

    if actual_digest != expected_digest:
        raise FormatError(
            "SHA-256 verification FAILED. The embedded D64 is corrupted "
            "or has been modified."
        )

    write_output(output_path, d64, force)
    print(f"Extracted: {output_path}")
    print(f"D64 size:  {len(d64):,} bytes")
    print(f"SHA-256:   {actual_digest.hex()}")
    print("Verification: OK — extracted data matches the original.")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Embed a Commodore 64 .d64 disk image in a JPEG, or extract it."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    enc = subparsers.add_parser("encode", help="append a D64 to a JPEG")
    enc.add_argument("jpeg", type=Path, help="ordinary JPEG carrier image")
    enc.add_argument("d64", type=Path, help="disk image to embed")
    enc.add_argument("output", type=Path, help="output combined .jpg")
    enc.add_argument("-f", "--force", action="store_true",
                     help="overwrite the output file if it exists")

    dec = subparsers.add_parser("decode", help="extract a D64 from a JPEG")
    dec.add_argument("jpeg", type=Path, help="combined JPEG/D64 file")
    dec.add_argument("output", type=Path, help="output .d64 file")
    dec.add_argument("-f", "--force", action="store_true",
                     help="overwrite the output file if it exists")

    args = parser.parse_args()

    try:
        if args.command == "encode":
            encode(args.jpeg, args.d64, args.output, args.force)
        else:
            decode(args.jpeg, args.output, args.force)
    except (OSError, FormatError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
