"""Image analysis endpoint: upload → UIAnalysis + fingerprint + regions."""

from __future__ import annotations

from fastapi import APIRouter, File, Form, UploadFile

from ...core.cache import sha256_bytes
from ...core.security import validate_image_upload
from ...services.fingerprint import fingerprint_from_analysis, fingerprint_hash
from ...services.imageproc import load_and_normalize, segment_regions
from ..deps import deps, error

router = APIRouter()


@router.post("/analyze/image")
async def analyze_image(file: UploadFile = File(...), hint: str = Form("")):
    d = deps()
    raw = await file.read()
    try:
        validate_image_upload(file.content_type, len(raw), d["settings"].max_upload_mb)
        img, meta = load_and_normalize(raw, file.content_type or "image/png")
    except ValueError as exc:
        return error("INVALID_IMAGE", str(exc), 422)
    h = sha256_bytes(raw)
    analysis = d["cache"].get_analysis(h)
    if analysis is None:
        analysis = await d["vision"].analyze(raw, hint=hint or file.filename or "")
        d["cache"].set_analysis(h, analysis)
    fp = fingerprint_from_analysis(analysis)
    regions = [{"name": r["name"], "bbox": r["bbox"]} for r in segment_regions(img)]
    return {
        "image_hash": h,
        "meta": meta,
        "analysis": analysis,
        "fingerprint": fp,
        "fingerprint_hash": fingerprint_hash(fp),
        "regions": regions,
    }
