#!/usr/bin/env python3
"""
detect_text_file_metadata.py

Usage:
    python detect_text_file_metadata.py path/to/file.txt [--json]

Prints file type and format metadata for a given file.
Optional dependencies (improve detection):
    pip install python-magic-bin chardet
or
    pip install python-magic-bin charset-normalizer
"""
from __future__ import annotations
import argparse
import os
import sys
import mimetypes
import hashlib
import json
import codecs
from typing import Optional, Dict

# Optional/extra libraries
_magic = None
_chardet = None
_charset_normalizer = None
try:
    import magic as _magic  # python-magic
except Exception:
    _magic = None
try:
    import chardet as _chardet
except Exception:
    _chardet = None
try:
    from charset_normalizer import from_bytes as _from_bytes
    _charset_normalizer = _from_bytes
except Exception:
    _charset_normalizer = None


def detect_mime(sample: bytes, path: str) -> str:
    # Prefer libmagic if available (better than extension-only guess).
    if _magic:
        try:
            m = _magic.Magic(mime=True)
            return m.from_buffer(sample) or "application/octet-stream"
        except Exception:
            pass
    # Fallback to extension-based guess
    mt, _ = mimetypes.guess_type(path)
    if mt:
        return mt
    # Last-resort: if looks like text, say text/plain
    return "text/plain" if not is_binary(sample) else "application/octet-stream"


def is_binary(sample: bytes) -> bool:
    # Heuristic: NUL byte means binary
    if b'\x00' in sample:
        return True
    # Other heuristics: a large proportion of control chars suggests binary,
    # but keep this simple for text detection.
    return False


def detect_encoding(sample: bytes) -> Dict[str, Optional[object]]:
    result = {"encoding": None, "confidence": None, "bom": None, "method": "fallback"}
    # BOM detection
    if sample.startswith(codecs.BOM_UTF8):
        result["bom"] = "utf-8-sig"
    elif sample.startswith(codecs.BOM_UTF16_LE):
        result["bom"] = "utf-16-le"
    elif sample.startswith(codecs.BOM_UTF16_BE):
        result["bom"] = "utf-16-be"
    elif sample.startswith(codecs.BOM_UTF32_LE):
        result["bom"] = "utf-32-le"
    elif sample.startswith(codecs.BOM_UTF32_BE):
        result["bom"] = "utf-32-be"

    # Use chardet if available
    if _chardet:
        try:
            out = _chardet.detect(sample)
            result.update({
                "encoding": out.get("encoding"),
                "confidence": float(out.get("confidence", 0.0)),
                "method": "chardet"
            })
            return result
        except Exception:
            pass

    # Use charset-normalizer if available
    if _charset_normalizer:
        try:
            r = _charset_normalizer(sample)
            if r:
                best = r.best()
                if best is not None:
                    result.update({
                        "encoding": best.encoding,
                        "confidence": float(best.fingerprint or 0.0),
                        "method": "charset-normalizer"
                    })
                    return result
        except Exception:
            pass

    # Fallback: try utf-8, then latin-1
    try:
        sample.decode("utf-8")
        result.update({"encoding": "utf-8", "confidence": 1.0, "method": "utf-8"})
        return result
    except Exception:
        # last resort: latin-1 (single-byte) - low confidence
        result.update({"encoding": "latin-1", "confidence": 0.1, "method": "latin-1-fallback"})
        return result


def analyze_newlines(sample: bytes) -> Dict[str, object]:
    # Detect newline sequences present in the sample
    has_crlf = b'\r\n' in sample
    has_lf = b'\n' in sample
    # If file has CR-only lines (old Mac), detect '\r' not followed by '\n'
    has_cr_only = False
    if b'\r' in sample and not has_crlf:
        has_cr_only = True

    types = []
    if has_crlf:
        types.append("CRLF (\\r\\n)")
    if has_lf:
        types.append("LF (\\n)")
    if has_cr_only:
        types.append("CR (\\r)")

    return {"newline_types": types or ["none detected"]}


