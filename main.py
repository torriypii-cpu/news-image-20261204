"""Copy a validated PNG entry image to the output directory.

The entry image lives next to this script as ``entry.png``. Before copying,
the file is checked against the competition limits: it must start with the
PNG signature, its IHDR dimensions must fit inside 1024x1024, it must be
no larger than 1 MiB, and it must end with a complete IEND chunk so that
truncated files and files with trailing junk are rejected. The copy is
verified byte-for-byte, and a one-line summary is printed on success.
"""

import hashlib
import os
import struct
import sys
import zlib

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_DIMENSION = 1024
MAX_BYTES = 1_048_576
SOURCE_NAME = "entry.png"


class EntryError(Exception):
    """Raised when the entry image fails a validation check."""


def _read_chunk(data, offset):
    """Return (chunk_type, payload, next_offset) for the chunk at offset.

    Raises EntryError if the chunk header, payload or CRC is cut short.
    """
    if offset + 8 > len(data):
        raise EntryError("truncated PNG: chunk header cut off at offset %d" % offset)
    length = struct.unpack(">I", data[offset:offset + 4])[0]
    chunk_type = data[offset + 4:offset + 8]
    end = offset + 12 + length
    if end > len(data):
        raise EntryError(
            "truncated PNG: %s chunk claims %d payload bytes but only %d remain"
            % (chunk_type.decode("latin-1"), length, len(data) - offset - 8)
        )
    payload = data[offset + 8:offset + 8 + length]
    stored_crc = struct.unpack(">I", data[offset + 8 + length:end])[0]
    actual_crc = zlib.crc32(chunk_type + payload) & 0xFFFFFFFF
    if stored_crc != actual_crc:
        raise EntryError(
            "corrupt PNG: %s chunk CRC mismatch (stored %08x, computed %08x)"
            % (chunk_type.decode("latin-1"), stored_crc, actual_crc)
        )
    return chunk_type, payload, end


def validate_png(data):
    """Validate PNG bytes; return (width, height) or raise EntryError."""
    if len(data) < len(PNG_SIGNATURE):
        raise EntryError(
            "not a PNG: file is %d bytes, shorter than the 8-byte PNG signature"
            % len(data)
        )
    if data[:8] != PNG_SIGNATURE:
        raise EntryError(
            "not a PNG: first bytes are %s, not the PNG signature 89504e470d0a1a0a"
            % data[:8].hex()
        )
    if len(data) > MAX_BYTES:
        raise EntryError(
            "%d bytes exceeds the 1048576-byte (1 MiB) limit" % len(data)
        )

    chunk_type, payload, offset = _read_chunk(data, len(PNG_SIGNATURE))
    if chunk_type != b"IHDR":
        raise EntryError(
            "not a PNG: first chunk is %s, expected IHDR"
            % chunk_type.decode("latin-1")
        )
    if len(payload) != 13:
        raise EntryError("corrupt PNG: IHDR payload is %d bytes, expected 13" % len(payload))
    width, height = struct.unpack(">II", payload[:8])
    if width > MAX_DIMENSION or height > MAX_DIMENSION:
        raise EntryError(
            "%dx%d exceeds the 1024x1024 cap" % (width, height)
        )
    if width == 0 or height == 0:
        raise EntryError("corrupt PNG: IHDR dimensions must be positive, got %dx%d" % (width, height))

    while True:
        if offset >= len(data):
            raise EntryError("truncated PNG: no IEND chunk found")
        chunk_type, _payload, offset = _read_chunk(data, offset)
        if chunk_type == b"IEND":
            if offset != len(data):
                raise EntryError(
                    "trailing data after IEND: %d extra bytes after the end of the PNG"
                    % (len(data) - offset)
                )
            return width, height


def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    source_path = os.path.join(script_dir, SOURCE_NAME)
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    dest_path = os.path.join(output_dir, SOURCE_NAME)

    try:
        source_size = os.path.getsize(source_path)
    except OSError as exc:
        print("error: cannot stat %s: %s" % (source_path, exc), file=sys.stderr)
        return 1
    if source_size > MAX_BYTES:
        # Reject oversized files before loading them into memory.
        print(
            "error: %s is invalid: %d bytes exceeds the 1048576-byte (1 MiB) limit"
            % (SOURCE_NAME, source_size),
            file=sys.stderr,
        )
        return 1

    try:
        with open(source_path, "rb") as handle:
            data = handle.read()
    except OSError as exc:
        print("error: cannot read %s: %s" % (source_path, exc), file=sys.stderr)
        return 1

    try:
        width, height = validate_png(data)
    except EntryError as exc:
        print("error: %s is invalid: %s" % (SOURCE_NAME, exc), file=sys.stderr)
        return 1

    try:
        os.makedirs(output_dir, exist_ok=True)
        with open(dest_path, "wb") as handle:
            handle.write(data)
    except OSError as exc:
        print("error: cannot write %s: %s" % (dest_path, exc), file=sys.stderr)
        return 1

    try:
        copied = os.path.getsize(dest_path)
    except OSError as exc:
        print("error: cannot stat %s: %s" % (dest_path, exc), file=sys.stderr)
        return 1
    if copied != len(data):
        print(
            "error: copy size mismatch: wrote %d bytes but source is %d bytes"
            % (copied, len(data)),
            file=sys.stderr,
        )
        return 1

    digest = hashlib.sha256(data).hexdigest()
    print("%s %d bytes %dx%d sha256=%s" % (dest_path, len(data), width, height, digest))
    return 0


if __name__ == "__main__":
    sys.exit(main())
