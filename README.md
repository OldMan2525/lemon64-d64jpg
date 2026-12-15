# Lemon64 D64-in-JPEG

**Share your C64 disk images as photographs.**

Lemon64 D64-in-JPEG is a small, dependency-free Python utility for embedding Commodore 64 `.d64` disk images inside JPEG photographs.

It is intended for forums and communities that allow users to upload images but do not provide a convenient way to attach disk-image files. Instead of relying on third-party file-hosting services, a user can attach a JPEG that contains both an ordinary photograph and the complete D64 file.

The photograph remains viewable in normal JPEG viewers. The embedded disk image can be extracted with this utility.

## Features

- Embeds a D64 disk image in a JPEG without changing the original JPEG image data.
- Stores the D64 as-is, with no Base64 or uuencode expansion.
- Extracts the original D64 byte-for-byte.
- Records and verifies a SHA-256 checksum to detect corruption.
- Requires only Python 3; no third-party packages.
- Works locally and offline on macOS, Linux, and Windows.

## Requirements

- Python 3
- An ordinary JPEG file to use as the carrier image
- A Commodore 64 D64 disk image

No additional Python modules are required.

## Installation

Download `lemon64_d64jpg.py` from this repository and save it somewhere convenient.

On macOS or Linux, you can optionally make it executable:

```bash
chmod +x lemon64_d64jpg.py
```

## Usage

### Embed a D64 in a JPEG

```bash
python3 lemon64_d64jpg.py encode photo.jpg project.d64 project.jpg
```

This creates `project.jpg`, containing the original photograph followed by the complete D64 disk image and a small metadata trailer.

If the script is executable, you can also run:

```bash
./lemon64_d64jpg.py encode photo.jpg project.d64 project.jpg
```

### Extract a D64 from a JPEG

```bash
python3 lemon64_d64jpg.py decode project.jpg recovered.d64
```

The decoder checks the recorded SHA-256 checksum before writing the recovered disk image. If the checksum does not match, extraction is stopped and an error is reported.

### Overwrite an existing output file

By default, the utility will not overwrite an existing output file. Use `--force` if you intentionally want to replace it:

```bash
python3 lemon64_d64jpg.py encode photo.jpg project.d64 project.jpg --force
python3 lemon64_d64jpg.py decode project.jpg recovered.d64 --force
```

## How it works

The utility appends the D64 binary data to the end of the JPEG file, after its JPEG End Of Image (EOI) marker.

JPEG readers generally ignore data after the EOI marker, so the photograph can still be displayed normally. The appended data is not compressed, encoded, or otherwise altered.

A small fixed-size trailer at the end of the combined file records:

- The length of the original JPEG
- The length of the embedded D64
- The SHA-256 checksum of the D64
- A format identifier used by the decoder

The decoder uses this information to locate and extract the D64, then verifies its checksum.

## Important: image-hosting services

This technique depends on the hosting service preserving the uploaded JPEG's original bytes.

Some websites resize, recompress, or otherwise process uploaded images. Such processing may discard the appended D64 data, even if the resulting photograph still looks perfectly normal.

Before relying on a particular forum or image-hosting service, test it:

1. Encode a D64 into a JPEG.
2. Upload the resulting JPEG.
3. Download the image from the website.
4. Run the decoder on the downloaded file.
5. Compare the recovered D64 with the original.

If the website preserves the appended data, the recovered D64 should pass the SHA-256 verification.

## Example

Suppose the original files are:

| File | Size |
|---|---:|
| `photo.jpg` | 185,388 bytes |
| `project.d64` | 174,848 bytes |

The resulting combined JPEG is approximately 360 KB, plus the small metadata trailer. The D64 is stored in its original binary form, with no encoding expansion.

## Limitations

- This is a simple data-appending technique, not steganography. The embedded D64 is not hidden or encrypted.
- Anyone with the utility can extract the disk image.
- The carrier JPEG must be a conventional JPEG ending with an EOI marker.
- A website that strips trailing data or recompresses the image may destroy the embedded disk image.
- The utility currently handles D64 files; it does not attempt to identify or validate the contents of the disk image.

## License

See [LICENSE](LICENSE) for license terms.