def count_lines_and_newline_counts(path: str) -> Dict[str, object]:
    # Count newlines efficiently in binary mode
    total_newlines = 0
    total_size = os.path.getsize(path)
    chunk_size = 8192
    last_byte = None
    cr_count = 0
    crlf_count = 0
    with open(path, "rb") as f:
        while True:
            chunk = f.read(chunk_size)
            if not chunk:
                break
            total_newlines += chunk.count(b'\n')
            cr_count += chunk.count(b'\r')
            crlf_count += chunk.count(b'\r\n')
            last_byte = chunk[-1:]
    # Compute line count: number of '\n' plus possibly one if file doesn't end with newline
    if total_size == 0:
        lines = 0
    else:
        # check last byte in file
        with open(path, "rb") as f:
            try:
                f.seek(-1, os.SEEK_END)
                final = f.read(1)
            except OSError:
                final = None
        lines = total_newlines
        if final not in (b'\n', None):
            # If there were zero \n but some \r-only newlines, handle that case
            if total_newlines == 0 and cr_count > 0:
                # treat CR as line separators
                lines = cr_count
            else:
                lines = total_newlines + 1

    return {
        "line_count": lines,
        "newline_counts": {
            "CRLF": crlf_count,
            "LF": total_newlines,
            "CR": cr_count
        }
    }


def sha256_of_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def gather_metadata(path: str, sample_size: int = 131072) -> Dict[str, object]:
    if not os.path.isfile(path):
        raise FileNotFoundError(path)
    size = os.path.getsize(path)
    with open(path, "rb") as f:
        sample = f.read(sample_size)
    bin_flag = is_binary(sample)
    mime = detect_mime(sample, path)
    ext = os.path.splitext(path)[1].lower().lstrip('.') or None
    encoding_info = detect_encoding(sample) if not bin_flag else {"encoding": None, "confidence": None, "bom": None, "method": None}
    newline_info = analyze_newlines(sample)
    line_info = count_lines_and_newline_counts(path) if not bin_flag else {"line_count": None, "newline_counts": None}
    sha256 = sha256_of_file(path)

    avg_line_length = None
    if line_info.get("line_count") and line_info["line_count"] > 0:
        avg_line_length = size / line_info["line_count"]

    return {
        "path": path,
        "basename": os.path.basename(path),
        "extension": ext,
        "size_bytes": size,
        "sha256": sha256,
        "is_binary": bin_flag,
        "mime_type": mime,
        "encoding": encoding_info,
        "bom": encoding_info.get("bom"),
        "newline_info": newline_info,
        "line_count": line_info.get("line_count"),
        "newline_counts": line_info.get("newline_counts"),
        "average_line_length": avg_line_length
    }


def pretty_print(meta: Dict[str, object]) -> None:
    print(f"File: {meta['path']}")
    print(f"  Size: {meta['size_bytes']} bytes")
    print(f"  SHA-256: {meta['sha256']}")
    print(f"  Extension: {meta['extension']}")
    print(f"  MIME type: {meta['mime_type']}")
    print(f"  Is binary: {meta['is_binary']}")
    if not meta['is_binary']:
        enc = meta['encoding']
        if enc:
            print(f"  Encoding: {enc.get('encoding')} (confidence: {enc.get('confidence')}) method: {enc.get('method')}")
        if meta.get("bom"):
            print(f"  BOM: {meta.get('bom')}")
        nl = meta.get("newline_info", {})
        print(f"  Newline types in sample: {', '.join(nl.get('newline_types', []))}")
        print(f"  Line count: {meta.get('line_count')}")
        print(f"  Newline counts: {meta.get('newline_counts')}")
        if meta.get("average_line_length") is not None:
            print(f"  Average line length (bytes): {meta.get('average_line_length'):.2f}")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Detect file type/format metadata for a text file.")
    parser.add_argument("file", help="Path to the file to analyze")
    parser.add_argument("--json", action="store_true", help="Output metadata as JSON")
    args = parser.parse_args(argv)

    try:
        meta = gather_metadata(args.file)
    except FileNotFoundError:
        print(f"Error: file not found: {args.file}", file=sys.stderr)
        return 2
    except Exception as e:
        print(f"Error while analyzing file: {e}", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps(meta, indent=2, ensure_ascii=False))
    else:
        pretty_print(meta)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())