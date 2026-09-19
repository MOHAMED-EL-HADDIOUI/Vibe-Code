"""Image preprocessing: validation, normalization, thumbnails, segmentation stubs (§8)."""

from __future__ import annotations

import io

from PIL import Image

from ..core.security import ALLOWED_IMAGE_MIMES, MAX_IMAGE_DIM


def load_and_normalize(data: bytes, mime: str) -> tuple[Image.Image, dict]:
    """Verify + re-encode (bomb protection) and return (image, meta)."""
    if mime not in ALLOWED_IMAGE_MIMES:
        raise ValueError(f"Unsupported image type {mime!r}")
    Image.MAX_IMAGE_PIXELS = 50_000_000
    try:
        with Image.open(io.BytesIO(data)) as probe:
            probe.verify()
        img = Image.open(io.BytesIO(data)).convert("RGB")
    except Exception as exc:
        raise ValueError(f"Corrupt or unsupported image: {exc}") from exc
    if img.width > MAX_IMAGE_DIM or img.height > MAX_IMAGE_DIM:
        raise ValueError("Image dimensions too large")
    if img.width < 16 or img.height < 16:
        raise ValueError("Image too small")
    return img, {"width": img.width, "height": img.height, "mime": mime}


def make_thumbnail(img: Image.Image, max_side: int = 512) -> bytes:
    thumb = img.copy()
    thumb.thumbnail((max_side, max_side))
    buf = io.BytesIO()
    thumb.save(buf, format="PNG")
    return buf.getvalue()


def segment_regions(img: Image.Image) -> list[dict]:
    """Grid-based region proposals (page → bands). A learned segmenter can
    replace this behind the same return contract (§8)."""
    w, h = img.size
    bands = [
        ("navbar", (0, 0, w, int(h * 0.10))),
        ("hero", (0, int(h * 0.10), w, int(h * 0.45))),
        ("content", (0, int(h * 0.45), w, int(h * 0.90))),
        ("footer", (0, int(h * 0.90), w, h)),
    ]
    regions = []
    for name, (x0, y0, x1, y1) in bands:
        crop = img.crop((x0, y0, max(x1, x0 + 1), max(y1, y0 + 1)))
        buf = io.BytesIO()
        crop.save(buf, format="PNG")
        regions.append({"name": name, "bbox": [x0, y0, x1, y1], "bytes": buf.getvalue()})
    return regions
