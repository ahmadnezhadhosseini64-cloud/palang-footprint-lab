#!/usr/bin/env python3
"""Fail-closed identity verification for immutable Palang image assets.

Never edits or re-encodes an input file. Binary identity, decoded pixel samples,
and container metadata are reported separately. Pillow is required for decoding.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

try:
    from PIL import Image, ImageSequence, __version__ as PILLOW_VERSION
except ImportError:
    Image = None
    ImageSequence = None
    PILLOW_VERSION = None

FORMAT_METADATA = {
    "PNG": {"extension": ".png", "mime_type": "image/png"},
    "JPEG": {"extension": ".jpg", "mime_type": "image/jpeg"},
    "WEBP": {"extension": ".webp", "mime_type": "image/webp"},
    "GIF": {"extension": ".gif", "mime_type": "image/gif"},
    "BMP": {"extension": ".bmp", "mime_type": "image/bmp"},
    "TIFF": {"extension": ".tif", "mime_type": "image/tiff"},
    "ICO": {"extension": ".ico", "mime_type": "image/vnd.microsoft.icon"},
}


class FingerprintError(RuntimeError):
    """An asset could not be completely inspected."""


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _sha256_optional_bytes(value: Any) -> str | None:
    if not isinstance(value, (bytes, bytearray)) or not value:
        return None
    return hashlib.sha256(bytes(value)).hexdigest()


def fingerprint_image(path_value: str | Path) -> dict[str, Any]:
    """Fingerprint original bytes and decoded samples without modifying input."""
    path = Path(path_value)
    if not path.is_file():
        raise FingerprintError(f"FILE_MISSING:{path}")
    if Image is None or ImageSequence is None:
        raise FingerprintError("PIXEL_DECODER_UNAVAILABLE:Pillow is required")

    byte_size = path.stat().st_size
    binary_sha256 = _sha256_file(path)

    try:
        with Image.open(path) as image:
            image_format = (image.format or "UNKNOWN").upper()
            original_mode = image.mode
            width, height = image.size
            frame_count = int(getattr(image, "n_frames", 1))
            info = dict(image.info)
            exif_bytes = info.get("exif")
            icc_bytes = info.get("icc_profile")
            try:
                orientation = image.getexif().get(274)
            except Exception:
                orientation = None

            pixel_digest = hashlib.sha256()
            pixel_digest.update(b"PALANG-PIXEL-SAMPLE-V1\0")
            pixel_digest.update(f"{width}x{height}\0RGBA\0{frame_count}\0".encode("ascii"))
            frame_durations_ms = []
            disposal_methods = []
            blend_modes = []
            for index, frame in enumerate(ImageSequence.Iterator(image)):
                rgba = frame.convert("RGBA")
                frame_durations_ms.append(frame.info.get("duration"))
                disposal_methods.append(getattr(frame, "disposal_method", frame.info.get("disposal")))
                blend_modes.append(getattr(frame, "blend_op", frame.info.get("blend")))
                pixel_digest.update(f"FRAME:{index}:{rgba.width}x{rgba.height}\0".encode("ascii"))
                pixel_digest.update(rgba.tobytes())
            loop_count = info.get("loop")

    except FingerprintError:
        raise
    except Exception as exc:
        raise FingerprintError(f"IMAGE_DECODE_FAILED:{type(exc).__name__}:{exc}") from exc

    format_info = FORMAT_METADATA.get(image_format)
    expected_ext = format_info["extension"] if format_info else None
    expected_mime = format_info["mime_type"] if format_info else None
    extension = path.suffix.lower()
    extension_matches = (
        expected_ext is not None and extension == expected_ext
    ) or (image_format == "JPEG" and extension in {".jpg", ".jpeg"})

    return {
        "file_name": path.name,
        "pixel_hash_algorithm": "PALANG-PIXEL-SAMPLE-V1",
        "decoder": {"name": "Pillow", "version": PILLOW_VERSION},
        "file_size_bytes": byte_size,
        "binary_sha256": binary_sha256,
        "detected_format": image_format,
        "detected_mime_type": expected_mime,
        "filename_extension": extension,
        "extension_matches_detected_format": extension_matches,
        "dimensions": {"width": width, "height": height},
        "source_mode": original_mode,
        "frame_count": frame_count,
        "frame_durations_ms": frame_durations_ms,
        "disposal_methods": disposal_methods,
        "blend_modes": blend_modes,
        "loop_count": loop_count,
        "pixel_sample_sha256_v1": pixel_digest.hexdigest(),
        "icc_profile_sha256": _sha256_optional_bytes(icc_bytes),
        "exif_sha256": _sha256_optional_bytes(exif_bytes),
        "exif_orientation": orientation,
    }


def compare_images(
    source_value: str | Path,
    destination_value: str | Path,
    *,
    source_media_type: str | None = None,
    destination_media_type: str | None = None,
) -> dict[str, Any]:
    """Compare source and destination read-back; visual similarity is not identity."""
    try:
        source = fingerprint_image(source_value)
    except FingerprintError as exc:
        return {"status": "NOT_VERIFIED_SOURCE", "reason": str(exc), "exact_original_verified": False}
    try:
        destination = fingerprint_image(destination_value)
    except FingerprintError as exc:
        return {
            "status": "NOT_VERIFIED_DESTINATION",
            "reason": str(exc),
            "source": source,
            "exact_original_verified": False,
        }

    dimensions_equal = source["dimensions"] == destination["dimensions"]
    frames_equal = source["frame_count"] == destination["frame_count"]
    binary_equal = (
        source["binary_sha256"] == destination["binary_sha256"]
        and source["file_size_bytes"] == destination["file_size_bytes"]
    )
    pixel_samples_equal = (
        dimensions_equal
        and frames_equal
        and source["pixel_sample_sha256_v1"] == destination["pixel_sample_sha256_v1"]
    )

    metadata_warnings: list[str] = []
    for side, item, supplied_media_type in (
        ("source", source, source_media_type),
        ("destination", destination, destination_media_type),
    ):
        if not item["extension_matches_detected_format"]:
            metadata_warnings.append(f"{side}:EXTENSION_FORMAT_MISMATCH")
        if supplied_media_type and supplied_media_type.lower() != item["detected_mime_type"]:
            metadata_warnings.append(f"{side}:MIME_FORMAT_MISMATCH")

    if binary_equal:
        status = "EXACT_BINARY_MATCH_WITH_METADATA_WARNING" if metadata_warnings else "EXACT_BINARY_MATCH"
    elif not dimensions_equal:
        status = "DIMENSION_MISMATCH"
    elif not frames_equal:
        status = "FRAME_COUNT_MISMATCH"
    elif pixel_samples_equal:
        metadata_same = all(
            source[key] == destination[key]
            for key in (
                "detected_format", "icc_profile_sha256", "exif_sha256", "exif_orientation",
                "frame_durations_ms", "disposal_methods", "blend_modes", "loop_count", "decoder",
            )
        )
        status = (
            "PIXEL_SAMPLES_MATCH_BINARY_DIFFERENT"
            if metadata_same
            else "PIXEL_SAMPLES_MATCH_METADATA_DIFFERENT"
        )
    else:
        status = "PIXEL_MISMATCH"

    return {
        "status": status,
        "exact_original_verified": status == "EXACT_BINARY_MATCH",
        "binary_equal": binary_equal,
        "pixel_samples_equal": pixel_samples_equal,
        "dimensions_equal": dimensions_equal,
        "frame_count_equal": frames_equal,
        "metadata_warnings": metadata_warnings,
        "source": source,
        "destination": destination,
        "rule": (
            "Only EXACT_BINARY_MATCH verifies the immutable original. Pixel equality "
            "or visual similarity never substitutes for binary identity."
        ),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", help="Original immutable image file")
    parser.add_argument("destination", help="Destination read-back image file")
    parser.add_argument("--source-media-type", default=None)
    parser.add_argument("--destination-media-type", default=None)
    args = parser.parse_args(argv)
    receipt = compare_images(
        args.source,
        args.destination,
        source_media_type=args.source_media_type,
        destination_media_type=args.destination_media_type,
    )
    print(json.dumps(receipt, ensure_ascii=False, indent=2, sort_keys=True))
    return 0 if receipt.get("exact_original_verified") else 2


if __name__ == "__main__":
    raise SystemExit(main())
